from typing import Optional

from ..config import RELEVANCE_THRESHOLD, TOP_K
from ..ingestion.embedder import Embedder
from .vector_store import VectorStore


class Retriever:
    def __init__(self, vector_store: VectorStore, embedder: Optional[Embedder] = None):
        self.vector_store = vector_store
        self.embedder = embedder or Embedder()

    def retrieve(self, question: str, document_ids: Optional[list[str]] = None,
                 top_k: int = TOP_K,
                 threshold: float = RELEVANCE_THRESHOLD,
                 fallback_to_top: bool = True) -> list[dict]:
        embeddings = self.embedder.embed([question])
        if not embeddings:
            return []
        results = self.vector_store.query(
            embeddings[0], top_k=top_k, document_ids=document_ids
        )

        ids = results.get("ids", [[]])[0]
        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        ranked_chunks = []
        matching_chunks = []
        for chunk_id, text, metadata, distance in zip(
            ids, documents, metadatas, distances
        ):
            similarity = 1.0 - float(distance)
            chunk = {
                "chunk_id": chunk_id,
                "document_id": metadata["document_id"],
                "filename": metadata["filename"],
                "page": int(metadata["page_number"]),
                "excerpt": text,
                "similarity": similarity,
            }
            ranked_chunks.append(chunk)
            if similarity >= threshold:
                matching_chunks.append(chunk)

        if matching_chunks:
            return matching_chunks
        if fallback_to_top and ranked_chunks:
            return ranked_chunks[:1]
        return []
