from zh_rag_eval.config import RunConfig
from zh_rag_eval.pipeline import RAGPipeline
from zh_rag_eval.types import Document, Question


def _corpus():
    return [
        Document(id="d1", title="北京", text="北京是中华人民共和国的首都。"),
        Document(id="d2", title="上海", text="上海是重要的经济和金融中心。"),
    ]


def test_pipeline_retrieves_and_answers():
    pipeline = RAGPipeline(RunConfig(top_k=2)).index(_corpus())
    result = pipeline.answer(
        Question(id="q1", question="中国的首都是哪里？", answer="北京", gold_doc_ids=("d1",))
    )
    assert "d1" in result.retrieved_doc_ids
    assert "北京" in result.answer
    assert result.latency_ms >= 0.0
