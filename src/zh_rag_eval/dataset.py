"""Load a benchmark dataset (corpus + questions) from JSONL files.

A dataset directory contains:
- ``corpus.jsonl``   : one document per line -> {"id", "title", "text"}
- ``questions.jsonl``: one question per line -> {"id", "question", "answer",
                       "gold_doc_ids", "answer_aliases"?}
"""

from __future__ import annotations

import json
from pathlib import Path

from zh_rag_eval.types import Document, Question


def _read_jsonl(path: Path) -> list[dict]:
    rows: list[dict] = []
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def load_corpus(data_dir: str | Path) -> list[Document]:
    rows = _read_jsonl(Path(data_dir) / "corpus.jsonl")
    return [Document(id=r["id"], title=r.get("title", ""), text=r["text"]) for r in rows]


def load_questions(path: str | Path) -> list[Question]:
    """Load questions from a JSONL file, or from ``<dir>/questions.jsonl``."""
    p = Path(path)
    if p.is_dir():
        p = p / "questions.jsonl"
    rows = _read_jsonl(p)
    return [
        Question(
            id=r["id"],
            question=r["question"],
            answer=r["answer"],
            gold_doc_ids=tuple(r["gold_doc_ids"]),
            answer_aliases=tuple(r.get("answer_aliases", [])),
        )
        for r in rows
    ]
