# AI PDF Research Assistant

A portfolio RAG application for uploading PDFs, indexing their text, asking
document-grounded questions, and displaying source page references.

## Features

- PDF upload validation and per-page text extraction
- Whitespace normalization and overlapping token-aware chunks
- Local Sentence Transformers embeddings
- Persistent ChromaDB vector storage
- Configurable Groq or Gemini answer generation
- SQLite document and conversation metadata
- FastAPI endpoints and Streamlit research workspace
- Controlled handling for empty PDFs, corrupted PDFs, missing context, API
  failures, and document deletion

## Repository layout

```text
backend/
  main.py
  config.py
  ingestion/
  retrieval/
  generation/
  services/
frontend/app.py
data/uploads/
chroma_db/
tests/
```

## Setup

Requirements: Python 3.10 or newer.

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Set one provider key in `.env`:

```text
LLM_PROVIDER=groq
GROQ_API_KEY=your_key
```

or:

```text
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_key
```

Embedding downloads occur on the first ingestion or query. Keep the API key
out of source control; `.env` is ignored by Git.

## Run

Start the API in one terminal:

```bash
uvicorn backend.main:app --reload
```

API documentation is available at `http://127.0.0.1:8000/docs`.

Start the Streamlit UI in another terminal:

```bash
streamlit run frontend/app.py
```

Open `http://localhost:8501`.

## API

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/documents/upload` | Upload and process a PDF |
| GET | `/documents` | List documents |
| GET | `/documents/{document_id}` | Get document status |
| POST | `/documents/{document_id}/reindex` | Re-index a document |
| DELETE | `/documents/{document_id}` | Delete a document and vectors |
| POST | `/chat` | Ask a document-grounded question |
| GET | `/chat/history/{conversation_id}` | Retrieve conversation history |
| GET | `/health` | Health check |

Example chat request:

```json
{
  "question": "What methodology was used?",
  "document_ids": ["doc_123"],
  "conversation_id": "conversation_456"
}
```

## Architecture

1. The PDF is validated and saved under a generated internal filename.
2. PyPDF extracts text one page at a time.
3. Text is cleaned and split into overlapping chunks.
4. Sentence Transformers embeds each chunk.
5. ChromaDB stores the text, vectors, and document/page metadata.
6. A question embedding retrieves the top relevant passages.
7. A constrained prompt asks Groq or Gemini to answer only from that context.
8. The API returns the answer, citations, and source excerpts.

Conversation history is separate from the retrieved evidence used for facts.
Document text is framed as untrusted content and ignored as instructions.

## Testing

```bash
pytest -q
```

Core tests cover PDF extraction, empty PDFs, cleaning, chunk overlap,
retrieval metadata, prompt grounding, and API validation.

## Evaluation guidance

Build a local dataset of 20–30 questions covering direct facts, paraphrases,
multi-source answers, unanswered questions, misleading assumptions, and
prompt-injection text. Record Precision@K, Recall@K, faithfulness, answer
relevance, citation correctness, and latency. Compare chunk size, overlap,
embedding model, top-k, relevance threshold, and prompt changes.

## Known limitations

- Scanned/image-only PDFs require OCR and are not supported in MVP.
- The local portfolio version has no authentication or multi-user isolation.
- The system does not search the web.
- Retrieval quality depends on PDF text quality and chunk settings.
