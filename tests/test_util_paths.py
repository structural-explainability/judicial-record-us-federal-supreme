"""Tests for path helpers."""

from pathlib import Path

from judicial_record_us_federal_supreme.utils.path_utils import find_repo_root


def test_find_repo_root_accepts_explicit_path(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    root.mkdir()

    assert find_repo_root(root) == root.resolve()
