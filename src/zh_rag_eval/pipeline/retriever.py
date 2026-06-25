"""BM25 (Okapi) retriever, implemented from scratch.

This is a direct implementation of the Okapi BM25 ranking function (Robertson &
Zaragoza, 2009) — no external retrieval library. It indexes chunk texts with a
pluggable tokenizer and scores a query against every chunk.

BM25 score for query Q against document D:

    score(D, Q) = sum_t idf(t) * (f(t,D) * (k1 + 1)) / (f(t,D) + k1 * (1 - b + b * |D|/avgdl))

with idf(t) = ln(1 + (N - n(t) + 0.5) / (n(t) + 0.5)).
"""

from __future__ import annotations

import math
from collections import Counter

from zh_rag_eval.tokenize import get_tokenizer
from zh_rag_eval.types import Chunk


class BM25Retriever:
    def __init__(
        self,
        k1: float = 1.5,
        b: float = 0.75,
        tokenizer: str = "bigram",
    ) -> None:
        self.k1 = k1
        self.b = b
        self._tokenize = get_tokenizer(tokenizer)
        self._chunks: list[Chunk] = []
        self._doc_tokens: list[Counter] = []
        self._doc_len: list[int] = []
        self._idf: dict[str, float] = {}
        self._avgdl: float = 0.0

    def index(self, chunks: list[Chunk]) -> BM25Retriever:
        self._chunks = list(chunks)
        self._doc_tokens = []
        self._doc_len = []
        df: Counter = Counter()
        for chunk in self._chunks:
            tokens = self._tokenize(chunk.text)
            counts = Counter(tokens)
            self._doc_tokens.append(counts)
            self._doc_len.append(len(tokens))
            df.update(counts.keys())

        n_docs = max(len(self._chunks), 1)
        self._avgdl = sum(self._doc_len) / n_docs if self._doc_len else 0.0
        self._idf = {
            term: math.log(1 + (n_docs - freq + 0.5) / (freq + 0.5))
            for term, freq in df.items()
        }
        return self

    def search(self, query: str, top_k: int = 5) -> list[tuple[Chunk, float]]:
        if not self._chunks:
            return []
        query_terms = set(self._tokenize(query))
        scored: list[tuple[Chunk, float]] = []
        for chunk, counts, length in zip(self._chunks, self._doc_tokens, self._doc_len):
            score = 0.0
            for term in query_terms:
                tf = counts.get(term, 0)
                if not tf:
                    continue
                idf = self._idf.get(term, 0.0)
                denom = tf + self.k1 * (1 - self.b + self.b * length / (self._avgdl or 1))
                score += idf * (tf * (self.k1 + 1)) / denom
            if score > 0:
                scored.append((chunk, score))
        # Stable tie-break by chunk id keeps results deterministic across runs.
        scored.sort(key=lambda pair: (-pair[1], pair[0].id))
        return scored[:top_k]
