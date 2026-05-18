from __future__ import annotations

import calendar
from dataclasses import dataclass, field
from datetime import date, timedelta

from .parser import Clipping


@dataclass
class WrappedStats:
    year: int
    total_highlights: int
    total_books: int
    total_words_highlighted: int
    top_books: list[tuple[str, int]]  # (title, count), top 5 desc
    top_highlight: Clipping
    highlights_by_month: dict[int, int]   # 1-12 -> count
    highlights_by_weekday: dict[int, int] # 0=Mon..6=Sun -> count
    peak_month: str
    peak_weekday: str
    first_highlight_date: date | None
    last_highlight_date: date | None
    reading_days: int
    longest_streak_days: int
    all_books: list[str]  # sorted by first highlight date


def _longest_streak(days: set[date]) -> int:
    if not days:
        return 0
    sorted_days = sorted(days)
    best = current = 1
    for i in range(1, len(sorted_days)):
        if sorted_days[i] - sorted_days[i - 1] == timedelta(days=1):
            current += 1
            best = max(best, current)
        else:
            current = 1
    return best


def compute_stats(clippings: list[Clipping], year: int) -> WrappedStats:
    """Compute wrapped stats for the given year. Raises ValueError if no data."""
    highlights = [
        c for c in clippings
        if c.kind == "highlight"
        and c.added_at is not None
        and c.added_at.year == year
    ]

    if not highlights:
        raise ValueError(f"No highlights found for year {year}.")

    # Unique books ordered by first highlight date
    book_first_seen: dict[str, date] = {}
    book_count: dict[str, int] = {}
    for c in highlights:
        d = c.added_at.date()  # type: ignore[union-attr]
        if c.book_title not in book_first_seen or d < book_first_seen[c.book_title]:
            book_first_seen[c.book_title] = d
        book_count[c.book_title] = book_count.get(c.book_title, 0) + 1

    all_books = sorted(book_first_seen.keys(), key=lambda t: book_first_seen[t])
    top_books = sorted(book_count.items(), key=lambda x: x[1], reverse=True)[:5]

    # Monthly and weekday breakdown
    highlights_by_month: dict[int, int] = {m: 0 for m in range(1, 13)}
    highlights_by_weekday: dict[int, int] = {d: 0 for d in range(7)}
    reading_day_set: set[date] = set()
    dates: list[date] = []

    for c in highlights:
        dt = c.added_at  # type: ignore[union-attr]
        highlights_by_month[dt.month] = highlights_by_month.get(dt.month, 0) + 1
        highlights_by_weekday[dt.weekday()] = highlights_by_weekday.get(dt.weekday(), 0) + 1
        d = dt.date()
        reading_day_set.add(d)
        dates.append(d)

    peak_month_num = max(highlights_by_month, key=lambda m: highlights_by_month[m])
    peak_month = calendar.month_name[peak_month_num]

    peak_weekday_num = max(highlights_by_weekday, key=lambda d: highlights_by_weekday[d])
    peak_weekday = calendar.day_name[peak_weekday_num]

    top_highlight = max(highlights, key=lambda c: c.word_count())

    total_words = sum(c.word_count() for c in highlights)

    return WrappedStats(
        year=year,
        total_highlights=len(highlights),
        total_books=len(book_count),
        total_words_highlighted=total_words,
        top_books=top_books,
        top_highlight=top_highlight,
        highlights_by_month=highlights_by_month,
        highlights_by_weekday=highlights_by_weekday,
        peak_month=peak_month,
        peak_weekday=peak_weekday,
        first_highlight_date=min(dates) if dates else None,
        last_highlight_date=max(dates) if dates else None,
        reading_days=len(reading_day_set),
        longest_streak_days=_longest_streak(reading_day_set),
        all_books=all_books,
    )
