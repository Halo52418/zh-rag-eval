"""Tokenization for Chinese + mixed text.

Two tokenizers are provided:

- ``bigram`` (default): zero-dependency. Latin/digit runs become lowercased word
  tokens; CJK runs become overlapping character bigrams (e.g. "中文检索" ->
  ["中文", "文检", "检索"]). Character bigrams are a well-known, surprisingly
  strong lexical unit for Chinese BM25 and keep the core install dependency-free
  and deterministic.
- ``jieba``: optional, requires ``pip install 'zh-rag-eval[jieba]'``. Uses real
  word segmentation, which usually retrieves better but adds a dependency and is
  not used for the headline reproducible benchmark.

Keeping the default deterministic and dependency-free is what makes ``make bench``
reproduce identically everywhere — see docs/how-it-was-measured.md.
"""

from __future__ import annotations

import re

# Match a run of latin letters/digits, OR a run of CJK characters.
_SEGMENT_RE = re.compile(r"[a-z0-9]+|[一-鿿㐀-䶿]+")


def bigram_tokenize(text: str) -> list[str]:
    """Tokenize ``text`` into latin words + CJK character bigrams. Deterministic."""
    tokens: list[str] = []
    for match in _SEGMENT_RE.finditer(text.lower()):
        seg = match.group()
        if seg[0].isascii():
            tokens.append(seg)
        elif len(seg) == 1:
            tokens.append(seg)
        else:
            tokens.extend(seg[i : i + 2] for i in range(len(seg) - 1))
    return tokens


def jieba_tokenize(text: str) -> list[str]:
    """Tokenize using jieba word segmentation. Requires the ``jieba`` extra."""
    try:
        import jieba
    except ImportError as exc:  # pragma: no cover - exercised only without the extra
        raise ImportError(
            "The 'jieba' tokenizer requires the optional dependency. "
            "Install it with: pip install 'zh-rag-eval[jieba]'"
        ) from exc
    return [tok for tok in jieba.lcut(text.lower()) if tok.strip()]


_TOKENIZERS = {
    "bigram": bigram_tokenize,
    "jieba": jieba_tokenize,
}


def get_tokenizer(name: str = "bigram"):
    """Return a tokenizer callable by name. Raises ``KeyError`` on unknown names."""
    if name not in _TOKENIZERS:
        raise KeyError(f"Unknown tokenizer {name!r}. Available: {sorted(_TOKENIZERS)}")
    return _TOKENIZERS[name]
