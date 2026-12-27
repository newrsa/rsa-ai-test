"""Shared configuration for the PDF -> Qdrant pipeline.

Every value can be overridden with an environment variable (used when moving
to a VM: set OLLAMA_URL / QDRANT_URL there, no code changes needed).
"""

import os

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
EMBED_MODEL = os.environ.get("EMBED_MODEL", "qwen3-embedding:0.6b")

QDRANT_URL = os.environ.get("QDRANT_URL", "http://localhost:6333")
COLLECTION = os.environ.get("QDRANT_COLLECTION", "pdfs")

# Fallback dimension for qwen3-embedding:0.6b (MRL default). The ingest script
# verifies against the model's actual output on first embed.
VECTOR_SIZE = 1024
DISTANCE = "COSINE"

PDF_DIR = "pdfs"

CHUNK_SIZE = 900      # characters per chunk
CHUNK_OVERLAP = 150   # characters of overlap between consecutive chunks

# Chunk schema defaults (override per run via CLI flags on ingest_pdfs.py)
DEFAULT_SOURCE_TYPE = "regulatory"   # regulatory | research_paper | transcript
                                     # | spreadsheet | webinar
DEFAULT_DOCUMENT_VERSION = "v1.0"