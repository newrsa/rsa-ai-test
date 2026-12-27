# PDF → Qdrant Vector Store (qwen3-embedding:0.6b)

Semantic search over PDF documents. PDFs are chunked, embedded with
`qwen3-embedding:0.6b` via Ollama, and stored in a Qdrant collection.
Search from the command line, a query file, or a browser UI.

## Stack

- **Qdrant** — Docker container `qdrant-Unstructured` at `http://localhost:6335`,
  data persisted in the `qdrant_pdf_storage` volume, API-key protected.
  Auto-restarts with `restart: unless-stopped`; defined in `docker-compose.yml`.
- **Ollama** — local embedding server at `http://localhost:11434`, model
  `qwen3-embedding:0.6b` (1024-dim vectors, cosine distance).

## Quick start

```bash
# 1. Qdrant
cp .env.example .env        # then set QDRANT_API_KEY to a real secret
docker compose up -d

# 2. Embeddings
ollama pull qwen3-embedding:0.6b

# 3. Python deps
pip install -r requirements.txt

# 4. Ingest your PDFs (put them in pdfs/ first)
python ingest_pdfs.py

# 5. Search
python search_pdfs.py "your question"
```

## Usage

1. Put PDF files into `pdfs/`.
2. Ingest (incremental — only new or changed files are embedded):

   ```
   python ingest_pdfs.py            # uses ./pdfs
   python ingest_pdfs.py some/folder --source-type research_paper --document-version v2.1
   ```

3. Search — either a one-off query on the command line, or queries kept in
   `queries.txt` (one per line, `#` for comments):

   ```
   python search_pdfs.py "your query" [top_k]        # single query
   python search_pdfs.py                             # run all queries in queries.txt
   ```

   Results print as a Q&A block: your query as **Q**, the retrieved passages
   as **A**, each with source, page, section, score, and a text preview.

4. **Or use the browser UI** — serve the folder over HTTP and open it:

   ```
   python -m http.server 8000
   ```

   then browse to `http://localhost:8000/ui.html`. (Opening `ui.html`
   directly as a file doesn't work in most browsers — the page's origin is
   `null` and Ollama/Qdrant reject it.) The Ollama/Qdrant URLs, model, and
   API key are editable at the top and remembered between visits.

## Configuration

`config.py` reads environment variables (also loaded from `.env` via
python-dotenv):

| Env var | Default | Purpose |
|---|---|---|
| `OLLAMA_URL` | `http://localhost:11434` | Ollama server address |
| `EMBED_MODEL` | `qwen3-embedding:0.6b` | Embedding model tag |
| `QDRANT_URL` | `http://localhost:6335` | Qdrant server address |
| `QDRANT_API_KEY` | *(none)* | Qdrant API key (must match compose `.env`) |
| `QDRANT_COLLECTION` | `pdfs` | Collection name |

## Incremental ingestion

`ingestion_manifest.json` (per-machine, gitignored) records each ingested
file's SHA-256. On later runs:

- **Unchanged file** → skipped; existing chunks are never overwritten.
- **New file** → its chunks are added; existing chunks untouched.
- **Changed file** → only that file's old points are deleted (filtered by
  `source_name`) and replaced with fresh ones.

## Chunk schema (Qdrant payload)

Mandatory core fields (all chunks):

| Field | Example |
|---|---|
| `chunk_id` | `"7b142e2d-c101-4a17-bada-d086688a53da"` (UUID) |
| `source_id` | SHA-256 of the source file |
| `source_name` | `"NEP_Final_English_0.pdf"` |
| `source_type` | `regulatory` \| `research_paper` \| `transcript` \| `spreadsheet` \| `webinar` |
| `ingestion_date` | `"2026-12-27"` |
| `chunk_index` | `3` |
| `text` | actual chunk content |

Document (PDF) extensions:

| Field | Example |
|---|---|
| `page_number` | `12` |
| `section_title` | `"Skill Requirements"` (heuristic from first short line) |
| `document_version` | `"v1.0"` |

Defaults for `--source-type` and `--document-version` live in `config.py`.
Audio/video and spreadsheet extensions can be added the same way when those
source types are introduced.

## Repository layout

```
.
├── config.py            # URLs, model, collection, chunking, schema defaults
├── ingest_pdfs.py       # extract → chunk → embed → upsert (incremental)
├── search_pdfs.py       # CLI search with Q&A output
├── ui.html              # browser search UI (serve over HTTP)
├── requirements.txt     # Python dependencies
├── docker-compose.yml   # Qdrant service (pinned image, API key, volume)
├── .env.example         # template for QDRANT_API_KEY
└── pdfs/                # your documents
```

## Notes

- Chunking: 900 characters per chunk with 150-character overlap
  (tune `CHUNK_SIZE` / `CHUNK_OVERLAP` in `config.py`).
- If Ollama or Qdrant isn't running, the scripts fail with a message telling
  you which service to start.
- Moving to a VM? See [docs/MIGRATION_TO_VM.md](docs/MIGRATION_TO_VM.md).
