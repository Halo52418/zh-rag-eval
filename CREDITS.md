# Credits & Acknowledgements

zh-rag-eval reimplements standard, well-documented algorithms in plain Python.
Nothing here is copied line-by-line from another repository; where the design was
informed by prior work, it is credited below. If you believe an attribution is
missing or wrong, please open an issue — getting this right matters.

## Algorithms reimplemented from public descriptions

- **Okapi BM25** — the retriever in [`src/zh_rag_eval/pipeline/retriever.py`](src/zh_rag_eval/pipeline/retriever.py)
  is a from-scratch implementation of the Okapi BM25 ranking function as described
  in Robertson & Zaragoza, *"The Probabilistic Relevance Framework: BM25 and
  Beyond"* (2009). No BM25 library code was used.

## Concepts that inspired the metrics

- **Faithfulness / groundedness** — the `faithfulness_proxy` metric is a simplified,
  lexical stand-in for the model-based faithfulness idea popularized by
  **RAGAS** (Es et al., *"RAGAS: Automated Evaluation of Retrieval Augmented
  Generation"*). The proxy here is intentionally not the RAGAS metric; it is a
  cheap, reproducible signal, with the real judge planned for the optional API tier.
- **Hit-rate / recall@k and MRR** are standard information-retrieval metrics.

## Optional dependencies (not bundled)

- [`jieba`](https://github.com/fxsjy/jieba) — optional Chinese word segmentation
  tokenizer (MIT License). Only imported when the `jieba` extra is installed.
- [`sentence-transformers`](https://github.com/UKPLab/sentence-transformers) —
  optional dense-retriever tier (Apache-2.0). Not yet wired in.
- [`openai`](https://github.com/openai/openai-python) — optional generative
  answerer tier (Apache-2.0).

## On the phrase "from scratch"

Within this repo, "from scratch" refers specifically to the BM25 retriever, the
chunker, the rerankers, the extractive answerer, and the metric implementations,
which are written here directly rather than imported from a framework. It does not
imply novelty of the underlying algorithms, which are standard and credited above.
