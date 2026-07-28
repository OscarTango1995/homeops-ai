from pathlib import Path

from app.api.routes import manual as manual_routes
from app.api.routes.manual import _safe_upload_name, _resolve_upload_dir


def test_safe_upload_name_sanitizes_and_preserves_extension() -> None:
    name = _safe_upload_name("My Manual #1!.pdf")

    assert name.endswith(".pdf")
    assert "My_Manual_1" in name
    assert " " not in name
    assert name != ""


def test_resolve_upload_dir_uses_project_root_for_relative_path() -> None:
    upload_dir = _resolve_upload_dir()

    assert upload_dir == Path(manual_routes.__file__).resolve().parents[3] / "uploads"
