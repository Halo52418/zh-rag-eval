import pytest

from zh_rag_eval.pipeline.chunker import Chunker, split_sentences
from zh_rag_eval.types import Document


def test_split_sentences_keeps_punctuation():
    assert split_sentences("你好。世界！") == ["你好。", "世界！"]


def test_short_doc_is_single_chunk():
    doc = Document(id="d1", title="t", text="北京是中国的首都。")
    chunks = Chunker(size=200, overlap=40).split_document(doc)
    assert len(chunks) == 1
    assert chunks[0].source_doc_id == "d1"
    assert chunks[0].id == "d1::chunk0"


def test_long_doc_splits_with_unique_ids():
    text = "".join(f"这是第{i}句话。" for i in range(50))
    doc = Document(id="d2", title="t", text=text)
    chunks = Chunker(size=60, overlap=10).split_document(doc)
    assert len(chunks) > 1
    assert len({c.id for c in chunks}) == len(chunks)
    assert all(c.source_doc_id == "d2" for c in chunks)


def test_invalid_overlap_rejected():
    with pytest.raises(ValueError):
        Chunker(size=100, overlap=100)
