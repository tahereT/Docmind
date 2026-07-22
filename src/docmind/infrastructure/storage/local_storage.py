from pathlib import Path
import shutil

from fastapi import UploadFile


class LocalStorage:
    """Store uploaded files on the local filesystem."""

    def __init__(self, root_directory: Path) -> None:
        self.root_directory = root_directory
        self.root_directory.mkdir(
            parents=True,
            exist_ok=True,
        )

    def save(
        self,
        upload: UploadFile,
        document_id: str,
    ) -> Path:
        """
        Save an uploaded file using the document ID as the filename.

        Returns the path of the saved file.
        """

        extension = Path(upload.filename or "").suffix

        destination = (
            self.root_directory
            / f"{document_id}{extension}"
        )

        with destination.open("wb") as buffer:
            shutil.copyfileobj(upload.file, buffer)

        upload.file.seek(0)

        return destination