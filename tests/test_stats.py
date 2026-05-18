from __future__ import annotations

from pathlib import Path

import pytest

from reading_wrapped.parser import parse_clippings
from reading_wrapped.stats import compute_stats

FIXTURE = Path(__file__).parent / "fixtures" / "sample_clippings.txt"


def _clips():
    return parse_clippings(FIXTURE)


def test_top_books_order():
    """Top books should be sorted descending by highlight count."""
    stats = compute_stats(_clips(), 2025)
    counts = [count for _, count in stats.top_books]
    assert counts == sorted(counts, reverse=True)


def test_top_books_correct():
    """All three books have exactly 3 highlights each after dedup."""
    stats = compute_stats(_clips(), 2025)
    assert len(stats.top_books) == 3
    titles = [t for t, _ in stats.top_books]
    assert "Atomic Habits" in titles
    assert "Deep Work" in titles
    assert "Thinking, Fast and Slow" in titles
    # All tied at 3
    assert all(count == 3 for _, count in stats.top_books)


def test_peak_month():
    """March has 3 highlights (Mar 3, 4, 5); August also has 3 (Aug 14, 15, 16)."""
    stats = compute_stats(_clips(), 2025)
    # Both March and August have 3 highlights — peak is whichever comes first in the dict
    assert stats.peak_month in ("March", "August")


def test_total_words_positive():
    stats = compute_stats(_clips(), 2025)
    assert stats.total_words_highlighted > 0
    # 9 highlights totalling ~192 words (verified against fixture)
    assert stats.total_words_highlighted >= 150


def test_streak_calculation():
    """Jan 15, Feb 7-8, Mar 3-4-5, Aug 14-15-16 → longest streak = 3."""
    stats = compute_stats(_clips(), 2025)
    assert stats.longest_streak_days == 3


def test_year_filter_excludes_other_years(tmp_path: Path):
    """Entries from a different year should be excluded from stats."""
    clippings_txt = tmp_path / "My Clippings.txt"
    clippings_txt.write_text(
        "Some Book (Author)\n"
        "- Your Highlight on page 1 | Location 1-5 | Added on Monday, June 2, 2024 10:00:00 AM\n"
        "\n"
        "This is from 2024.\n"
        "==========\n",
        encoding="utf-8",
    )
    clips = parse_clippings(clippings_txt)
    with pytest.raises(ValueError, match="2025"):
        compute_stats(clips, 2025)


def test_reading_days_correct():
    stats = compute_stats(_clips(), 2025)
    # Unique dates: Jan 15, Feb 7, Feb 8, Mar 3, Mar 4, Mar 5, Aug 14, Aug 15, Aug 16 = 9 days
    assert stats.reading_days == 9
    assert stats.total_books == 3
