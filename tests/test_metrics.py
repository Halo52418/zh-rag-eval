from zh_rag_eval.config import CostModel
from zh_rag_eval.metrics import (
    answer_hit,
    cost_usd,
    grounding_score,
    latency_stats,
    recall_at_k,
    reciprocal_rank,
)


def test_recall_hit_and_miss():
    assert recall_at_k({"d1"}, ["d2", "d1", "d3"], k=2) == 1.0
    assert recall_at_k({"d1"}, ["d2", "d3", "d1"], k=2) == 0.0
    assert recall_at_k(set(), ["d1"], k=1) == 0.0


def test_reciprocal_rank():
    assert reciprocal_rank({"d1"}, ["d2", "d1", "d3"]) == 0.5
    assert reciprocal_rank({"d9"}, ["d2", "d1"]) == 0.0


def test_answer_hit_substring_and_alias():
    assert answer_hit("首都是北京。", "北京") == 1.0
    assert answer_hit("答案是上海", "北京", aliases=("上海",)) == 1.0
    assert answer_hit("不相关", "北京") == 0.0


def test_grounding_score():
    assert grounding_score("北京", ["北京是首都"]) == 1.0
    assert grounding_score("", ["x"]) == 0.0
    # an answer token absent from context lowers the score
    assert grounding_score("北京东京", ["北京是首都"]) < 1.0


def test_latency_stats_and_cost():
    stats = latency_stats([10.0, 20.0, 30.0])
    assert stats["latency_mean_ms"] == 20.0
    assert cost_usd(0, 0, CostModel()) == 0.0
    assert cost_usd(1000, 1000, CostModel(1.0, 2.0)) == 3.0
