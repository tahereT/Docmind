import pytest

from docmind.core.config import settings


@pytest.fixture(autouse=True)
def isolate_upload_directory(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path,
) -> None:
    """Use a temporary upload directory during tests."""

    monkeypatch.setattr(
        settings,
        "upload_directory",
        str(tmp_path),
    )