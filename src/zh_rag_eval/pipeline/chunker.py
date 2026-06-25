"""Sentence-aware chunking for Chinese text.

We split on Chinese and Latin sentence punctuation, then greedily pack sentences
into chunks of roughly ``size`` characters with ``overlap`` characters carried
over between consecutive chunks. Character counts (not tokens) are used because
the unit is natural for Chinese and keeps chunking deterministic and model-free.
"""

from __future__ import annotations

import re

from zh_rag_eval.types import Chunk, Document

# Keep the delimiter attached to the preceding sentence.
_SENT_SPLIT_RE = re.compile(r"(?<=[。！？!?；;\n])")


def split_sentences(text: str) -> list[str]:
    """Split ``text`` into sentences, preserving terminal punctuation."""
    parts = [s.strip() for s in _SENT_SPLIT_RE.split(text)]
    return [s for s in parts if s]


class Chunker:
    """Greedy sentence-packing chunker with character-based size and overlap."""

    def __init__(self, size: int = 200, overlap: int = 40) -> None:
        if size <= 0:
            raise ValueError("size must be positive")
        if not 0 <= overlap < size:
            raise ValueError("overlap must satisfy 0 <= overlap < size")
        self.size = size
        self.overlap = overlap

    def split_document(self, doc: Document) -> list[Chunk]:
        sentences = split_sentences(doc.text) or [doc.text]
        chunks: list[str] = []
        current = ""
        for sentence in sentences:
            if current and len(current) + len(sentence) > self.size:
                chunks.append(current)
                current = (current[-self.overlap :] if self.overlap else "") + sentence
            else:
                current += sentence
        if current:
            chunks.append(current)
        return [
            Chunk(id=f"{doc.id}::chunk{i}", source_doc_id=doc.id, text=text)
            for i, text in enumerate(chunks)
        ]

    def split_corpus(self, docs: list[Document]) -> list[Chunk]:
        out: list[Chunk] = []
        for doc in docs:
            out.extend(self.split_document(doc))
        return out
