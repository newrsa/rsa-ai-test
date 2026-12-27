"""Ingest PDFs into Qdrant using qwen3-embedding:0.6b via Ollama.

Usage:
    python ingest_pdfs.py [pdf_dir] [--source-type TYPE] [--document-version V]

Incremental behavior: each ingested file is recorded in
ingestion_manifest.json with its SHA-256. On later runs, unchanged files are
skipped (existing chunks are never overwritten); new files are added, and
changed files replace only their own chunks (old points deleted by
source_name filter, new ones upserted).

Chunk payload schema (all chunks):
    chunk_id, source_id, source_name, source_type, ingestion_date,
    chunk_index, text
Document extensions:
    page_number, section_title, document_version
"""

import argparse
import hashlib
import json
import re
import sys
import uuid
from datetime import date
from pathlib import Path

import requests
from pypdf import PdfReader
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance, VectorParams, PointStruct,
    FilterSelector, Filter, FieldCondition, MatchValue,
)

from config import (
    OLLAMA_URL, EMBED_MODEL, QDRANT_URL, QDRANT_API_KEY, COLLECTION,
    DISTANCE, PDF_DIR, CHUNK_SIZE, CHUNK_OVERLAP,
    DEFAULT_SOURCE_TYPE, DEFAULT_DOCUMENT_VERSION,
)

NAMESPACE = uuid.UUID("6ba7b810-9dad-11d1-80b4-00c04fd430c8")  # DNS namespace
BATCH_SIZE = 16
MANIFEST_PATH = Path("ingestion_manifest.json")

SOURCE_TYPES = {"regulatory", "research_paper", "transcript", "spreadsheet", "webinar"}


# ---------------------------------------------------------------- helpers

def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load_manifest() -> dict:
    if MANIFEST_PATH.exists():
        return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    return {}


def save_manifest(manifest: dict) -> None:
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8")


def detect_section_title(raw_text: str) -> str | None:
    """Heuristic: first short line without terminal punctuation."""
    for line in raw_text.splitlines():
        line = line.strip()
        if not line:
            continue
        if len(line) <= 80 and not line.endswith((".", ",", ":")):
            return line
    return None


def extract_pages(pdf_path: Path) -> list[tuple[int, str, str | None]]:
    """Return [(page_number, cleaned_text, section_title), ...] for pages with text."""
    reader = PdfReader(str(pdf_path))
    pages = []
    for i, page in enumerate(reader.pages, start=1):
        raw = (page.extract_text() or "").strip()
        if not raw:
            continue
        title = detect_section_title(raw)
        text = re.sub(r"\s+", " ", raw)
        pages.append((i, text, title))
    return pages


def chunk_text(text: str) -> list[str]:
    """Split text into ~CHUNK_SIZE-character chunks with overlap."""
    if len(text) <= CHUNK_SIZE:
        return [text]
    chunks = []
    step = CHUNK_SIZE - CHUNK_OVERLAP
    for start in range(0, len(text), step):
        chunks.append(text[start:start + CHUNK_SIZE])
        if start + CHUNK_SIZE >= len(text):
            break
    return chunks


def embed(texts: list[str]) -> list[list[float]]:
    resp = requests.post(
        f"{OLLAMA_URL}/api/embed",
        json={"model": EMBED_MODEL, "input": texts},
        timeout=300,
    )
    resp.raise_for_status()
    return resp.json()["embeddings"]


def embed_all(records: list[dict]) -> list[list[float]]:
    vectors = []
    for i in range(0, len(records), BATCH_SIZE):
        batch = [r["payload"]["text"] for r in records[i:i + BATCH_SIZE]]
        vectors.extend(embed(batch))
        print(f"  embedded {min(i + BATCH_SIZE, len(records))}/{len(records)} chunks")
    return vectors


def build_records(pdf_path: Path, file_hash: str, source_type: str,
                  doc_version: str) -> list[dict]:
    """Return [{'payload': {...}, 'point_id': str}, ...] for one PDF."""
    pages = extract_pages(pdf_path)
    if not pages:
        print(f"  WARNING: no extractable text in {pdf_path.name}, skipped")
        return []

    today = date.today().isoformat()
    records = []
    chunk_index = 0
    for page_num, text, section in pages:
        for chunk in chunk_text(text):
            payload = {
                "chunk_id": str(uuid.uuid4()),
                "source_id": file_hash,
                "source_name": pdf_path.name,
                "source_type": source_type,
                "ingestion_date": today,
                "chunk_index": chunk_index,
                "text": chunk,
                "page_number": page_num,
                "section_title": section,
                "document_version": doc_version,
            }
            records.append({
                "payload": payload,
                "point_id": str(uuid.uuid5(
                    NAMESPACE, f"{pdf_path.name}:{chunk_index}")),
            })
            chunk_index += 1

    print(f"  {pdf_path.name}: {len(pages)} pages, {len(records)} chunks")
    return records


def delete_file_points(client: QdrantClient, source_name: str) -> None:
    client.delete(
        collection_name=COLLECTION,
        points_selector=FilterSelector(filter=Filter(must=[
            FieldCondition(key="source_name", match=MatchValue(value=source_name)),
        ])),
    )


# ---------------------------------------------------------------- main

def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest PDFs into Qdrant.")
    parser.add_argument("pdf_dir", nargs="?", default=PDF_DIR)
    parser.add_argument("--source-type", default=DEFAULT_SOURCE_TYPE,
                        choices=sorted(SOURCE_TYPES))
    parser.add_argument("--document-version", default=DEFAULT_DOCUMENT_VERSION)
    args = parser.parse_args()

    pdf_dir = Path(args.pdf_dir)
    if not pdf_dir.is_dir():
        sys.exit(f"PDF directory not found: {pdf_dir}")

    # One case-insensitive glob; dedupe by resolved path (Windows-safe).
    pdf_files = sorted({p.resolve() for p in pdf_dir.glob("*.pdf")})
    if not pdf_files:
        sys.exit(f"No PDF files found in {pdf_dir.resolve()}")

    manifest = load_manifest()
    to_ingest, skipped = [], []
    for pdf_path in pdf_files:
        file_hash = file_sha256(pdf_path)
        entry = manifest.get(pdf_path.name)
        if entry and entry.get("sha256") == file_hash:
            skipped.append(pdf_path.name)
        else:
            to_ingest.append((pdf_path, file_hash, "replaced" if entry else "new"))

    print(f"Found {len(pdf_files)} PDF(s) in {pdf_dir.resolve()}")
    for name in skipped:
        print(f"  SKIP (unchanged, existing chunks kept): {name}")

    if not to_ingest:
        print("Nothing new to ingest.")
        return

    # Build chunk records for new/changed files.
    all_records, all_hashes = [], {}
    for pdf_path, file_hash, status in to_ingest:
        print(f"  {status.upper()}: {pdf_path.name}")
        records = build_records(pdf_path, file_hash, args.source_type,
                                args.document_version)
        if records:
            all_records.extend(records)
            all_hashes[pdf_path.name] = (file_hash, len(records))

    if not all_records:
        sys.exit("Nothing to ingest.")

    print(f"Embedding with {EMBED_MODEL} via Ollama...")
    try:
        vectors = embed_all(all_records)
    except requests.RequestException as e:
        sys.exit(f"Ollama embedding failed ({OLLAMA_URL}): {e}\n"
                 f"Is Ollama running and is '{EMBED_MODEL}' pulled? "
                 f"Try: ollama pull {EMBED_MODEL}")

    dim = len(vectors[0])
    print(f"Model returns {dim}-dimensional vectors.")

    try:
        client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)
        collections = [c.name for c in client.get_collections().collections]
        if COLLECTION not in collections:
            client.create_collection(
                collection_name=COLLECTION,
                vectors_config=VectorParams(size=dim, distance=Distance[DISTANCE]),
            )
            print(f"Created collection '{COLLECTION}' (size={dim}, distance={DISTANCE})")
        else:
            info = client.get_collection(COLLECTION)
            if info.config.params.vectors.size != dim:
                sys.exit(
                    f"Collection '{COLLECTION}' has vectors of size "
                    f"{info.config.params.vectors.size}, but the model returns {dim}. "
                    f"Delete the collection or use a consistent model."
                )

        # Replace chunks for changed files, keep everything else untouched.
        for pdf_path, file_hash, status in to_ingest:
            if status == "replaced":
                delete_file_points(client, pdf_path.name)

        points = [
            PointStruct(id=r["point_id"], vector=v, payload=r["payload"])
            for r, v in zip(all_records, vectors)
        ]
        client.upsert(collection_name=COLLECTION, points=points)
        count = client.count(COLLECTION).count
    except requests.RequestException as e:
        sys.exit(f"Qdrant request failed ({QDRANT_URL}): {e}\n"
                 f"Is Qdrant running (docker compose up -d) and is the URL/API key correct?")

    today = date.today().isoformat()
    for name, (file_hash, n_chunks) in all_hashes.items():
        manifest[name] = {
            "sha256": file_hash,
            "ingestion_date": today,
            "chunks": n_chunks,
            "source_type": args.source_type,
            "document_version": args.document_version,
        }
    save_manifest(manifest)

    print(f"Ingested {len(points)} new chunks; collection now holds {count} points.")


if __name__ == "__main__":
    main()