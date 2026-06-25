"""Run a config over a dataset and aggregate metrics.

Separated from the CLI so it can be imported directly in tests (e.g. to assert
the benchmark is reproducible). The aggregate quality metrics here are fully
deterministic; only the latency fields depend on the machine.
"""

from __future__ import annotations

from zh_rag_eval.config import RunConfig
from zh_rag_eval.dataset import load_corpus, load_questions
from zh_rag_eval.metrics import (
    answer_hit,
    cost_usd,
    grounding_score,
    latency_stats,
    recall_at_k,
    reciprocal_rank,
)
from zh_rag_eval.pipeline import RAGPipeline
from zh_rag_eval.types import Document, Question


def evaluate(
    config: RunConfig,
    corpus: list[Document] | None = None,
    questions: list[Question] | None = None,
) -> dict[str, float]:
    """Evaluate ``config`` and return a flat dict of aggregate metrics."""
    corpus = corpus if corpus is not None else load_corpus(config.data_dir)
    if questions is None:
        questions = load_questions(config.questions_file or config.data_dir)

    pipeline = RAGPipeline(config).index(corpus)

    recall_sums = {k: 0.0 for k in config.recall_ks}
    mrr_sum = 0.0
    answer_sum = 0.0
    grounding_sum = 0.0
    latencies: list[float] = []
    total_in = 0
    total_out = 0

    for question in questions:
        result = pipeline.answer(question)
        gold = set(question.gold_doc_ids)
        for k in config.recall_ks:
            recall_sums[k] += recall_at_k(gold, result.retrieved_doc_ids, k)
        mrr_sum += reciprocal_rank(gold, result.retrieved_doc_ids)
        answer_sum += answer_hit(result.answer, question.answer, question.answer_aliases)
        grounding_sum += grounding_score(result.answer, result.contexts, config.tokenizer)
        latencies.append(result.latency_ms)
        total_in += result.input_tokens
        total_out += result.output_tokens

    n = max(len(questions), 1)
    metrics: dict[str, float] = {
        "n_questions": float(len(questions)),
        "mrr": mrr_sum / n,
        "answer_hit": answer_sum / n,
        "faithfulness_proxy": grounding_sum / n,
        "cost_per_query_usd": cost_usd(total_in, total_out, config.cost) / n,
    }
    for k in config.recall_ks:
        metrics[f"recall@{k}"] = recall_sums[k] / n
    metrics.update(latency_stats(latencies))
    return metrics
