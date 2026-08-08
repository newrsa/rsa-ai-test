from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class RemoteFile:
    file_id: str
    name: str
    modified_time: str
    checksum: str | None
    size: int


class Manifest:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(path)
        self.connection.execute(
            """
            CREATE TABLE IF NOT EXISTS files (
              file_id TEXT PRIMARY KEY,
              name TEXT NOT NULL,
              modified_time TEXT NOT NULL,
              checksum TEXT,
              size INTEGER NOT NULL,
              status TEXT NOT NULL,
              batch_id TEXT,
              local_path TEXT,
              error TEXT,
              updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        self.connection.commit()

    def needs_download(self, item: RemoteFile) -> bool:
        row = self.connection.execute(
            "SELECT modified_time, checksum, size, status FROM files WHERE file_id = ?", (item.file_id,)
        ).fetchone()
        if not row:
            return True
        modified, checksum, size, status = row
        return (modified, checksum, size) != (item.modified_time, item.checksum, item.size) or status == "FAILED"

    def record(self, item: RemoteFile, status: str, batch_id: str, local_path: Path | None = None, error: str | None = None) -> None:
        self.connection.execute(
            """
            INSERT INTO files(file_id,name,modified_time,checksum,size,status,batch_id,local_path,error)
            VALUES(?,?,?,?,?,?,?,?,?)
            ON CONFLICT(file_id) DO UPDATE SET name=excluded.name, modified_time=excluded.modified_time,
              checksum=excluded.checksum, size=excluded.size, status=excluded.status,
              batch_id=excluded.batch_id, local_path=excluded.local_path, error=excluded.error,
              updated_at=CURRENT_TIMESTAMP
            """,
            (item.file_id, item.name, item.modified_time, item.checksum, item.size, status, batch_id,
             str(local_path) if local_path else None, error),
        )
        self.connection.commit()

    def close(self) -> None:
        self.connection.close()
