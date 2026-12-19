import shutil
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from ..config import SQLITE_PATH, UPLOAD_DIR
from ..ingestion.chunker import chunk_pages
from ..ingestion.embedder import Embedder
from ..ingestion.pdf_loader import PDFExtractionError, extract_pdf_pages
from ..ingestion.text_cleaner import clean_pages
from ..retrieval.vector_store import VectorStore


class DocumentService:
    def __init__(self, db_path: str | Path = SQLITE_PATH,
                 upload_dir: str | Path = UPLOAD_DIR,
                 vector_store: Optional[VectorStore] = None,
                 embedder: Optional[Embedder] = None):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.upload_dir = Path(upload_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.vector_store = vector_store or VectorStore()
        self.embedder = embedder or Embedder()
        self._initialize_db()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize_db(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS documents (
                    document_id TEXT PRIMARY KEY,
                    filename TEXT NOT NULL,
                    storage_path TEXT NOT NULL,
                    status TEXT NOT NULL,
                    uploaded_at TEXT NOT NULL,
                    chunk_count INTEGER NOT NULL DEFAULT 0,
                    error_message TEXT
                )
                """
            )

    @staticmethod
    def _utc_now() -> str:
        return datetime.now(timezone.utc).isoformat()

    def create_document(self, filename: str) -> dict:
        document_id = f"doc_{uuid.uuid4().hex}"
        storage_path = self.upload_dir / f"{document_id}.pdf"
        row = {
            "document_id": document_id,
            "filename": filename,
            "storage_path": str(storage_path),
            "status": "processing",
            "uploaded_at": self._utc_now(),
            "chunk_count": 0,
            "error_message": None,
        }
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO documents
                (document_id, filename, storage_path, status, uploaded_at, chunk_count, error_message)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    row["document_id"], row["filename"], row["storage_path"],
                    row["status"], row["uploaded_at"], row["chunk_count"],
                    row["error_message"],
                ),
            )
        return row

    def save_upload(self, document: dict, source) -> None:
        with open(document["storage_path"], "wb") as destination:
            shutil.copyfileobj(source, destination)

    def process_document(self, document_id: str) -> dict:
        document = self.get_document(document_id)
        if not document:
            raise KeyError(document_id)
        try:
            with self._connect() as connection:
                connection.execute(
                    "UPDATE documents SET status = 'processing', error_message = NULL WHERE document_id = ?",
                    (document_id,),
                )
            self.vector_store.delete_document(document_id)
            pages = extract_pdf_pages(document["storage_path"])
            pages = clean_pages(pages)
            chunks = chunk_pages(pages, document_id, document["filename"])
            if not chunks:
                raise PDFExtractionError("The PDF contains no indexable text.")
            embeddings = self.embedder.embed([chunk["text"] for chunk in chunks])
            if len(embeddings) != len(chunks):
                raise RuntimeError("Embedding generation returned an incomplete result.")
            self.vector_store.add_chunks(chunks, embeddings)
            with self._connect() as connection:
                connection.execute(
                    """
                    UPDATE documents
                    SET status = 'indexed', chunk_count = ?, error_message = NULL
                    WHERE document_id = ?
                    """,
                    (len(chunks), document_id),
                )
        except Exception as exc:
            message = str(exc) if isinstance(exc, (PDFExtractionError, RuntimeError)) else "Document processing failed."
            with self._connect() as connection:
                connection.execute(
                    """
                    UPDATE documents
                    SET status = 'failed', chunk_count = 0, error_message = ?
                    WHERE document_id = ?
                    """,
                    (message, document_id),
                )
        return self.get_document(document_id)

    def reindex_document(self, document_id: str) -> dict:
        document = self.get_document(document_id)
        if not document:
            raise KeyError(document_id)
        return self.process_document(document_id)

    def get_document(self, document_id: str) -> Optional[dict]:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM documents WHERE document_id = ?", (document_id,)
            ).fetchone()
        return dict(row) if row else None

    def list_documents(self) -> list[dict]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM documents ORDER BY uploaded_at DESC"
            ).fetchall()
        return [dict(row) for row in rows]

    def delete_document(self, document_id: str) -> bool:
        document = self.get_document(document_id)
        if not document:
            return False
        self.vector_store.delete_document(document_id)
        try:
            Path(document["storage_path"]).unlink(missing_ok=True)
        except OSError:
            pass
        with self._connect() as connection:
            connection.execute(
                "DELETE FROM documents WHERE document_id = ?", (document_id,)
            )
        return True

    def validate_documents(self, document_ids: list[str]) -> list[str]:
        if not document_ids:
            return [
                document["document_id"]
                for document in self.list_documents()
                if document["status"] == "indexed"
            ]
        valid = []
        for document_id in document_ids:
            document = self.get_document(document_id)
            if document and document["status"] == "indexed":
                valid.append(document_id)
        return valid
