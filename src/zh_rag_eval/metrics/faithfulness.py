"""Faithfulness (groundedness) proxy.

``grounding_score`` measures the fraction of the answer's content tokens that
also appear in the retrieved context. It is a **lexical proxy**: it detects an
answer that introduces tokens absent from the evidence (a cheap hallucination
signal) but cannot judge semantic faithfulness. For the extractive baseline the
answer is copied from context, so this is ~1.0 by construction — which is exactly
why faithfulness only becomes discriminating with a generative answerer. The
model-based RAGAS-style faithfulness judge is the real metric and lives behind
the optional ``api`` tier. This is stated plainly in docs/how-it-was-measured.md
so no one mistakes the proxy for the real thing.
"""

from __future__ import annotations

from zh_rag_eval.tokenize import get_tokenizer


def grounding_score(answer: str, contexts: list[str], tokenizer: str = "bigram") -> float:
    """Fraction of distinct answer tokens that occur somewhere in the contexts."""
    tokenize = get_tokenizer(tokenizer)
    answer_tokens = set(tokenize(answer))
    if not answer_tokens:
        return 0.0
    context_tokens: set[str] = set()
    for ctx in contexts:
        context_tokens.update(tokenize(ctx))
    grounded = answer_tokens & context_tokens
    return len(grounded) / len(answer_tokens)
