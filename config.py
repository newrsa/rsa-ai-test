"""Shared configuration for the PDF -> Qdrant pipeline.

Every value can be overridden with an environment variable or via a .env
file in the project root (handy when moving to a VM: set OLLAMA_URL /
QDRANT_URL / QDRANT_API_KEY there, no code changes needed).
"""

import os

from dotenv import load_dotenv

load_dotenv()  # reads .env from the project root, if present

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
EMBED_MODEL = os.environ.get("EMBED_MODEL", "qwen3-embedding:0.6b")

QDRANT_URL = os.environ.get("QDRANT_URL", "http://localhost:6335")
QDRANT_API_KEY = os.environ.get("QDRANT_API_KEY") or None  # None = no auth
COLLECTION = os.environ.get("QDRANT_COLLECTION", "pdfs")

DISTANCE = "COSINE"

PDF_DIR = "pdfs"

CHUNK_SIZE = 900      # characters per chunk
CHUNK_OVERLAP = 150   # characters of overlap between consecutive chunks

# Chunk schema defaults (override per run via CLI flags on ingest_pdfs.py)
DEFAULT_SOURCE_TYPE = "regulatory"   # regulatory | research_paper | transcript
                                     # | spreadsheet | webinar
DEFAULT_DOCUMENT_VERSION = "v1.0"