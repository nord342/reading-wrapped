from __future__ import annotations

from pathlib import Path

from reading_wrapped.parser import parse_clippings
from reading_wrapped.render import render_html
from reading_wrapped.stats import compute_stats

FIXTURE = Path(__file__).parent / "fixtures" / "sample_clippings.txt"


def _stats():
    clips = parse_clippings(FIXTURE)
    return compute_stats(clips, 2025)


def test_output_is_html():
    """render_html must return a string containing a valid HTML document root."""
    html = render_html(_stats())
    assert isinstance(html, str)
    assert "<html" in html
    assert "</html>" in html


def test_contains_book_titles():
    """All top-book titles should appear in the rendered output."""
    stats = _stats()
    html = render_html(stats)
    for title, _ in stats.top_books:
        assert title in html, f"Expected book title '{title}' in HTML output"


def test_contains_year():
    """The report year should be prominently present in the output."""
    html = render_html(_stats())
    assert "2025" in html


def test_contains_highlight_text():
    """The top highlight's text should appear in the output."""
    stats = _stats()
    html = render_html(stats)
    # At least the first few words of the top highlight should be present
    first_words = " ".join(stats.top_highlight.text.split()[:5])
    assert first_words in html
