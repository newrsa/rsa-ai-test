# RAG Backend

A production-ready **Retrieval-Augmented Generation** API built with FastAPI, PostgreSQL + pgvector, OpenAI, Claude, and AWS.

---

## Architecture

```
Client
  │
  ▼
FastAPI (ECS / EC2)
  ├── POST /documents   → S3 (raw file) + PostgreSQL (chunks + embeddings)
  └── POST /query       → pgvector similarity search → OpenAI / Claude → answer
```

| Component       | Technology                          |
|-----------------|-------------------------------------|
| API             | Python 3.11 + FastAPI               |
| Embeddings      | OpenAI text-embedding-3-large       |
| LLMs            | OpenAI GPT-4o · Anthropic Claude    |
| Vector store    | PostgreSQL 16 + pgvector            |
| Object storage  | AWS S3                              |
| Compute         | AWS ECS on EC2                      |
| CI/CD           | GitHub Actions                      |

---

## Quick Start (local)

### Prerequisites
- Docker & Docker Compose
- Python 3.11+
- AWS credentials (or LocalStack for S3 emulation)

### 1. Clone & configure

```bash
git clone https://github.com/your-org/rag-backend.git
cd rag-backend
cp .env.example .env
# Fill in .env with your API keys
```

### 2. Start the database

```bash
docker-compose -f docker/docker-compose.yml up -d db
```

### 3. Set up the schema

```bash
pip install -r requirements.txt
python scripts/setup_db.py
```

### 4. Run the API

```bash
uvicorn app.main:app --reload
```

API docs: http://localhost:8000/api/v1/docs

### 5. (Optional) Seed sample documents

```bash
python scripts/seed_data.py
```

---

## API Reference

### Upload a document

```bash
curl -X POST http://localhost:8000/api/v1/documents \
  -H "Authorization: Bearer <token>" \
  -F "file=@my_document.pdf" \
  -F 'metadata={"source":"manual"}'
```

### Query

```bash
curl -X POST http://localhost:8000/api/v1/query \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is the main topic of the document?",
    "provider": "openai",
    "top_k": 5
  }'
```

Response:

```json
{
  "answer": "The document covers...",
  "question": "What is the main topic...",
  "provider": "openai",
  "sources": [
    {
      "chunk_id": "...",
      "document_id": "...",
      "filename": "my_document.pdf",
      "chunk_index": 3,
      "content": "...",
      "similarity": 0.921
    }
  ],
  "cited_documents": ["my_document.pdf"]
}
```

### Batch query

```bash
curl -X POST http://localhost:8000/api/v1/query/batch \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "questions": [
      {"question": "First question"},
      {"question": "Second question", "provider": "claude"}
    ]
  }'
```

---

## Testing

```bash
pytest -v                               # run all tests
pytest tests/test_chunker.py -v        # unit tests only (no DB needed)
pytest --cov=app --cov-report=html     # coverage report → htmlcov/index.html
```

---

## Deployment (ECS)

Deployment is fully automated via GitHub Actions:

1. Push to `main` → CI runs (lint + tests)
2. Docker image is built and pushed to ECR
3. ECS task definition is updated with the new image
4. ECS service is updated (rolling deployment)

### Required GitHub Secrets

| Secret                  | Description                    |
|-------------------------|--------------------------------|
| `AWS_ACCESS_KEY_ID`     | IAM user with ECR + ECS access |
| `AWS_SECRET_ACCESS_KEY` | IAM secret                     |

All application secrets (OpenAI key, DB URL, etc.) are stored in **AWS Secrets Manager** and injected into the ECS task at runtime — they never touch GitHub.

### Manual deploy

```bash
# Build
docker build -f docker/Dockerfile -t rag-backend:local .

# Run locally
docker run -p 8000:8000 --env-file .env rag-backend:local
```

---

## Adding a New LLM Provider

1. Create `app/core/providers/your_provider.py` implementing `BaseLLM`
2. Register it in `app/core/llm.py` in `get_llm()`
3. Add API key to `.env.example` and `app/config.py`
4. Update `LLMProvider` type alias in `app/core/llm.py`

---

## Project Structure

```
rag-backend/
├── app/
│   ├── main.py                  FastAPI app factory
│   ├── config.py                Pydantic Settings
│   ├── dependencies.py          Auth + DB injection
│   ├── api/routes/
│   │   ├── documents.py         Upload / list / delete
│   │   ├── query.py             RAG query + batch
│   │   └── health.py            Health probes
│   ├── core/
│   │   ├── chunker.py           Text → chunks
│   │   ├── embeddings.py        OpenAI embeddings
│   │   ├── llm.py               OpenAI + Claude LLMs
│   │   └── retriever.py         pgvector search
│   ├── db/
│   │   ├── database.py          Async SQLAlchemy engine
│   │   ├── models.py            Document + Chunk ORM
│   │   └── migrations/          SQL migration files
│   ├── services/
│   │   ├── document_service.py  Ingest pipeline
│   │   ├── s3_service.py        S3 upload / download
│   │   └── rag_service.py       Query pipeline
│   └── schemas/                 Pydantic I/O models
├── tests/                       pytest test suite
├── scripts/                     setup_db.py, seed_data.py
├── docker/                      Dockerfile + docker-compose
├── infra/                       ECS task definition
├── .github/workflows/           CI + deploy pipelines
├── .env.example                 Environment variable template
├── CLAUDE.md                    AI coding context
└── pyproject.toml               Ruff + mypy + pytest config
```

---

## License

MIT
"# rsa-ai-test" 
