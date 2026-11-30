"""
Google Drive Uploader (Google Drive API v3 via Service Account).
User only needs to share their target Drive folder with the service account email
and set GDRIVE_FOLDER_ID in .env.
Gracefully degrades to local-only storage if service_account.json is not present.
"""

from __future__ import annotations

import mimetypes
from pathlib import Path

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

from config.settings import settings
from src.utils.logger import get_logger

logger = get_logger(__name__)

SCOPES = ["https://www.googleapis.com/auth/drive.file"]


class DriveUploader:
    """Uploads weekly briefs, drafts, and videos to a shared Google Drive folder."""

    def __init__(
        self,
        folder_id: str | None = None,
        service_account_path: Path | str = "service_account.json",
    ):
        self.folder_id = folder_id or settings.gdrive_folder_id
        self.service_account_path = Path(service_account_path)
        self._service = None

    def _get_service(self):
        if self._service is not None:
            return self._service
        if not self.service_account_path.exists():
            logger.warning(
                "service_account.json not found — skipping Drive upload (local-only mode)",
                expected_path=str(self.service_account_path),
            )
            return None

        creds = service_account.Credentials.from_service_account_file(
            str(self.service_account_path),
            scopes=SCOPES,
        )
        self._service = build("drive", "v3", credentials=creds, cache_discovery=False)
        return self._service

    def test_connection(self) -> bool:
        """Verify Drive API access to the configured parent folder."""
        service = self._get_service()
        if service is None:
            return False
        try:
            meta = service.files().get(fileId=self.folder_id, fields="id, name").execute()
            logger.info("Google Drive connected", folder_name=meta.get("name"))
            return True
        except Exception as exc:
            logger.error("Google Drive connection test failed", error=str(exc))
            return False

    @staticmethod
    def _escape_query(value: str) -> str:
        """Escape single quotes and backslashes for Drive API query strings."""
        return value.replace("\\", "\\\\").replace("'", "\\'")

    def _get_or_create_subfolder(self, service, subfolder_name: str) -> str:
        """Find or create `subfolder_name` inside `self.folder_id`."""
        safe_name = self._escape_query(subfolder_name)
        safe_parent = self._escape_query(self.folder_id)
        query = (
            f"name = '{safe_name}' and "
            f"'{safe_parent}' in parents and "
            f"mimeType = 'application/vnd.google-apps.folder' and "
            f"trashed = false"
        )
        resp = service.files().list(q=query, fields="files(id, name)").execute()
        files = resp.get("files", [])
        if files:
            return files[0]["id"]

        metadata = {
            "name": subfolder_name,
            "mimeType": "application/vnd.google-apps.folder",
            "parents": [self.folder_id],
        }
        folder = service.files().create(body=metadata, fields="id").execute()
        return folder["id"]

    def upload_week_folder(self, week_folder_name: str, local_dir: Path) -> str | None:
        """
        Upload all deliverable files from `local_dir` into `WeekXX_YYYY/` on Drive.
        Returns the Drive folder URL, or None if Drive is not configured / fails.
        """
        service = self._get_service()
        if service is None:
            return None

        try:
            target_folder_id = self._get_or_create_subfolder(service, week_folder_name)
            deliverables = [
                "brief.md",
                "linkedin_draft.md",
                "reel_script.md",
                "video.mp4",
                "captions.srt",
                "hashtags.txt",
            ]

            for filename in deliverables:
                file_path = local_dir / filename
                if not file_path.exists():
                    continue

                mime_type, _ = mimetypes.guess_type(str(file_path))
                mime_type = mime_type or "application/octet-stream"

                # Check if file already exists in subfolder to update instead of duplicating
                safe_fname = self._escape_query(filename)
                safe_target = self._escape_query(target_folder_id)
                q = f"name = '{safe_fname}' and '{safe_target}' in parents and trashed = false"
                existing = service.files().list(q=q, fields="files(id)").execute().get("files", [])
                media = MediaFileUpload(str(file_path), mimetype=mime_type, resumable=True)

                if existing:
                    service.files().update(fileId=existing[0]["id"], media_body=media).execute()
                else:
                    body = {"name": filename, "parents": [target_folder_id]}
                    service.files().create(body=body, media_body=media, fields="id").execute()

                logger.info("Uploaded to Drive", file=filename, folder=week_folder_name)

            folder_url = f"https://drive.google.com/drive/folders/{target_folder_id}"
            return folder_url
        except Exception as exc:
            logger.error("Google Drive upload failed (local files preserved)", error=str(exc))
            return None
