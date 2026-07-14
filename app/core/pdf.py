import tempfile
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader


def extract_text_from_pdf(contents: bytes) -> str | None:
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        tmp.write(contents)
        tmp_path = tmp.name
    try:
        pages = PyPDFLoader(tmp_path).load()
        text = "\n\n".join(page.page_content for page in pages)
    finally:
        Path(tmp_path).unlink(missing_ok=True)

    if len(text.strip()) < 20:
        return None  # scanned/image-only PDF -- no usable text layer
    return text
