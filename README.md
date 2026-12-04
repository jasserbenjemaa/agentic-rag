# arXiv Paper Curator

![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Python 3.12](https://img.shields.io/badge/Python-3.12-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-009688.svg)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED.svg)

**A production-oriented Retrieval-Augmented Generation system for discovering, indexing, and querying AI research papers.**

arXiv Paper Curator automatically collects CS.AI papers from arXiv, parses their PDFs, stores paper metadata, creates BM25 and vector indexes, and generates answers grounded in retrieved research with FastAPI, LangGraph, and Ollama.

<p align="center">
  <img src="./static/week7_telegram_and_agentic_ai.png" alt="Agentic RAG and Telegram interface" width="800">
</p>

## Highlights

- Ingests arXiv papers through Apache Airflow
- Parses scientific PDFs with Docling
- Stores paper metadata in PostgreSQL
- Creates BM25 and Jina embedding indexes in OpenSearch
- Combines keyword and semantic search with Reciprocal Rank Fusion
- Generates source-grounded answers with local Ollama models
- Adds adaptive LangGraph routing, document grading, and query rewriting
- Streams responses through Server-Sent Events
- Caches exact RAG requests in Redis
- Traces retrieval and generation with Langfuse
- Provides FastAPI, Gradio, and Telegram interfaces

## Screens

| Data ingestion | Hybrid search | Agentic RAG |
|---|---|---|
| <img src="./static/week2_data_ingestion_flow.png" alt="Data ingestion"> | <img src="./static/week4_hybrid_opensearch.png" alt="Hybrid search"> | <img src="./static/langgraph-mermaid.png" alt="LangGraph workflow"> |

## Architecture

```text
arXiv API
    |
    v
Apache Airflow
    |
    +--> PostgreSQL ----> paper metadata
    |
    +--> Docling PDF parser
             |
             v
        text chunks
             |
             +--> Jina embeddings ----> OpenSearch vector index
             |
             +--> text/BM25 ----------> OpenSearch keyword index
                                           |
                                           v
User question -> FastAPI -> hybrid retrieval -> Ollama -> cited answer
                         |                         |
                         +--> Redis cache          +--> Langfuse
                         |
                         +--> Gradio / Telegram
```

The ingestion pipeline fetches papers, downloads and parses PDFs, creates overlapping text chunks, generates embeddings, and writes the results to OpenSearch. The API retrieves relevant chunks and sends them together with the user's question to a local Ollama model.

## Technology

| Area | Technologies |
|---|---|
| API | Python 3.12, FastAPI, Pydantic |
| Agentic RAG | LangGraph, LangChain |
| Retrieval | OpenSearch 2.19, BM25, vector search, Reciprocal Rank Fusion |
| Embeddings | Jina embeddings v3 |
| Generation | Ollama |
| Storage | PostgreSQL 16 |
| Cache | Redis 7 |
| Ingestion | Apache Airflow 3, arXiv API, Docling |
| Observability | Langfuse, ClickHouse |
| Interfaces | Gradio, python-telegram-bot |
| Infrastructure | Docker Compose |
| Quality | Pytest, Ruff, Mypy |

## Quick Start

### Prerequisites

- Docker Engine and Docker Compose
- Python 3.12
- [UV](https://docs.astral.sh/uv/)
- A Jina API key for vector embeddings
- At least 8 GB of available memory is recommended

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd <repository-folder>
```

### 2. Create the environment file

```bash
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Set your Jina API key:

```dotenv
JINA_API_KEY=your_jina_api_key
```

The example file also contains settings for PostgreSQL, OpenSearch, Redis, Ollama, Langfuse, Telegram, and Airflow. Review it before exposing any service outside localhost.

### 3. Start the stack

```bash
docker compose up --build -d
```

Watch startup:

```bash
docker compose ps
docker compose logs -f api
```

### 4. Download an Ollama model

```bash
docker compose exec ollama ollama pull llama3.2:1b
```

The model name can be changed through Ollama configuration or request parameters.

### 5. Run the ingestion pipeline

Open Airflow at <http://localhost:8080> and use:

- Username: `admin`
- Password: `admin`

Enable and trigger the `arxiv_paper_ingestion` DAG. It is scheduled for weekdays at 06:00 UTC, but can also be triggered manually.

## Service URLs

| Service | URL |
|---|---|
| FastAPI Swagger documentation | <http://localhost:8000/docs> |
| Health check | <http://localhost:8000/api/v1/health> |
| Gradio | <http://localhost:7861> |
| Airflow | <http://localhost:8080> |
| OpenSearch Dashboards | <http://localhost:5601> |
| Langfuse | <http://localhost:3001> |
| MinIO console | <http://localhost:9091> |

## Using the API

### Hybrid search

```bash
curl -X POST "http://localhost:8000/api/v1/hybrid-search/" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "transformer neural networks",
    "use_hybrid": true,
    "size": 5
  }'
```

### RAG answer

```bash
curl -X POST "http://localhost:8000/api/v1/ask" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are attention mechanisms?",
    "top_k": 3,
    "use_hybrid": true,
    "model": "llama3.2:1b"
  }'
```

### Streaming answer

```bash
curl -N -X POST "http://localhost:8000/api/v1/stream" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Explain transformer architectures",
    "top_k": 3,
    "use_hybrid": true,
    "model": "llama3.2:1b"
  }'
```

### Agentic RAG

```bash
curl -X POST "http://localhost:8000/api/v1/ask-agentic" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "How do graph neural networks process relationships?",
    "top_k": 3,
    "use_hybrid": true
  }'
```

## Agentic Workflow

The agentic endpoint uses a LangGraph workflow to decide whether retrieval is needed:

1. Route the question and detect out-of-scope requests.
2. Retrieve relevant paper chunks.
3. Grade the retrieved documents.
4. Rewrite weak or ambiguous queries.
5. Generate a source-grounded answer.
6. Trace the complete process in Langfuse.

This makes the system adaptive instead of running the same retrieval and generation steps for every request.

## Gradio Interface

Gradio is not included as a Docker Compose service. Start it separately after the API is running:

```bash
uv sync
uv run python gradio_launcher.py
```

The interface supports standard and streaming answers, hybrid or BM25-only search, result counts, Ollama models, categories, and paper-source links.

## Telegram Bot

Add a bot token from Telegram's `@BotFather`:

```dotenv
TELEGRAM__ENABLED=true
TELEGRAM__BOT_TOKEN=your_telegram_bot_token
```

Restart the API:

```bash
docker compose up --build -d api
docker compose logs -f api
```

Available commands include `/start`, `/help`, `/ask`, `/search`, `/settings`, `/status`, and `/clear`.

## Project Structure

```text
src/
  db/                 PostgreSQL database factory
  models/             Domain models
  repositories/       Paper persistence
  routers/            FastAPI endpoints
  schemas/            Pydantic models
  services/
    agents/           LangGraph agentic workflow
    arxiv/            arXiv API client
    cache/            Redis caching
    embeddings/       Jina embedding integration
    indexing/         Chunking and hybrid indexing
    langfuse/         Tracing and feedback
    ollama/           Ollama generation
    opensearch/       Search client and index configuration
    pdf_parser/       Docling PDF processing
    telegram/         Telegram bot
airflow/
  dags/               Scheduled ingestion workflows
  plugins/
notebooks/            Week-by-week implementation notebooks
tests/                Unit, API, and integration tests
static/               Architecture diagrams and screenshots
compose.yml           Containerized infrastructure
Dockerfile            FastAPI application image
gradio_launcher.py    Gradio entry point
Makefile              Development shortcuts
```

## Development

Install dependencies:

```bash
uv sync
```

Run the test suite:

```bash
uv run pytest
```

Run tests with coverage:

```bash
uv run pytest --cov=src --cov-report=html
```

Run Ruff:

```bash
uv run ruff check
```

## Makefile Commands

```bash
make start      # Start all Compose services
make stop       # Stop the Compose stack
make restart    # Restart the Compose stack
make status     # Show service status
make logs       # Follow Compose logs
make health     # Check major service endpoints
make test       # Run the test suite
make lint       # Run Ruff and Mypy
make format     # Format Python files
make clean      # Remove containers and persistent volumes
```

## Configuration Notes

- Copy `.env.example` to `.env` before starting Compose.
- The example PostgreSQL, Redis, and development Langfuse values are for local use only.
- Generate a real Langfuse encryption key before starting the observability stack.
- OpenSearch security is disabled in the provided development configuration.
- If Jina embedding generation fails, RAG requests can fall back to BM25 search.
- Telegram sessions are currently in-memory and should be persisted before horizontal scaling.

## Security

This project is intended as a local-development and portfolio system. Before public deployment:

- Replace all example credentials and secrets.
- Add authentication and authorization to the API.
- Restrict CORS and published ports.
- Use HTTPS and secure webhook authentication.
- Store secrets in a secret manager rather than `.env`.
- Enable OpenSearch security.
- Add rate limiting, request quotas, and audit logs.
- Persist conversations outside process memory.
- Configure backup and restore procedures for databases and indexes.

## Troubleshooting

### No papers are returned

1. Open Airflow and trigger `arxiv_paper_ingestion`.
2. Check the DAG task logs.
3. Confirm that Jina, PostgreSQL, and OpenSearch are healthy.
4. Call `http://localhost:8000/api/v1/health`.

### Ollama cannot answer requests

```bash
docker compose exec ollama ollama list
docker compose exec ollama ollama pull llama3.2:1b
```

### Services do not start

```bash
docker compose ps
docker compose logs
```

For a full reset that also deletes stored data:

```bash
docker compose down -v
docker compose up --build -d
```

## Limitations

- Retrieval is limited to papers collected by the Airflow pipeline.
- Exact-match Redis caching can miss semantically equivalent requests.
- Telegram sessions are not persisted across API restarts.
- The API exposes development-oriented infrastructure and does not provide authentication.
- Langfuse, Jina, and external interfaces require extra configuration or credentials.

## License

Licensed under the [MIT License](./LICENSE).
