"""Retrieval-quality metrics.

Relevance is defined at the **document level**: a retrieved chunk is relevant if
its ``source_doc_id`` is in the question's ``gold_doc_ids``. This is an honest,
slightly conservative choice documented in docs/how-it-was-measured.md.
"""

from __future__ import annotations


def recall_at_k(gold_doc_ids: set[str], retrieved_doc_ids: list[str], k: int) -> float:
    """1.0 if any gold document appears in the top-``k`` retrieved, else 0.0.

    This is hit-rate@k (a.k.a. recall@k for the single-relevant-doc case used by
    this benchmark). Aggregated across questions it is the mean hit rate.
    """
    if not gold_doc_ids:
        return 0.0
    return 1.0 if set(retrieved_doc_ids[:k]) & gold_doc_ids else 0.0


def reciprocal_rank(gold_doc_ids: set[str], retrieved_doc_ids: list[str]) -> float:
    """1/rank of the first relevant document, or 0.0 if none retrieved."""
    for rank, doc_id in enumerate(retrieved_doc_ids, start=1):
        if doc_id in gold_doc_ids:
            return 1.0 / rank
    return 0.0


def answer_hit(answer: str, gold_answer: str, aliases: tuple[str, ...] = ()) -> float:
    """1.0 if the gold answer (or an alias) is a substring of the produced answer.

    A deliberately simple exact-substring check — strict and reproducible. It
    rewards extracting the right span without trying to judge semantic
    equivalence, which would require a model and break reproducibility.
    """
    haystack = answer.strip()
    for candidate in (gold_answer, *aliases):
        if candidate and candidate in haystack:
            return 1.0
    return 0.0
