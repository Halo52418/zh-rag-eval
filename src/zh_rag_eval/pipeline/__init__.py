"""The minimal RAG pipeline: chunk -> retrieve -> (rerank) -> answer.

Each stage is written from scratch in plain Python with no framework abstraction,
so the whole retrieval path is walkable and benchmarkable end to end.
"""

from zh_rag_eval.pipeline.answerer import ExtractiveAnswerer, build_answerer
from zh_rag_eval.pipeline.chunker import Chunker
from zh_rag_eval.pipeline.pipeline import RAGPipeline
from zh_rag_eval.pipeline.reranker import OverlapReranker, build_reranker
from zh_rag_eval.pipeline.retriever import BM25Retriever

__all__ = [
    "Chunker",
    "BM25Retriever",
    "OverlapReranker",
    "build_reranker",
    "ExtractiveAnswerer",
    "build_answerer",
    "RAGPipeline",
]
