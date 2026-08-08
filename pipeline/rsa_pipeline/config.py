from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    pipeline_root: Path
    source_config: Path
    drive_folder_id: str | None
    google_credentials: Path | None
    neo4j_uri: str
    neo4j_database: str
    neo4j_username: str
    neo4j_password: str | None

    @property
    def runtime_dir(self) -> Path:
        return self.pipeline_root / "runtime"

    @property
    def raw_dir(self) -> Path:
        return self.runtime_dir / "raw"

    @property
    def manifest_path(self) -> Path:
        return self.runtime_dir / "manifest.sqlite3"

    @classmethod
    def from_env(cls) -> "Settings":
        package_root = Path(__file__).resolve().parents[1]
        root = Path(os.getenv("RSA_PIPELINE_ROOT", package_root))
        credentials = os.getenv("RSA_GOOGLE_CREDENTIALS")
        return cls(
            pipeline_root=root,
            source_config=Path(os.getenv("RSA_SOURCE_CONFIG", root / "config" / "sources.json")),
            drive_folder_id=os.getenv("RSA_DRIVE_FOLDER_ID"),
            google_credentials=Path(credentials) if credentials else None,
            neo4j_uri=os.getenv("RSA_NEO4J_URI", "bolt://127.0.0.1:7687"),
            neo4j_database=os.getenv("RSA_NEO4J_DATABASE", "neo4j"),
            neo4j_username=os.getenv("RSA_NEO4J_USERNAME", "neo4j"),
            neo4j_password=os.getenv("RSA_NEO4J_PASSWORD"),
        )

    def source_rules(self) -> dict:
        return json.loads(self.source_config.read_text(encoding="utf-8"))
