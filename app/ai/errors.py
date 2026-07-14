import openai
from fastapi import HTTPException, status


def map_ai_error(e: Exception) -> HTTPException:
    if isinstance(e, openai.APITimeoutError):
        return HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT, detail=f"AI service timed out: {e}"
        )
    return HTTPException(
        status_code=status.HTTP_502_BAD_GATEWAY, detail=f"AI service unavailable: {e}"
    )
