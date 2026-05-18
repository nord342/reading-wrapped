from __future__ import annotations

from pathlib import Path

import pytest

from reading_wrapped.parser import Clipping, parse_clippings, slugify

FIXTURE = Path(__file__).parent / "fixtures" / "sample_clippings.txt"


def test_parse_count():
    """10 raw entries minus 1 duplicate = 9 unique clippings."""
    clips = parse_clippings(FIXTURE)
    assert len(clips) == 9


def test_dedup_keeps_longest():
    """Duplicate at Location 680-695 should keep the longer text."""
    clips = parse_clippings(FIXTURE)
    loc_680 = [c for c in clips if c.location_start == 680]
    assert len(loc_680) == 1
    # Longer version mentions "No one achieves great things overnight"
    assert "No one achieves great things overnight" in loc_680[0].text


def test_i18n_spanish_entry_parsed():
    """Spanish 'Su subrayado' header should be recognised as a highlight with date and location."""
    clips = parse_clippings(FIXTURE)
    spanish = [c for c in clips if "ruthlessly protect" in c.text]
    assert len(spanish) == 1
    assert spanish[0].kind == "highlight"
    assert spanish[0].book_title == "Deep Work"
    assert spanish[0].location_start == 1160
    assert spanish[0].added_at is not None
    assert spanish[0].added_at.year == 2025


def test_skips_malformed(tmp_path: Path):
    """A file with only a separator should yield no clippings."""
    bad = tmp_path / "bad.txt"
    bad.write_text("==========\n", encoding="utf-8")
    clips = parse_clippings(bad)
    assert clips == []


def test_slugify():
    assert slugify("Thinking, Fast and Slow") == "thinking-fast-and-slow"
    assert slugify("  Deep Work! ") == "deep-work"
