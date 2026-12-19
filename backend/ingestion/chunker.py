import re
from typing import Iterable

from ..config import CHUNK_OVERLAP, CHUNK_SIZE


def split_words(text: str) -> list[str]:
    return re.findall(r"\S+", text)


def chunk_page(text: str, page_number: int, document_id: str, filename: str,
               chunk_index_start: int = 0) -> list[dict]:
    words = split_words(text)
    if not words:
        return []

    chunks = []
    start = 0
    chunk_index = chunk_index_start
    while start < len(words):
        end = min(start + CHUNK_SIZE, len(words))
        chunk_text = " ".join(words[start:end])
        chunk_id = f"{document_id}:chunk:{chunk_index}"
        chunks.append(
            {
                "chunk_id": chunk_id,
                "document_id": document_id,
                "filename": filename,
                "page_number": page_number,
                "chunk_index": chunk_index,
                "text": chunk_text,
            }
        )
        chunk_index += 1
        if end == len(words):
            break
        start = max(0, end - CHUNK_OVERLAP)
    return chunks


def chunk_pages(pages: Iterable[dict], document_id: str, filename: str) -> list[dict]:
    chunks = []
    chunk_index = 0
    for page in pages:
        page_chunks = chunk_page(
            page["text"],
            page["page_number"],
            document_id,
            filename,
            chunk_index,
        )
        chunks.extend(page_chunks)
        chunk_index += len(page_chunks)
    return chunks
