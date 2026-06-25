"""Optional rerankers applied to the retriever's candidate list.

The default pipeline uses no reranker. ``OverlapReranker`` is a cheap, model-free
baseline that re-scores candidates by query-token overlap; it exists mainly to
show the benchmark can measure a reranking stage, not because it is strong. A
real cross-encoder reranker belongs behind the optional ``dense`` extra.
"""

from __future__ import annotations

from zh_rag_eval.tokenize import get_tokenizer
from zh_rag_eval.types import Chunk

# A scored candidate list: (chunk, score) pairs.
Candidates = list[tuple[Chunk, float]]


class IdentityReranker:
    """Return candidates unchanged."""

    def rerank(self, query: str, candidates: Candidates) -> Candidates:
        return candidates


class OverlapReranker:
    """Re-score candidates by the count of shared query tokens."""

    def __init__(self, tokenizer: str = "bigram") -> None:
        self._tokenize = get_tokenizer(tokenizer)

    def rerank(self, query: str, candidates: Candidates) -> Candidates:
        q_terms = set(self._tokenize(query))
        rescored = [
            (chunk, float(len(q_terms & set(self._tokenize(chunk.text)))))
            for chunk, _ in candidates
        ]
        rescored.sort(key=lambda pair: (-pair[1], pair[0].id))
        return rescored


def build_reranker(name: str, tokenizer: str = "bigram"):
    if name == "none":
        return IdentityReranker()
    if name == "overlap":
        return OverlapReranker(tokenizer=tokenizer)
    raise KeyError(f"Unknown reranker {name!r}. Available: ['none', 'overlap']")
