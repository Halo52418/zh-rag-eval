"""Command-line entry point: run a benchmark and write results.

Usage:
    python -m zh_rag_eval.run            # default "accessible" tier
    python -m zh_rag_eval.run --top-k 3 --tag experiment
    make bench

Writes/append a row to ``results/results.csv`` and prints a Markdown summary.
Quality metrics are deterministic; latency is wall-clock and machine-dependent.
"""

from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
from pathlib import Path

from zh_rag_eval.config import RunConfig
from zh_rag_eval.evaluate import evaluate

CSV_FIELDS = [
    "timestamp",
    "tag",
    "chunk_size",
    "chunk_overlap",
    "tokenizer",
    "bm25_k1",
    "bm25_b",
    "top_k",
    "rerank",
    "answerer",
    "n_questions",
    "recall@1",
    "recall@3",
    "recall@5",
    "mrr",
    "answer_hit",
    "faithfulness_proxy",
    "latency_mean_ms",
    "latency_p50_ms",
    "latency_p95_ms",
    "cost_per_query_usd",
]

# Quality metrics are deterministic and committed; latency is reference-only.
_QUALITY_ROUND = 4
_LATENCY_ROUND = 2
_COST_ROUND = 6


def _build_config(args: argparse.Namespace) -> RunConfig:
    return RunConfig(
        data_dir=args.data,
        questions_file=args.questions,
        chunk_size=args.chunk_size,
        chunk_overlap=args.chunk_overlap,
        tokenizer=args.tokenizer,
        top_k=args.top_k,
        rerank=args.rerank,
        answerer=args.answerer,
        tag=args.tag,
    )


def _round(metrics: dict[str, float]) -> dict[str, float]:
    out: dict[str, float] = {}
    for key, value in metrics.items():
        if key.startswith("latency"):
            out[key] = round(value, _LATENCY_ROUND)
        elif key == "cost_per_query_usd":
            out[key] = round(value, _COST_ROUND)
        elif key == "n_questions":
            out[key] = value
        else:
            out[key] = round(value, _QUALITY_ROUND)
    return out


def _write_row(output: Path, config: RunConfig, metrics: dict[str, float], stamp: str) -> None:
    row = {"timestamp": stamp, **config.as_row(), **metrics}
    output.parent.mkdir(parents=True, exist_ok=True)
    is_new = not output.exists()
    with output.open("a", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=CSV_FIELDS, extrasaction="ignore")
        if is_new:
            writer.writeheader()
        writer.writerow(row)


def _print_markdown(config: RunConfig, metrics: dict[str, float]) -> None:
    print(f"\n## zh-rag-eval — tag: {config.tag}\n")
    print(f"config: {config.as_row()}\n")
    print("| metric | value |")
    print("| --- | --- |")
    for key, value in metrics.items():
        print(f"| {key} | {value} |")
    print()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the zh-rag-eval benchmark.")
    parser.add_argument("--data", default="data/zh_qa", help="dataset directory (corpus)")
    parser.add_argument(
        "--questions",
        default=None,
        help="questions JSONL (defaults to <data>/questions.jsonl)",
    )
    parser.add_argument("--chunk-size", type=int, default=200)
    parser.add_argument("--chunk-overlap", type=int, default=40)
    parser.add_argument("--tokenizer", default="bigram", choices=["bigram", "jieba"])
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--rerank", default="none", choices=["none", "overlap"])
    parser.add_argument("--answerer", default="extractive", choices=["extractive", "generative"])
    parser.add_argument("--tag", default="accessible")
    parser.add_argument("--output", default="results/results.csv")
    args = parser.parse_args(argv)

    config = _build_config(args)
    metrics = _round(evaluate(config))
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    _write_row(Path(args.output), config, metrics, stamp)
    _print_markdown(config, metrics)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
