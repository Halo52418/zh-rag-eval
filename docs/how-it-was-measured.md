# How it was measured

This document defines every number in the benchmark precisely enough that a
skeptical reader can re-derive or refute it. If something here is unclear or wrong,
that is a bug — please open an issue.

## TL;DR — reproduce everything

```bash
pip install -e ".[dev]"
make bench       # -> results/results.csv  (canonical default config)
make compare     # -> results/comparison.csv (the config sweep in the README)
```

The **quality** metrics are deterministic and reproduce byte-for-byte everywhere
(a test, `tests/test_evaluate_reproducible.py`, asserts this). The **latency**
columns are wall-clock and will differ by machine — see [Latency](#latency).

## The dataset

- Location: [`data/zh_qa/`](../data/zh_qa/) — `corpus.jsonl` (41 passages) and
  `questions.jsonl` (30 questions).
- Hand-authored for this repo; passages paraphrase widely-known, uncontroversial
  facts in the authors' own words. Released under CC0-1.0. See the dataset README
  for provenance.
- Each `answer` is a **verbatim substring** of its gold document. This is what makes
  the model-free `answer_hit` well-defined.
- The corpus deliberately includes **hard-negative "overview" passages** (e.g.
  `doc_rivers_overview`) that echo question phrasing but contain no specific answer.
  They create realistic retrieval competition so the benchmark does not saturate.

## The pipeline that produced the numbers

`question → chunker → BM25 retriever → reranker → answerer`, all in
[`src/zh_rag_eval/`](../src/zh_rag_eval/). The canonical (`accessible`) config:

| field | value |
| --- | --- |
| chunk_size / overlap | 200 / 40 characters |
| tokenizer | `bigram` (CJK character bigrams, zero-dependency) |
| retriever | Okapi BM25, `k1=1.5`, `b=0.75` |
| top_k | 5 |
| reranker | none |
| answerer | extractive (model-free) |

## Metric definitions

### recall@k (a.k.a. hit-rate@k)

For each question, **1.0 if any gold document appears among the top-k retrieved
chunks' source documents, else 0.0**; reported as the mean over questions.
Relevance is **document-level**: a chunk is relevant iff its `source_doc_id` is in
the question's `gold_doc_ids`. This is a slightly conservative, clearly-defined
proxy (see [DECISIONS.md](../DECISIONS.md) §3).

### MRR (mean reciprocal rank)

Mean of `1 / rank`, where `rank` is the position of the first gold document in the
retrieved list (0 if none retrieved).

### answer_hit

**1.0 if the gold answer span (or a listed alias) is an exact substring of the
produced answer, else 0.0**; mean over questions. Deliberately strict and
reproducible — it rewards extracting the correct span and makes no attempt to judge
semantic equivalence (which would require a model and break reproducibility).

### faithfulness_proxy

Fraction of the answer's distinct tokens that also appear in the retrieved context,
averaged over questions. This is a **lexical proxy**, not a semantic judgment: it
flags an answer that introduces tokens absent from the evidence (a cheap
hallucination signal). For the extractive baseline the answer is copied from
context, so this is **≈ 1.0 by construction** — faithfulness only becomes a
discriminating metric under the generative tier, where a RAGAS-style model judge is
planned. Do not read the 1.0 here as "the system never hallucinates"; read it as
"an extractive answerer cannot, by definition."

### latency

Per-query wall-clock time (retrieval + rerank + answer), reported as
mean / p50 / p95 (nearest-rank percentile). **Machine-dependent.**

- Reference run hardware: a developer laptop (x86-64, Windows, CPython 3.12),
  no GPU. Typical numbers there are well under 1 ms/query because the corpus is
  tiny and the pipeline is pure-Python lexical.
- Because latency is not reproducible across machines, it is excluded from the
  README's headline comparison and from the reproducibility test.

### cost_per_query_usd

`(input_tokens × input_price + output_tokens × output_price) / num_questions`,
using the `CostModel` in the config. The offline tier calls no model, so its price
is `0.0` and therefore its cost is exactly `$0.00`. For the API tier, set real
per-1K-token prices so the figure reflects your provider; the "tokens" for the
offline tier are tokenizer tokens, reported only for parity.

## What these numbers do and do not show

- They **do** show that a simple, dependency-free lexical pipeline retrieves the
  gold passage within the top-3 for every seed question, that hard negatives cost
  it ~13% of rank-1 hits, and that a cheap reranker recovers part of that.
- They **do not** show real generation quality or semantic faithfulness — the
  extractive baseline sidesteps both. Those require the generative/dense tiers,
  which are on the roadmap, and their numbers will be reported here the same way:
  with the exact config and a one-command reproduction.
