from typing import Callable

from fastapi import HTTPException, status


def _is_jpeg(contents: bytes) -> bool:
    return contents.startswith(b"\xff\xd8\xff")


def _is_png(contents: bytes) -> bool:
    return contents.startswith(b"\x89PNG\r\n\x1a\n")


def _is_webp(contents: bytes) -> bool:
    return contents.startswith(b"RIFF") and contents[8:12] == b"WEBP"


def _is_pdf(contents: bytes) -> bool:
    return contents.startswith(b"%PDF")


ALLOWED_IMAGE_TYPES: dict[str, Callable[[bytes], bool]] = {
    "image/jpeg": _is_jpeg,
    "image/png": _is_png,
    "image/webp": _is_webp,
}

ALLOWED_DOCUMENT_TYPES: dict[str, Callable[[bytes], bool]] = {
    **ALLOWED_IMAGE_TYPES,
    "application/pdf": _is_pdf,
}


def validate_upload(
    contents: bytes,
    content_type: str | None,
    allowed: dict[str, Callable[[bytes], bool]],
    max_size_bytes: int,
) -> None:
    if len(contents) == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Empty file upload")
    if len(contents) > max_size_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum size of {max_size_bytes // (1024 * 1024)}MB",
        )
    checker = allowed.get(content_type or "")
    if checker is None:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Unsupported content type '{content_type}'. Allowed: {', '.join(allowed)}",
        )
    if not checker(contents):
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="File content does not match its declared content type",
        )
