"""zh-rag-eval: a reproducible evaluation harness and benchmark for Chinese RAG.

The package is intentionally small and dependency-free at its core so that the
"accessible" benchmark tier reproduces identically on a laptop, in CI, and in
Docker — no GPU, no API key, no model download required.
"""

__version__ = "0.1.0"

__all__ = ["__version__"]
