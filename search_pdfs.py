"""Semantic search over the ingested PDFs.

Usage:
    python search_pdfs.py "your query" [top_k]   # single query
    python search_pdfs.py                        # run all queries in queries.txt
    python search_pdfs.py --file my_queries.txt  # run queries from another file

Query files: one query per line; blank lines and lines starting with # are
ignored. Embeds each query with qwen3-embedding:0.6b via Ollama and runs a
similarity search against the Qdrant collection, printing the top matches
as Q&A blocks with source file, page, section, and chunk text.
"""

import sys
from pathlib import Path

import requests
from qdrant_client import QdrantClient

from config import OLLAMA_URL, EMBED_MODEL, QDRANT_URL, QDRANT_API_KEY, COLLECTION

QUERIES_FILE = "queries.txt"


def embed_query(text: str) -> list[float]:
    resp = requests.post(
        f"{OLLAMA_URL}/api/embed",
        json={"model": EMBED_MODEL, "input": [text]},
        timeout=120,
    )
    resp.raise_for_status()
    return resp.json()["embeddings"][0]


def load_queries(path: Path) -> list[str]:
    queries = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            queries.append(line)
    return queries


def search(client: QdrantClient, query: str, top_k: int = 5) -> None:
    """Run one query and print the result as a Q&A block."""
    print("\n" + "=" * 70)
    print(f"Q: {query}")
    print("-" * 70)

    try:
        vector = embed_query(query)
    except requests.RequestException as e:
        sys.exit(f"Ollama embedding failed ({OLLAMA_URL}): {e}")

    hits = client.query_points(
        collection_name=COLLECTION,
        query=vector,
        limit=top_k,
    ).points

    if not hits:
        print("A: No results (is the collection populated? run ingest_pdfs.py first).")
        return

    print("A:")
    for rank, hit in enumerate(hits, start=1):
        p = hit.payload or {}
        score = hit.score
        source = p.get("source_name", p.get("source", "?"))
        page = p.get("page_number", p.get("page", "?"))
        section = p.get("section_title")
        section_str = f" | {section}" if section else ""
        print(f"\n  [{rank}] {source} | page {page}{section_str} | score {score:.4f}")
        text = p.get("text", "")
        preview = text[:400] + ("..." if len(text) > 400 else "")
        for line in preview.splitlines() or [preview]:
            print(f"      {line}")


def main() -> None:
    args = sys.argv[1:]

    try:
        client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)
    except Exception as e:  # unexpected client construction failure
        sys.exit(f"Could not connect to Qdrant ({QDRANT_URL}): {e}")

    if args and args[0] == "--file":
        if len(args) < 2:
            sys.exit("Usage: python search_pdfs.py --file <queries_file> [top_k]")
        path = Path(args[1])
        if not path.is_file():
            sys.exit(f"Query file not found: {path}")
        top_k = int(args[2]) if len(args) > 2 else 5
        queries = load_queries(path)
        if not queries:
            sys.exit(f"No queries found in {path}")
        for q in queries:
            search(client, q, top_k)
    elif args:
        query = args[0]
        top_k = int(args[1]) if len(args) > 1 else 5
        search(client, query, top_k)
    else:
        path = Path(QUERIES_FILE)
        if not path.is_file():
            sys.exit(
                f'No query given and {QUERIES_FILE} not found.\n'
                f'Usage: python search_pdfs.py "your query" [top_k]\n'
                f'   or: put queries in {QUERIES_FILE} (one per line) and run without arguments.'
            )
        queries = load_queries(path)
        if not queries:
            sys.exit(f"No queries found in {path} (add one query per line).")
        print(f"Running {len(queries)} queries from {path}")
        for q in queries:
            search(client, q)


if __name__ == "__main__":
    main()