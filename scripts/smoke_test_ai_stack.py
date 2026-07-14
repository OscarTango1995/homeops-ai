"""Day 1 smoke test: verify OpenAI/LangChain structured output, Pinecone round-trip,
and Langfuse tracing all work against the real configured services. Not a pytest
suite (that's Day 10) -- just a manual one-off verification script.
"""

from pydantic import BaseModel

from app.config.settings import settings


class Ping(BaseModel):
    message: str
    ok: bool


def test_openai_structured_output() -> None:
    from langchain_openai import ChatOpenAI

    model = ChatOpenAI(model=settings.openai_model, api_key=settings.openai_api_key)
    structured_model = model.with_structured_output(Ping)
    result = structured_model.invoke("Reply with message='pong' and ok=true.")
    assert isinstance(result, Ping), f"Expected Ping, got {type(result)}"
    print(f"[openai]   OK — model={settings.openai_model} result={result}")


def test_pinecone_roundtrip() -> None:
    from pinecone import Pinecone, ServerlessSpec

    pc = Pinecone(api_key=settings.pinecone_api_key)
    index_name = f"{settings.pinecone_index_name}-smoketest"

    if not pc.has_index(index_name):
        pc.create_index(
            name=index_name,
            dimension=8,
            metric="cosine",
            spec=ServerlessSpec(cloud="aws", region="us-east-1"),
            deletion_protection="disabled",
        )
        import time

        time.sleep(10)  # serverless index needs a moment to become ready

    index = pc.Index(index_name)
    index.upsert(vectors=[{"id": "smoketest-1", "values": [0.1] * 8, "metadata": {"tag": "smoketest"}}])

    import time

    response = None
    for attempt in range(10):
        time.sleep(3)
        response = index.query(vector=[0.1] * 8, top_k=1, include_metadata=True)
        if response.matches:
            break
        print(f"[pinecone] ... waiting for upsert to become queryable (attempt {attempt + 1}/10)")
    assert response and response.matches, "Expected at least one match back from Pinecone after waiting"
    print(f"[pinecone] OK — index={index_name} match={response.matches[0].id}")

    pc.delete_index(index_name)
    print(f"[pinecone] cleanup OK — deleted {index_name}")


def test_langfuse_trace() -> None:
    from langchain_openai import ChatOpenAI
    from langfuse import Langfuse
    from langfuse.langchain import CallbackHandler

    # Explicit credentials -- this app's Settings never touches os.environ, so
    # Langfuse's own env auto-detection (LANGFUSE_PUBLIC_KEY / LANGFUSE_HOST etc.)
    # would find nothing. Construct the client explicitly instead.
    client = Langfuse(
        public_key=settings.langfuse_public_key,
        secret_key=settings.langfuse_secret_key,
        base_url=settings.langfuse_base_url,
    )
    assert client.auth_check(), "Langfuse auth_check() failed -- bad keys or wrong region host"

    handler = CallbackHandler(public_key=settings.langfuse_public_key)
    model = ChatOpenAI(model=settings.openai_model, api_key=settings.openai_api_key)
    result = model.invoke("Say OK.", config={"callbacks": [handler]})
    client.flush()
    print(f"[langfuse] OK — auth_check passed, traced call, response={result.content!r} — check {settings.langfuse_base_url} for the trace")


if __name__ == "__main__":
    test_openai_structured_output()
    test_pinecone_roundtrip()
    test_langfuse_trace()
    print("\nAll Day 1 smoke tests passed.")
