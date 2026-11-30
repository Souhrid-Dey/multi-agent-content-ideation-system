"""
Google Drive Uploader (Google Drive API v3).
Supports two authentication modes:
1. OAuth 2.0 Desktop App (`credentials.json` -> `token.json`) — Recommended!
   Works even when GCP org policy `iam.disableServiceAccountKeyCreation` is enforced.
2. Service Account (`service_account.json`) — optional fallback.

Gracefully degrades to local-only storage if neither credential file is present.
"""

from __future__ import annotations

import mimetypes
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2 import service_account
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

from config.settings import settings
from src.utils.logger import get_logger

logger = get_logger(__name__)

SCOPES = ["https://www.googleapis.com/auth/drive.file"]


class DriveUploader:
    """Uploads weekly briefs, drafts, and videos to a Google Drive folder."""

    def __init__(
        self,
        folder_id: str | None = None,
        credentials_path: Path | str = "credentials.json",
        token_path: Path | str = "token.json",
        service_account_path: Path | str = "service_account.json",
    ):
        self.folder_id = folder_id or settings.gdrive_folder_id
        self.credentials_path = Path(credentials_path)
        self.token_path = Path(token_path)
        self.service_account_path = Path(service_account_path)
        self._service = None

    def _get_oauth_credentials(self) -> Credentials | None:
        creds: Credentials | None = None
        if self.token_path.exists():
            creds = Credentials.from_authorized_user_file(str(self.token_path), SCOPES)

        if creds and creds.valid:
            return creds

        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
            self.token_path.write_text(creds.to_json(), encoding="utf-8")
            return creds

        if self.credentials_path.exists():
            flow = InstalledAppFlow.from_client_secrets_file(str(self.credentials_path), SCOPES)
            creds = flow.run_local_server(port=0)
            self.token_path.write_text(creds.to_json(), encoding="utf-8")
            return creds

        return None

    def _get_service(self):
        if self._service is not None:
            return self._service

        # 1. Try OAuth 2.0 Desktop App (works with iam.disableServiceAccountKeyCreation)
        oauth_creds = self._get_oauth_credentials()
        if oauth_creds is not None:
            self._service = build("drive", "v3", credentials=oauth_creds, cache_discovery=False)
            return self._service

        # 2. Fallback to Service Account if provided
        if self.service_account_path.exists():
            sa_creds = service_account.Credentials.from_service_account_file(
                str(self.service_account_path),
                scopes=SCOPES,
            )
            self._service = build("drive", "v3", credentials=sa_creds, cache_discovery=False)
            return self._service

        logger.warning(
            "No Google Drive credentials found (credentials.json or service_account.json) — skipping Drive upload (local-only mode)",
        )
        return None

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
