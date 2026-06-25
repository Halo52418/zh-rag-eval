"""Shared lightweight data types."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Document:
    """A source document in the corpus."""

    id: str
    title: str
    text: str


@dataclass(frozen=True)
class Chunk:
    """A retrievable chunk produced from a :class:`Document`."""

    id: str
    source_doc_id: str
    text: str


@dataclass(frozen=True)
class Question:
    """An evaluation question with gold labels.

    ``gold_doc_ids`` lists the document(s) that genuinely support the answer; a
    retrieved chunk counts as relevant if its ``source_doc_id`` is in this set
    (document-level relevance — see docs/how-it-was-measured.md).
    """

    id: str
    question: str
    answer: str
    gold_doc_ids: tuple[str, ...]
    answer_aliases: tuple[str, ...] = ()


@dataclass
class RAGResult:
    """The outcome of running one question through the pipeline."""

    question_id: str
    answer: str
    retrieved_chunk_ids: list[str] = field(default_factory=list)
    retrieved_doc_ids: list[str] = field(default_factory=list)
    contexts: list[str] = field(default_factory=list)
    latency_ms: float = 0.0
    input_tokens: int = 0
    output_tokens: int = 0
