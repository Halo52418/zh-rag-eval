"""Guard that README.md and README.zh-CN.md stay structurally in sync."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from check_readme_sync import check  # noqa: E402


def test_readmes_in_sync():
    ok, message = check()
    assert ok, message
