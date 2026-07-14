import uuid
from pathlib import Path

from app.config.settings import settings


def save_upload_bytes(contents: bytes, filename: str, subdir: str) -> tuple[str, int]:
    ext = Path(filename).suffix
    target_dir = Path(settings.upload_dir) / subdir
    target_dir.mkdir(parents=True, exist_ok=True)
    target_path = target_dir / f"{uuid.uuid4()}{ext}"
    target_path.write_bytes(contents)
    return str(target_path), len(contents)


def delete_upload(file_path: str) -> None:
    path = Path(file_path)
    if path.exists():
        path.unlink()
