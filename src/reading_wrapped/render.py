from __future__ import annotations

import calendar
import html as _html

from .stats import WrappedStats

# ---------------------------------------------------------------------------
# Design tokens
# ---------------------------------------------------------------------------
BG = "#0f0f0f"
SURFACE = "#1a1a1a"
SURFACE2 = "#242424"
GOLD = "#f5c518"
GOLD_DIM = "#c49a10"
TEXT = "#e8e8e8"
TEXT_DIM = "#888888"
ACCENT = "#2a2a2a"

# ---------------------------------------------------------------------------
# CSS
# ---------------------------------------------------------------------------
_CSS = f"""
*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}

body {{
    background: {BG};
    color: {TEXT};
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
    line-height: 1.6;
    padding: 0 0 60px 0;
}}

.hero {{
    text-align: center;
    padding: 80px 20px 60px;
    background: linear-gradient(180deg, #1a1200 0%, {BG} 100%);
    border-bottom: 1px solid {ACCENT};
}}

.hero .year {{
    font-size: clamp(80px, 20vw, 160px);
    font-weight: 900;
    color: {GOLD};
    line-height: 1;
    letter-spacing: -4px;
    text-shadow: 0 0 60px rgba(245,197,24,0.3);
}}

.hero .tagline {{
    font-size: clamp(18px, 3vw, 28px);
    color: {TEXT_DIM};
    margin-top: 12px;
    letter-spacing: 3px;
    text-transform: uppercase;
    font-weight: 300;
}}

.hero .subtitle {{
    font-size: 14px;
    color: #555;
    margin-top: 24px;
    letter-spacing: 1px;
}}

.container {{
    max-width: 900px;
    margin: 0 auto;
    padding: 0 24px;
}}

.section {{
    margin-top: 60px;
}}

.section-title {{
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 3px;
    text-transform: uppercase;
    color: {GOLD};
    margin-bottom: 24px;
    padding-bottom: 10px;
    border-bottom: 1px solid {ACCENT};
}}

/* --- Stat cards --- */
.stat-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 16px;
}}

.stat-card {{
    background: {SURFACE};
    border: 1px solid {ACCENT};
    border-radius: 12px;
    padding: 28px 20px;
    text-align: center;
}}

.stat-card .value {{
    font-size: clamp(32px, 6vw, 52px);
    font-weight: 800;
    color: {GOLD};
    line-height: 1;
}}

.stat-card .label {{
    font-size: 12px;
    color: {TEXT_DIM};
    margin-top: 8px;
    text-transform: uppercase;
    letter-spacing: 2px;
}}

/* --- Bar charts --- */
.bar-chart {{
    display: flex;
    align-items: flex-end;
    gap: 6px;
    height: 140px;
    padding-bottom: 28px;
    position: relative;
}}

.bar-wrap {{
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: flex-end;
    height: 100%;
}}

.bar {{
    width: 100%;
    background: {GOLD_DIM};
    border-radius: 4px 4px 0 0;
    min-height: 4px;
    transition: background 0.2s;
    position: relative;
}}

.bar.peak {{
    background: {GOLD};
    box-shadow: 0 0 12px rgba(245,197,24,0.4);
}}

.bar-label {{
    font-size: 10px;
    color: {TEXT_DIM};
    margin-top: 6px;
    text-align: center;
    white-space: nowrap;
    position: absolute;
    bottom: 0;
    left: 50%;
    transform: translateX(-50%);
}}

.bar-count {{
    font-size: 10px;
    color: {TEXT_DIM};
    margin-bottom: 4px;
}}

/* --- Top books --- */
.book-row {{
    display: flex;
    align-items: center;
    gap: 14px;
    margin-bottom: 16px;
}}

.book-rank {{
    font-size: 22px;
    font-weight: 900;
    color: {GOLD};
    width: 32px;
    text-align: right;
    flex-shrink: 0;
}}

.book-info {{
    flex: 1;
    min-width: 0;
}}

.book-title {{
    font-size: 15px;
    font-weight: 600;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    color: {TEXT};
}}

.book-bar-wrap {{
    flex: 2;
    background: {SURFACE2};
    border-radius: 4px;
    height: 10px;
    overflow: hidden;
}}

.book-bar {{
    height: 100%;
    background: {GOLD};
    border-radius: 4px;
    min-width: 4px;
}}

.book-count {{
    font-size: 13px;
    color: {TEXT_DIM};
    width: 50px;
    text-align: right;
    flex-shrink: 0;
}}

/* --- Streak card --- */
.streak-card {{
    background: linear-gradient(135deg, #1a1200 0%, {SURFACE} 100%);
    border: 1px solid {GOLD_DIM};
    border-radius: 16px;
    padding: 40px 32px;
    text-align: center;
}}

.streak-card .streak-number {{
    font-size: clamp(56px, 12vw, 96px);
    font-weight: 900;
    color: {GOLD};
    line-height: 1;
    text-shadow: 0 0 40px rgba(245,197,24,0.35);
}}

.streak-card .streak-label {{
    font-size: 14px;
    color: {TEXT_DIM};
    margin-top: 10px;
    text-transform: uppercase;
    letter-spacing: 3px;
}}

/* --- Top highlight --- */
.highlight-card {{
    background: {SURFACE};
    border-left: 4px solid {GOLD};
    border-radius: 0 12px 12px 0;
    padding: 28px 28px 28px 32px;
}}

.highlight-text {{
    font-size: 16px;
    font-style: italic;
    line-height: 1.8;
    color: {TEXT};
    margin-bottom: 16px;
}}

.highlight-meta {{
    font-size: 12px;
    color: {TEXT_DIM};
    display: flex;
    gap: 16px;
    flex-wrap: wrap;
}}

.highlight-meta span {{
    display: flex;
    align-items: center;
    gap: 4px;
}}

/* --- Footer --- */
.footer {{
    margin-top: 80px;
    padding: 24px;
    text-align: center;
    border-top: 1px solid {ACCENT};
    font-size: 12px;
    color: #444;
    letter-spacing: 1px;
}}

.footer a {{
    color: {GOLD_DIM};
    text-decoration: none;
}}

.footer a:hover {{
    color: {GOLD};
}}
"""


def _esc(s: str) -> str:
    return _html.escape(str(s))


def _fmt_num(n: int) -> str:
    return f"{n:,}"


def _bar_chart_monthly(stats: WrappedStats) -> str:
    month_abbr = [calendar.month_abbr[m] for m in range(1, 13)]
    counts = [stats.highlights_by_month.get(m, 0) for m in range(1, 13)]
    max_count = max(counts) if max(counts) > 0 else 1
    peak_month_num = max(stats.highlights_by_month, key=lambda m: stats.highlights_by_month[m])

    bars = []
    for i, (abbr, count) in enumerate(zip(month_abbr, counts)):
        month_num = i + 1
        pct = round(count / max_count * 100)
        peak_class = " peak" if month_num == peak_month_num else ""
        count_label = f'<div class="bar-count">{count if count else ""}</div>'
        bars.append(f"""
        <div class="bar-wrap">
            {count_label}
            <div class="bar{peak_class}" style="height:{pct}%"></div>
            <div class="bar-label">{abbr}</div>
        </div>""")

    return f'<div class="bar-chart">{"".join(bars)}</div>'


def _bar_chart_weekday(stats: WrappedStats) -> str:
    day_abbr = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    counts = [stats.highlights_by_weekday.get(d, 0) for d in range(7)]
    max_count = max(counts) if max(counts) > 0 else 1
    peak_wd = max(stats.highlights_by_weekday, key=lambda d: stats.highlights_by_weekday[d])

    bars = []
    for i, (abbr, count) in enumerate(zip(day_abbr, counts)):
        pct = round(count / max_count * 100)
        peak_class = " peak" if i == peak_wd else ""
        count_label = f'<div class="bar-count">{count if count else ""}</div>'
        bars.append(f"""
        <div class="bar-wrap">
            {count_label}
            <div class="bar{peak_class}" style="height:{pct}%"></div>
            <div class="bar-label">{abbr}</div>
        </div>""")

    return f'<div class="bar-chart">{"".join(bars)}</div>'


def _top_books_html(stats: WrappedStats) -> str:
    if not stats.top_books:
        return "<p>No data</p>"
    max_count = stats.top_books[0][1] if stats.top_books else 1
    rows = []
    for rank, (title, count) in enumerate(stats.top_books, 1):
        pct = round(count / max_count * 100)
        rows.append(f"""
        <div class="book-row">
            <div class="book-rank">#{rank}</div>
            <div class="book-info">
                <div class="book-title">{_esc(title)}</div>
            </div>
            <div class="book-bar-wrap">
                <div class="book-bar" style="width:{pct}%"></div>
            </div>
            <div class="book-count">{count} clips</div>
        </div>""")
    return "\n".join(rows)


def render_html(stats: WrappedStats) -> str:
    date_range = ""
    if stats.first_highlight_date and stats.last_highlight_date:
        date_range = (
            f"{stats.first_highlight_date.strftime('%b %d')} — "
            f"{stats.last_highlight_date.strftime('%b %d, %Y')}"
        )

    loc_str = ""
    if stats.top_highlight.location_start:
        loc_str = f"<span>Location {stats.top_highlight.location_start}</span>"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Reading Wrapped {stats.year}</title>
<style>
{_CSS}
</style>
</head>
<body>

<!-- HERO -->
<div class="hero">
    <div class="year">{stats.year}</div>
    <div class="tagline">Your Year in Reading</div>
    <div class="subtitle">{_esc(date_range)}</div>
</div>

<div class="container">

    <!-- NUMBERS -->
    <div class="section">
        <div class="section-title">By the Numbers</div>
        <div class="stat-grid">
            <div class="stat-card">
                <div class="value">{_fmt_num(stats.total_books)}</div>
                <div class="label">Books Read</div>
            </div>
            <div class="stat-card">
                <div class="value">{_fmt_num(stats.total_highlights)}</div>
                <div class="label">Highlights Made</div>
            </div>
            <div class="stat-card">
                <div class="value">{_fmt_num(stats.total_words_highlighted)}</div>
                <div class="label">Words Highlighted</div>
            </div>
            <div class="stat-card">
                <div class="value">{_fmt_num(stats.reading_days)}</div>
                <div class="label">Reading Days</div>
            </div>
        </div>
    </div>

    <!-- TOP BOOKS -->
    <div class="section">
        <div class="section-title">Top Books</div>
        {_top_books_html(stats)}
    </div>

    <!-- READING TIMELINE -->
    <div class="section">
        <div class="section-title">Reading Timeline — Highlights per Month</div>
        {_bar_chart_monthly(stats)}
    </div>

    <!-- BEST DAY -->
    <div class="section">
        <div class="section-title">Best Day to Read</div>
        {_bar_chart_weekday(stats)}
        <p style="margin-top:16px; font-size:14px; color:{TEXT_DIM};">
            You highlighted most on <span style="color:{GOLD}; font-weight:700;">{_esc(stats.peak_weekday)}s</span>.
            Your busiest month was <span style="color:{GOLD}; font-weight:700;">{_esc(stats.peak_month)}</span>.
        </p>
    </div>

    <!-- STREAK -->
    <div class="section">
        <div class="section-title">Longest Reading Streak</div>
        <div class="streak-card">
            <div class="streak-number">{stats.longest_streak_days}</div>
            <div class="streak-label">days straight</div>
        </div>
    </div>

    <!-- TOP HIGHLIGHT -->
    <div class="section">
        <div class="section-title">Top Highlight</div>
        <div class="highlight-card">
            <div class="highlight-text">&ldquo;{_esc(stats.top_highlight.text)}&rdquo;</div>
            <div class="highlight-meta">
                <span style="color:{GOLD}; font-weight:600;">{_esc(stats.top_highlight.book_title)}</span>
                {loc_str}
                <span>{stats.top_highlight.word_count()} words</span>
            </div>
        </div>
    </div>

</div><!-- /container -->

<div class="footer">
    Generated by <a href="https://github.com/nord342/reading-wrapped">reading-wrapped</a>
    &nbsp;&middot;&nbsp; {stats.year}
</div>

</body>
</html>"""
