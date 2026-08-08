from __future__ import annotations

import argparse
import json

from .config import Settings
from .runner import run_sync


def main() -> None:
    parser = argparse.ArgumentParser(description="RSA Google Drive to Neo4j ingestion")
    parser.add_argument("sync", nargs="?", default="sync")
    parser.add_argument("--dry-run", action="store_true", help="list changes without downloading or loading")
    args = parser.parse_args()
    print(json.dumps(run_sync(Settings.from_env(), dry_run=args.dry_run), indent=2))


if __name__ == "__main__":
    main()
