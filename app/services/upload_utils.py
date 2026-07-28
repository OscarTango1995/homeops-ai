import re
from pathlib import Path
from uuid import uuid4

from app.config.settings import settings


def safe_upload_name(filename: str) -> str:
    stem = Path(filename).stem or "manual"
    suffix = Path(filename).suffix or ".pdf"
    safe_stem = re.sub(r"[^A-Za-z0-9._-]+", "_", stem).strip("._") or "manual"
    return f"{uuid4().hex}_{safe_stem}{suffix}"


def resolve_upload_dir() -> Path:
    upload_dir = Path(settings.upload_dir)
    if upload_dir.is_absolute():
        return upload_dir
    return Path(__file__).resolve().parents[2] / upload_dir
