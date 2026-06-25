"""Evaluation metrics. Every metric here is deterministic and reproducible."""

from zh_rag_eval.metrics.faithfulness import grounding_score
from zh_rag_eval.metrics.performance import cost_usd, latency_stats
from zh_rag_eval.metrics.retrieval import answer_hit, recall_at_k, reciprocal_rank

__all__ = [
    "recall_at_k",
    "reciprocal_rank",
    "answer_hit",
    "grounding_score",
    "latency_stats",
    "cost_usd",
]
