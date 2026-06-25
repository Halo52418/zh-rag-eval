"""Configuration objects for a benchmark run.

A run is fully described by a ``RunConfig``. The default config is the
"accessible" tier: dependency-free, offline, deterministic, CI-runnable. Every
field that affects a metric is recorded in ``results.csv`` so a number can always
be traced back to the exact config that produced it.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class CostModel:
    """Per-1K-token pricing used to estimate cost-per-query.

    The offline/extractive tier calls no model, so its cost is exactly 0. The
    pricing here is only used when an API-backed answerer is selected, and the
    numbers are configurable so nobody has to trust a hard-coded figure.
    """

    input_per_1k_usd: float = 0.0
    output_per_1k_usd: float = 0.0

    def estimate(self, input_tokens: int, output_tokens: int) -> float:
        return (
            input_tokens / 1000 * self.input_per_1k_usd
            + output_tokens / 1000 * self.output_per_1k_usd
        )


@dataclass(frozen=True)
class RunConfig:
    """Everything that determines the benchmark result. Serialized into results.csv."""

    # data
    data_dir: str = "data/zh_qa"
    # optional override: a questions JSONL evaluated against data_dir's corpus.
    # Defaults to ``<data_dir>/questions.jsonl`` when None.
    questions_file: str | None = None

    # chunking
    chunk_size: int = 200
    chunk_overlap: int = 40

    # retrieval
    tokenizer: str = "bigram"
    bm25_k1: float = 1.5
    bm25_b: float = 0.75
    top_k: int = 5
    rerank: str = "none"  # "none" | "overlap"

    # answering
    answerer: str = "extractive"  # "extractive" | "generative"

    # evaluation
    recall_ks: tuple[int, ...] = (1, 3, 5)

    # bookkeeping
    tag: str = "accessible"
    cost: CostModel = field(default_factory=CostModel)

    def as_row(self) -> dict[str, object]:
        """Flatten the config into csv-friendly columns."""
        return {
            "tag": self.tag,
            "chunk_size": self.chunk_size,
            "chunk_overlap": self.chunk_overlap,
            "tokenizer": self.tokenizer,
            "bm25_k1": self.bm25_k1,
            "bm25_b": self.bm25_b,
            "top_k": self.top_k,
            "rerank": self.rerank,
            "answerer": self.answerer,
        }
