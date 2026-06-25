"""The headline property of this repo: the benchmark is reproducible.

Running the default ("accessible") config twice must produce byte-identical
quality metrics. Latency is excluded because it is wall-clock.
"""

from zh_rag_eval.config import RunConfig
from zh_rag_eval.evaluate import evaluate

_QUALITY_KEYS = (
    "recall@1",
    "recall@3",
    "recall@5",
    "mrr",
    "answer_hit",
    "faithfulness_proxy",
    "cost_per_query_usd",
    "n_questions",
)


def _quality(metrics):
    return {k: metrics[k] for k in _QUALITY_KEYS}


def test_default_benchmark_is_reproducible():
    a = evaluate(RunConfig())
    b = evaluate(RunConfig())
    assert _quality(a) == _quality(b)


def test_default_benchmark_is_reasonable():
    m = evaluate(RunConfig())
    assert m["n_questions"] == 30
    # The bigram-BM25 baseline should comfortably clear chance on this seed set,
    # while the hard-negative passages keep recall@1 honestly below 1.0.
    assert m["recall@5"] >= 0.9
    assert m["recall@1"] < 1.0
    assert m["cost_per_query_usd"] == 0.0
