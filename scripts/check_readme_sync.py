#!/usr/bin/env python
"""Fail if README.md and README.zh-CN.md drift out of structural sync.

Both READMEs embed ordered section anchors as HTML comments, e.g.
``<!-- sync:quickstart -->``. This check asserts the two files contain the same
ordered sequence of anchor ids, so a section added/removed/reordered in one
language but not the other breaks CI. It does not (and cannot) check that the
prose is a faithful translation — only that the structure stays aligned.
"""

from __future__ import annotations

import re
from pathlib import Path

_ANCHOR_RE = re.compile(r"<!--\s*sync:([a-z0-9_-]+)\s*-->")

ROOT = Path(__file__).resolve().parent.parent
EN = ROOT / "README.md"
ZH = ROOT / "README.zh-CN.md"


def extract_anchors(path: Path) -> list[str]:
    return _ANCHOR_RE.findall(path.read_text(encoding="utf-8"))


def check(en_path: Path = EN, zh_path: Path = ZH) -> tuple[bool, str]:
    en = extract_anchors(en_path)
    zh = extract_anchors(zh_path)
    if not en:
        return False, f"no sync anchors found in {en_path.name}"
    if en == zh:
        return True, f"READMEs in sync ({len(en)} anchors)"
    return False, (
        "README structure drift:\n"
        f"  {en_path.name}: {en}\n"
        f"  {zh_path.name}: {zh}"
    )


def main() -> int:
    ok, message = check()
    print(message)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
