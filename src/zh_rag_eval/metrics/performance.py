"""Latency and cost metrics.

Latency is wall-clock and therefore machine-dependent (unlike the quality metrics,
which are deterministic). We report mean / p50 / p95 so a single slow query does
not dominate, and docs/how-it-was-measured.md records the reference hardware.
"""

from __future__ import annotations

from zh_rag_eval.config import CostModel


def _percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    # Nearest-rank percentile — simple and dependency-free.
    rank = max(1, min(len(ordered), round(pct / 100.0 * len(ordered))))
    return ordered[rank - 1]


def latency_stats(latencies_ms: list[float]) -> dict[str, float]:
    if not latencies_ms:
        return {"latency_mean_ms": 0.0, "latency_p50_ms": 0.0, "latency_p95_ms": 0.0}
    return {
        "latency_mean_ms": sum(latencies_ms) / len(latencies_ms),
        "latency_p50_ms": _percentile(latencies_ms, 50),
        "latency_p95_ms": _percentile(latencies_ms, 95),
    }


def cost_usd(input_tokens: int, output_tokens: int, cost: CostModel) -> float:
    """Estimated cost in USD for the given token usage under ``cost``."""
    return cost.estimate(input_tokens, output_tokens)
