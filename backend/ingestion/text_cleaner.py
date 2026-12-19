import re
from typing import Iterable


def clean_text(text: str) -> str:
    text = text.replace("\u00ad", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r" *\n *", "\n", text)
    return text.strip()


def clean_pages(pages: Iterable[dict]) -> list[dict]:
    return [
        {
            **page,
            "text": clean_text(page.get("text", "")),
        }
        for page in pages
        if clean_text(page.get("text", "")).strip()
    ]
