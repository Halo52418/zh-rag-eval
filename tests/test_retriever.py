from zh_rag_eval.pipeline.retriever import BM25Retriever
from zh_rag_eval.types import Chunk


def _chunks():
    return [
        Chunk(id="c1", source_doc_id="d1", text="北京是中华人民共和国的首都。"),
        Chunk(id="c2", source_doc_id="d2", text="上海是重要的经济和金融中心。"),
        Chunk(id="c3", source_doc_id="d3", text="长城是世界文化遗产。"),
    ]


def test_relevant_chunk_ranked_first():
    retriever = BM25Retriever().index(_chunks())
    results = retriever.search("中国的首都是哪里", top_k=3)
    assert results
    assert results[0][0].source_doc_id == "d1"


def test_top_k_limits_results():
    retriever = BM25Retriever().index(_chunks())
    assert len(retriever.search("中心", top_k=1)) <= 1


def test_no_match_returns_empty():
    retriever = BM25Retriever().index(_chunks())
    assert retriever.search("xyz123不存在的词", top_k=3) == []


def test_deterministic_across_calls():
    retriever = BM25Retriever().index(_chunks())
    a = [c.id for c, _ in retriever.search("中国 中心", top_k=3)]
    b = [c.id for c, _ in retriever.search("中国 中心", top_k=3)]
    assert a == b
