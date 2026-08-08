from __future__ import annotations

import io
from pathlib import Path

from .manifest import RemoteFile


class GoogleDriveSource:
    def __init__(self, credentials_path: Path, folder_id: str):
        from google.oauth2 import service_account
        from googleapiclient.discovery import build

        credentials = service_account.Credentials.from_service_account_file(
            str(credentials_path), scopes=["https://www.googleapis.com/auth/drive.readonly"]
        )
        self.service = build("drive", "v3", credentials=credentials, cache_discovery=False)
        self.folder_id = folder_id

    def list_files(self) -> list[RemoteFile]:
        output: list[RemoteFile] = []
        token = None
        while True:
            response = self.service.files().list(
                q=f"'{self.folder_id}' in parents and trashed = false",
                fields="nextPageToken,files(id,name,modifiedTime,md5Checksum,size,mimeType)",
                pageToken=token,
                pageSize=1000,
            ).execute()
            for item in response.get("files", []):
                if item.get("mimeType") == "application/vnd.google-apps.folder":
                    continue
                output.append(RemoteFile(
                    file_id=item["id"], name=item["name"], modified_time=item["modifiedTime"],
                    checksum=item.get("md5Checksum"), size=int(item.get("size", 0)),
                ))
            token = response.get("nextPageToken")
            if not token:
                return output

    def download(self, item: RemoteFile, destination: Path) -> None:
        from googleapiclient.http import MediaIoBaseDownload

        destination.parent.mkdir(parents=True, exist_ok=True)
        request = self.service.files().get_media(fileId=item.file_id)
        with destination.open("wb") as handle:
            downloader = MediaIoBaseDownload(handle, request)
            done = False
            while not done:
                _, done = downloader.next_chunk()
