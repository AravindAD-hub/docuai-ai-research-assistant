import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter
from typing import Optional

from ..config import SQLITE_PATH
from ..generation.llm import LLMError, generate_answer
from ..retrieval.prompt import build_prompt
from ..retrieval.retriever import Retriever
from .document_service import DocumentService


class ChatService:
    def __init__(
        self,
        db_path: str | Path = SQLITE_PATH,
        document_service: Optional[DocumentService] = None,
        retriever: Optional[Retriever] = None,
    ):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.document_service = document_service or DocumentService()
        self.retriever = retriever or Retriever(self.document_service.vector_store)
        self._initialize_db()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize_db(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS conversations (
                    conversation_id TEXT PRIMARY KEY,
                    document_ids TEXT NOT NULL,
                    messages TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )

    @staticmethod
    def _utc_now() -> str:
        return datetime.now(timezone.utc).isoformat()

    def get_history(self, conversation_id: str) -> Optional[dict]:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM conversations WHERE conversation_id = ?",
                (conversation_id,),
            ).fetchone()
        if not row:
            return None
        data = dict(row)
        data["document_ids"] = json.loads(data["document_ids"])
        data["messages"] = json.loads(data["messages"])
        return data

    def answer(
        self,
        question: str,
        document_ids: list[str],
        conversation_id: Optional[str] = None,
    ) -> dict:
        started = perf_counter()
        valid_ids = self.document_service.validate_documents(document_ids)
        if document_ids and not valid_ids:
            raise KeyError("One or more selected documents are unavailable.")

        retrieval_started = perf_counter()
        chunks = self.retriever.retrieve(question, valid_ids or None)
        retrieval_ms = round((perf_counter() - retrieval_started) * 1000, 2)

        if not chunks:
            answer = {
                "answer": "The available documents do not contain enough relevant information to answer this question.",
                "sources": [],
                "insufficient_context": True,
                "timing": {
                    "retrieval_ms": retrieval_ms,
                    "generation_ms": 0,
                    "total_ms": round((perf_counter() - started) * 1000, 2),
                },
            }
        else:
            prompt = build_prompt(question, chunks)
            generation_started = perf_counter()
            try:
                generated = generate_answer(prompt)
            except LLMError as exc:
                print(f"LLM provider error: {exc}", flush=True)
                # Preserve document-grounded behavior when the external provider is
                # temporarily unavailable: return the retrieved passage as evidence.
                excerpt = chunks[0]["excerpt"].strip()
                if len(excerpt) > 1200:
                    excerpt = excerpt[:1200].rstrip() + "..."
                generated = {
                    "answer": (
                        "The language provider is temporarily unavailable, but the "
                        "document contains this relevant passage:\n\n"
                        f"{excerpt}"
                    ),
                    "insufficient_context": False,
                    "citations": [{
                        "document_id": chunks[0]["document_id"],
                        "filename": chunks[0]["filename"],
                        "page": chunks[0]["page"],
                    }],
                }
            generation_ms = round((perf_counter() - generation_started) * 1000, 2)

            citations = generated.get("citations", [])
            cited_keys = {
                (
                    str(citation.get("document_id")),
                    str(citation.get("filename")),
                    int(citation.get("page")),
                )
                for citation in citations
                if citation.get("page") is not None
            }
            sources = []
            seen = set()
            for chunk in chunks:
                key = (chunk["document_id"], chunk["filename"], chunk["page"])
                if cited_keys and key not in cited_keys:
                    continue
                if key not in seen:
                    sources.append(
                        {
                            "document_id": chunk["document_id"],
                            "filename": chunk["filename"],
                            "page": chunk["page"],
                            "excerpt": chunk["excerpt"],
                        }
                    )
                    seen.add(key)
            answer = {
                "answer": generated["answer"],
                "sources": sources,
                "insufficient_context": bool(generated["insufficient_context"]),
                "timing": {
                    "retrieval_ms": retrieval_ms,
                    "generation_ms": generation_ms,
                    "total_ms": round((perf_counter() - started) * 1000, 2),
                },
            }

        conversation_id = conversation_id or f"conversation_{uuid.uuid4().hex}"
        history = self.get_history(conversation_id)
        messages = history["messages"] if history else []
        messages.append({"role": "user", "content": question})
        messages.append(
            {
                "role": "assistant",
                "content": answer["answer"],
                "sources": answer["sources"],
                "insufficient_context": answer["insufficient_context"],
            }
        )
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO conversations
                (conversation_id, document_ids, messages, created_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(conversation_id) DO UPDATE SET
                    document_ids = excluded.document_ids,
                    messages = excluded.messages
                """,
                (
                    conversation_id,
                    json.dumps(valid_ids),
                    json.dumps(messages),
                    history["created_at"] if history else self._utc_now(),
                ),
            )
        answer["conversation_id"] = conversation_id
        return answer
