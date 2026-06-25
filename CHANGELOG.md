# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres
to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-06-25

### Added
- From-scratch RAG pipeline: sentence-aware chunker, Okapi BM25 retriever,
  optional overlap reranker, extractive answerer (+ optional generative tier).
- Zero-dependency character-bigram tokenizer for Chinese; optional `jieba` tokenizer.
- Reproducible metrics: `recall@k`, `MRR`, `answer_hit`, `faithfulness_proxy`,
  latency (mean/p50/p95) and cost-per-query.
- Seed Chinese QA benchmark (`data/zh_qa/`, 30 questions over 41 passages) with
  hard-negative distractor passages and CC0 provenance.
- CLI (`python -m zh_rag_eval.run`), `make bench` / `make compare`, and committed
  `results/results.csv` + `results/comparison.csv`.
- Test suite, ruff config, Dockerfile, GitHub Actions CI, bilingual README with a
  structural sync check, and full community-health files.
