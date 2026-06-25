"""The end-to-end RAG pipeline that ties the stages together."""

from __future__ import annotations

import time

from zh_rag_eval.config import RunConfig
from zh_rag_eval.pipeline.answerer import build_answerer
from zh_rag_eval.pipeline.chunker import Chunker
from zh_rag_eval.pipeline.reranker import build_reranker
from zh_rag_eval.pipeline.retriever import BM25Retriever
from zh_rag_eval.types import Document, Question, RAGResult


class RAGPipeline:
    """chunk -> retrieve -> rerank -> answer, with per-query timing."""

    def __init__(self, config: RunConfig) -> None:
        self.config = config
        self.chunker = Chunker(size=config.chunk_size, overlap=config.chunk_overlap)
        self.retriever = BM25Retriever(
            k1=config.bm25_k1, b=config.bm25_b, tokenizer=config.tokenizer
        )
        self.reranker = build_reranker(config.rerank, tokenizer=config.tokenizer)
        self.answerer = build_answerer(config.answerer, tokenizer=config.tokenizer)

    def index(self, corpus: list[Document]) -> RAGPipeline:
        chunks = self.chunker.split_corpus(corpus)
        self.retriever.index(chunks)
        return self

    def answer(self, question: Question) -> RAGResult:
        start = time.perf_counter()
        candidates = self.retriever.search(question.question, top_k=self.config.top_k)
        candidates = self.reranker.rerank(question.question, candidates)[: self.config.top_k]
        contexts = [chunk for chunk, _ in candidates]
        answer_text, in_tok, out_tok = self.answerer.answer(question.question, contexts)
        latency_ms = (time.perf_counter() - start) * 1000.0
        return RAGResult(
            question_id=question.id,
            answer=answer_text,
            retrieved_chunk_ids=[c.id for c in contexts],
            retrieved_doc_ids=[c.source_doc_id for c in contexts],
            contexts=[c.text for c in contexts],
            latency_ms=latency_ms,
            input_tokens=in_tok,
            output_tokens=out_tok,
        )
