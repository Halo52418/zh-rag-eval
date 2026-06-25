<!-- sync:langtoggle -->
**English** | [简体中文](README.zh-CN.md)

<!-- sync:title -->
# zh-rag-eval

<!-- sync:tagline -->
> A small, **reproducible** evaluation harness and benchmark for **Chinese (中文) RAG** pipelines. Every number is produced by one command — `make bench` — and reproduces identically on a laptop, in CI, and in Docker: **no GPU, no API key, no model download.**

<!-- sync:demo -->
## Demo

```console
$ make bench

## zh-rag-eval — tag: accessible
| metric             | value |
| ------------------ | ----- |
| recall@1           | 0.867 |
| recall@3           | 1.000 |
| mrr                | 0.933 |
| answer_hit         | 0.900 |
| faithfulness_proxy | 1.000 |
| cost_per_query_usd | 0.0   |
```

<!-- TODO(maintainer): record docs/demo.gif (a ~10s terminal capture of `make bench`)
     and replace the code block above with: ![demo](docs/demo.gif) — an animated
     GIF above the fold is the single biggest README conversion lever. -->

<!-- sync:badges -->
[![CI](https://github.com/Halo52418/zh-rag-eval/actions/workflows/ci.yml/badge.svg)](https://github.com/Halo52418/zh-rag-eval/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](pyproject.toml)

<!-- sync:why -->
## Why this exists

Most Chinese RAG repos ship a pipeline but no honest way to **measure** it, so claims like "better recall" or "cheaper" can't be checked. `zh-rag-eval` is the opposite: a tiny, framework-free retrieval pipeline whose real deliverable is a **reproducible benchmark** — a public Chinese QA set, scripted metrics, a results table checked into the repo, and one command to re-run the whole thing. If a number here is wrong, anyone can prove it in 30 seconds. That is the point.

<!-- sync:features -->
## Features

| | |
| --- | --- |
| **Reproducible by design** | Deterministic, dependency-free core. The "accessible" tier needs no GPU/API/downloads and reproduces byte-for-byte (a test asserts it). |
| **Honest, scriptable metrics** | `recall@k`, `MRR`, `answer_hit`, a faithfulness proxy, latency (p50/p95) and cost-per-query — each defined in [`docs/how-it-was-measured.md`](docs/how-it-was-measured.md). |
| **From-scratch pipeline** | Okapi BM25, sentence-aware chunker, reranker and extractive answerer — plain Python, no LangChain abstraction, fully walkable. |
| **Chinese-first retrieval** | Zero-dependency character-bigram tokenizer by default; optional `jieba` word segmentation. |
| **Two tiers** | An offline *accessible* tier (free, CI-safe) and optional *dense* / *API* tiers for stronger quality. |
| **Hard negatives built in** | Distractor "overview" passages keep the benchmark from trivially saturating, so configs actually differ. |

<!-- sync:quickstart -->
## Quickstart (under 5 minutes)

```bash
git clone https://github.com/Halo52418/zh-rag-eval
cd zh-rag-eval
pip install -e .          # core install has zero runtime dependencies
make bench                # or: python -m zh_rag_eval.run
```

Try a different configuration:

```bash
python -m zh_rag_eval.run --rerank overlap --tag rerank-overlap
python -m zh_rag_eval.run --top-k 1 --tag topk1
```

<!-- sync:results -->
## Results (seed `zh_qa` set, 30 questions, 41 passages)

Reproduce with `make compare`. Quality columns are deterministic; latency is wall-clock and machine-dependent (see [how it was measured](docs/how-it-was-measured.md)).

| config | recall@1 | recall@3 | MRR | answer_hit | faithfulness | cost/q |
| --- | --- | --- | --- | --- | --- | --- |
| accessible — BM25 (bigram), top-5, extractive | 0.867 | 1.000 | 0.933 | 0.900 | 1.000 | $0.00 |
| + overlap reranker | **0.900** | 1.000 | **0.950** | 0.900 | 1.000 | $0.00 |
| top-1 context only | 0.867 | 0.867 | 0.867 | 0.867 | 1.000 | $0.00 |

Reading: hard-negative passages push the gold doc out of rank-1 for ~13% of queries (recall@1 = 0.867) but it stays within the top-3 (recall@3 = 1.000); a cheap overlap reranker recovers part of the gap. Faithfulness is 1.0 because the extractive baseline copies its answer from retrieved text — it only becomes a discriminating metric under the generative tier.

<!-- sync:how-measured -->
## How it was measured

Every metric definition, the dataset, the relevance convention, the two model tiers, the reference hardware for latency, and the exact command that produced `results/results.csv` are written down in **[docs/how-it-was-measured.md](docs/how-it-was-measured.md)**. Assume a skeptical reader will try to break a number — this document is how they check.

<!-- sync:metrics -->
## Metrics at a glance

- **recall@k** — fraction of questions whose gold document appears in the top-k retrieved (document-level relevance).
- **MRR** — mean reciprocal rank of the first gold document.
- **answer_hit** — exact-substring match of the gold answer span in the produced answer (strict, reproducible).
- **faithfulness_proxy** — fraction of answer tokens grounded in the retrieved context (a lexical hallucination signal; the real model-based judge lives in the API tier).
- **latency** — mean / p50 / p95 wall-clock per query.
- **cost_per_query_usd** — 0 for the offline tier; computed from token usage × a configurable price for the API tier.

<!-- sync:design -->
## Design

```
question ──▶ chunker ──▶ BM25 retriever ──▶ reranker ──▶ answerer ──▶ metrics
             (sentence)   (Okapi, from      (none |       (extractive |
                           scratch)          overlap)      generative)
```

Each stage is a small, independently-testable module under [`src/zh_rag_eval/`](src/zh_rag_eval/). Design decisions and trade-offs are recorded in [`DECISIONS.md`](DECISIONS.md).

<!-- sync:extend -->
## Extending the benchmark

- **Add questions/passages:** drop JSONL into [`data/zh_qa/`](data/zh_qa/) (schema in its README). Keep each `answer` a verbatim span of its gold document.
- **Evaluate a new query set against the same corpus:** `python -m zh_rag_eval.run --questions path/to/questions.jsonl`.
- **Plug in dense retrieval or an LLM answerer:** install the `dense` / `api` extras and swap the stage — the metrics stay the same.

<!-- sync:roadmap -->
## Roadmap

- [ ] Dense-embedding retriever tier (`sentence-transformers`) and a BM25-vs-dense comparison on the hard negatives.
- [ ] Model-based RAGAS-style faithfulness judge in the API tier.
- [ ] A larger, community-contributed Chinese QA set with documented provenance.

<!-- sync:contributing -->
## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). This repo prioritizes **pedagogical clarity and benchmark integrity** over feature breadth, so some scope-expanding PRs may be respectfully declined — please open an issue first.

<!-- sync:credits -->
## Credits

This project reimplements standard algorithms (Okapi BM25) and is inspired by prior evaluation work (RAGAS-style faithfulness). Full attribution is in [CREDITS.md](CREDITS.md) and [NOTICE](NOTICE).

<!-- sync:license -->
## License

Code is licensed under [Apache-2.0](LICENSE). The seed dataset in `data/zh_qa/` is released under CC0-1.0 (see its README).
