from zh_rag_eval.tokenize import bigram_tokenize, get_tokenizer


def test_bigram_on_cjk():
    assert bigram_tokenize("中文检索") == ["中文", "文检", "检索"]


def test_single_cjk_char_kept():
    assert bigram_tokenize("水") == ["水"]


def test_latin_lowercased_and_split():
    assert bigram_tokenize("Hello World 80") == ["hello", "world", "80"]


def test_mixed_text():
    assert bigram_tokenize("RAG 检索") == ["rag", "检索"]


def test_get_tokenizer_unknown():
    try:
        get_tokenizer("nope")
    except KeyError:
        return
    raise AssertionError("expected KeyError for unknown tokenizer")
