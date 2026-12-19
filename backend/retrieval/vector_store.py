from pathlib import Path
from typing import Iterable, Optional

import chromadb

from ..config import CHROMA_PATH


class VectorStore:
    def __init__(self, path: str | Path = CHROMA_PATH):
        self.client = chromadb.PersistentClient(path=str(path))
        self.collection = self.client.get_or_create_collection(
            name="pdf_chunks",
            metadata={"hnsw:space": "cosine"},
        )

    def add_chunks(self, chunks: list[dict], embeddings: list[list[float]]) -> None:
        if not chunks:
            return
        self.collection.upsert(
            ids=[chunk["chunk_id"] for chunk in chunks],
            embeddings=embeddings,
            documents=[chunk["text"] for chunk in chunks],
            metadatas=[
                {
                    "document_id": chunk["document_id"],
                    "filename": chunk["filename"],
                    "page_number": chunk["page_number"],
                    "chunk_index": chunk["chunk_index"],
                }
                for chunk in chunks
            ],
        )

    def query(self, embedding: list[float], top_k: int,
              document_ids: Optional[list[str]] = None) -> dict:
        where = None
        if document_ids:
            where = (
                {"document_id": document_ids[0]}
                if len(document_ids) == 1
                else {"document_id": {"$in": document_ids}}
            )
        return self.collection.query(
            query_embeddings=[embedding],
            n_results=max(1, top_k),
            where=where,
            include=["documents", "metadatas", "distances"],
        )

    def delete_document(self, document_id: str) -> None:
        existing = self.collection.get(
            where={"document_id": document_id},
            include=[],
        )
        ids = existing.get("ids", [])
        if ids:
            self.collection.delete(ids=ids)

    def count(self) -> int:
        return self.collection.count()
