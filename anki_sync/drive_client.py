"""Thin wrapper around the Google Drive v3 API for the Anki CSV file.

Uses a service account, so the target Drive folder must be shared with the
service account's email address (see README.md) before this will work.
"""
import io
import json

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload, MediaIoBaseUpload

SCOPES = ["https://www.googleapis.com/auth/drive"]


class DriveClient:
    def __init__(self, credentials: service_account.Credentials):
        self.service = build("drive", "v3", credentials=credentials, cache_discovery=False)

    @classmethod
    def from_file(cls, credentials_path: str) -> "DriveClient":
        creds = service_account.Credentials.from_service_account_file(
            credentials_path, scopes=SCOPES
        )
        return cls(creds)

    @classmethod
    def from_json_string(cls, json_string: str) -> "DriveClient":
        info = json.loads(json_string)
        creds = service_account.Credentials.from_service_account_info(info, scopes=SCOPES)
        return cls(creds)

    def find_files(self, folder_id: str, filename: str) -> list[dict]:
        """Returns matching files ordered newest first: [{id, name, modifiedTime}, ...]"""
        query = (
            f"name = '{filename}' and '{folder_id}' in parents and trashed = false"
        )
        result = (
            self.service.files()
            .list(q=query, fields="files(id, name, modifiedTime)", orderBy="modifiedTime desc")
            .execute()
        )
        return result.get("files", [])

    def download_text(self, file_id: str) -> str:
        request = self.service.files().get_media(fileId=file_id)
        buf = io.BytesIO()
        downloader = MediaIoBaseDownload(buf, request)
        done = False
        while not done:
            _, done = downloader.next_chunk()
        return buf.getvalue().decode("utf-8")

    def update_text(self, file_id: str, content: str, mime_type: str = "text/csv") -> None:
        media = MediaIoBaseUpload(io.BytesIO(content.encode("utf-8")), mimetype=mime_type)
        self.service.files().update(fileId=file_id, media_body=media).execute()

    def create_text(
        self, folder_id: str, filename: str, content: str, mime_type: str = "text/csv"
    ) -> dict:
        media = MediaIoBaseUpload(io.BytesIO(content.encode("utf-8")), mimetype=mime_type)
        metadata = {"name": filename, "parents": [folder_id]}
        return self.service.files().create(body=metadata, media_body=media, fields="id").execute()

    def trash_file(self, file_id: str) -> None:
        self.service.files().update(fileId=file_id, body={"trashed": True}).execute()
