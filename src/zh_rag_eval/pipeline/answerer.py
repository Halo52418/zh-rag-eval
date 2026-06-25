"""Answerers turn retrieved context into an answer string.

- ``ExtractiveAnswerer`` (default, offline): selects the single best-matching
  sentence from the top retrieved chunks by query-token overlap. It calls no
  model, so it is deterministic, free, and faithful *by construction* (the answer
  is copied from retrieved text). This makes it a clean retrieval-quality
  baseline; faithfulness only becomes a discriminating metric once a generative
  answerer is used. See docs/how-it-was-measured.md.
- ``GenerativeAnswerer`` (optional, ``api`` extra): sends the context to an
  OpenAI-compatible chat model. Not used for the headline reproducible benchmark.
"""

from __future__ import annotations

from zh_rag_eval.pipeline.chunker import split_sentences
from zh_rag_eval.tokenize import get_tokenizer
from zh_rag_eval.types import Chunk


class ExtractiveAnswerer:
    def __init__(self, tokenizer: str = "bigram") -> None:
        self._tokenize = get_tokenizer(tokenizer)

    def answer(self, question: str, contexts: list[Chunk]) -> tuple[str, int, int]:
        q_terms = set(self._tokenize(question))
        best_sentence = ""
        best_score = -1.0
        for chunk in contexts:
            for sentence in split_sentences(chunk.text):
                overlap = len(q_terms & set(self._tokenize(sentence)))
                if overlap > best_score:
                    best_score = overlap
                    best_sentence = sentence
        # Token accounting (input ~= question + contexts) is reported for parity
        # with the generative tier; the extractive tier costs nothing.
        input_tokens = len(q_terms) + sum(len(self._tokenize(c.text)) for c in contexts)
        output_tokens = len(self._tokenize(best_sentence))
        return best_sentence, input_tokens, output_tokens


class GenerativeAnswerer:
    """OpenAI-compatible generative answerer (optional `api` extra)."""

    _PROMPT = (
        "你是一个严谨的问答助手。只依据给定的资料回答问题，"
        "资料中没有的内容不要编造。\n\n资料：\n{context}\n\n问题：{question}\n答案："
    )

    def __init__(self, model: str = "gpt-4o-mini", tokenizer: str = "bigram") -> None:
        self.model = model
        self._tokenize = get_tokenizer(tokenizer)

    def answer(self, question: str, contexts: list[Chunk]) -> tuple[str, int, int]:
        try:
            from openai import OpenAI
        except ImportError as exc:  # pragma: no cover - exercised only without the extra
            raise ImportError(
                "The generative answerer requires the optional dependency. "
                "Install it with: pip install 'zh-rag-eval[api]'"
            ) from exc
        context = "\n".join(f"- {c.text}" for c in contexts)
        prompt = self._PROMPT.format(context=context, question=question)
        client = OpenAI()  # reads OPENAI_API_KEY / OPENAI_BASE_URL from env
        resp = client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
        )
        text = (resp.choices[0].message.content or "").strip()
        usage = resp.usage
        input_tokens = getattr(usage, "prompt_tokens", len(self._tokenize(prompt)))
        output_tokens = getattr(usage, "completion_tokens", len(self._tokenize(text)))
        return text, input_tokens, output_tokens


def build_answerer(name: str, tokenizer: str = "bigram"):
    if name == "extractive":
        return ExtractiveAnswerer(tokenizer=tokenizer)
    if name == "generative":
        return GenerativeAnswerer(tokenizer=tokenizer)
    raise KeyError(f"Unknown answerer {name!r}. Available: ['extractive', 'generative']")
