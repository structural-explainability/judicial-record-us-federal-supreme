"""Tests for source index validation."""

import pytest

from judicial_record_us_federal_supreme.validate_local import _validate_source_index


def test_validate_source_index_missing(tmp_path):
    with pytest.raises(FileNotFoundError, match="Missing required source index"):
        _validate_source_index(tmp_path)
