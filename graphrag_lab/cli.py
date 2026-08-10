from __future__ import annotations

import argparse
import json
from pathlib import Path

from .formatting import as_codex_markdown
from .retriever import retrieve


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a bounded RSA GraphRAG evidence packet.")
    parser.add_argument("question", help="Natural-language question to retrieve evidence for")
    parser.add_argument("--persona", choices=("aspirant", "leader"), default="aspirant")
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    packet = retrieve(args.question, args.persona, args.limit)
    rendered = (
        json.dumps(packet, indent=2, ensure_ascii=False, default=str)
        if args.format == "json"
        else as_codex_markdown(packet)
    )
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
        print(args.output.resolve())
    else:
        print(rendered)


if __name__ == "__main__":
    main()
