# Design decisions (and what I'd do differently)

A short log of the non-obvious choices in this repo, why they were made, and the
trade-offs I'm aware of. The goal is that someone reading the code — or
interviewing me about it — can see the reasoning, not just the result.

## 1. The core has zero runtime dependencies

**Decision.** The default ("accessible") tier uses only the Python standard
library — BM25, chunking, metrics are all hand-written.
**Why.** Reproducibility is the product. A benchmark that needs a specific GPU,
model download, or API key is a benchmark almost no one can re-run, so its numbers
can't be trusted. Zero-dep means `make bench` produces byte-identical quality
metrics on a laptop, in CI, and in Docker (a test asserts this).
**Trade-off.** Lexical BM25 is weaker than dense retrieval. That's fine: the
accessible tier is the honest, reproducible *floor*, and the dense/API tiers
(optional extras) are where stronger quality lives.

## 2. Character-bigram tokenizer as the default for Chinese

**Decision.** Default tokenizer emits CJK character bigrams ("中文检索" →
中文/文检/检索) instead of using a word segmenter.
**Why.** Word segmentation (jieba) is a dependency and is non-deterministic across
versions. Character bigrams are a strong, classic lexical unit for Chinese IR and
keep the default deterministic and dependency-free.
**Trade-off.** Bigrams over-match on common characters; jieba usually retrieves a
bit better. So jieba is offered as an opt-in tokenizer, just not the reproducible
default.

## 3. Document-level relevance for recall

**Decision.** A retrieved chunk counts as relevant if its *source document* is a
gold document, not if the specific chunk is labeled.
**Why.** Chunk-level gold labels are expensive and brittle to author for a seed
set. Document-level is a slightly conservative, clearly-defined proxy.
**Trade-off.** It can over-credit retrieval when a long document has one relevant
sentence. Documented explicitly in `docs/how-it-was-measured.md`.

## 4. Hard-negative "overview" passages in the corpus

**Decision.** The corpus includes topically-adjacent passages that echo question
phrasing but contain no specific answer.
**Why.** Without them, bigram-BM25 scored 1.0 on everything — a saturated benchmark
measures nothing and reads as rigged. Hard negatives create realistic retrieval
competition (recall@1 ≈ 0.87 while recall@3 = 1.0), which is what makes config
differences visible.
**Trade-off.** The exact recall numbers depend on how aggressive the negatives are;
they are part of the dataset and versioned with it.

## 5. Extractive answerer as the default, faithfulness as a proxy

**Decision.** The offline answerer extracts the best-matching sentence; the
faithfulness metric is a lexical grounding score.
**Why.** A model-free answerer keeps the headline benchmark free and deterministic.
The extractive answer is faithful by construction, so faithfulness ≈ 1.0 — and that
is stated plainly rather than hidden.
**What I'd do differently / next.** Wire the generative (API) tier and a RAGAS-style
model judge so faithfulness becomes a discriminating metric, and add a dense
retriever to quantify the lexical-vs-dense gap on the hard negatives.

## 6. Two committed result files

**Decision.** `results/results.csv` holds the single canonical default-config run;
`results/comparison.csv` holds the config sweep.
**Why.** Keeps the headline reproducible number unambiguous while still showing that
the harness differentiates configurations.
**Trade-off.** Latency columns are wall-clock and will differ per machine; only the
quality columns are meant to reproduce exactly.
