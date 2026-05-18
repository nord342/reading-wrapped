from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

# ---------------------------------------------------------------------------
# i18n header patterns
# Kindle uses different wording depending on device locale.
# ---------------------------------------------------------------------------
_KIND_PATTERNS: list[tuple[str, str]] = [
    # English
    (r"Your Highlight", "highlight"),
    (r"Your Note", "note"),
    (r"Your Bookmark", "bookmark"),
    # Spanish
    (r"Su subrayado", "highlight"),
    (r"Tu subrayado", "highlight"),
    (r"Su nota", "note"),
    (r"Tu nota", "note"),
    (r"Su marcador", "bookmark"),
    # German
    (r"Ihre Markierung", "highlight"),
    (r"Ihre Notiz", "note"),
    (r"Ihr Lesezeichen", "bookmark"),
    # French
    (r"Votre surlignement", "highlight"),
    (r"Votre note", "note"),
    (r"Votre signet", "bookmark"),
]

_DATE_PATTERNS = [
    # English: "Added on Sunday, August 4, 2024 10:15:30 AM"
    r"Added on \w+,\s+(\w+ \d+,\s+\d{4}\s+\d+:\d+:\d+\s+[AP]M)",
    # Spanish: "Añadido el domingo, 4 de agosto de 2024 10:15:30"
    r"Añadido el \w+,\s+(\d+ de \w+ de \d{4}\s+\d+:\d+:\d+)",
    # German: "Hinzugefügt am Sonntag, 4. August 2024 10:15:30 Uhr"
    r"Hinzugef.gt am \w+,\s+(\d+\.\s+\w+ \d{4}\s+\d+:\d+:\d+)",
    # French: "Ajouté le dimanche 4 août 2024 10:15:30"
    r"Ajouté le \w+ (\d+ \w+ \d{4}\s+\d+:\d+:\d+)",
]

_DATE_FORMATS = [
    "%B %d, %Y %I:%M:%S %p",
    "%B %d, %Y %H:%M:%S",
]

# Spanish/French month names → English equivalents for strptime
_MONTH_TRANSLATIONS: dict[str, str] = {
    # Spanish
    "enero": "January", "febrero": "February", "marzo": "March",
    "abril": "April", "mayo": "May", "junio": "June",
    "julio": "July", "agosto": "August", "septiembre": "September",
    "octubre": "October", "noviembre": "November", "diciembre": "December",
    # German
    "januar": "January", "februar": "February", "märz": "March",
    "april": "April", "mai": "May", "juni": "June",
    "juli": "July", "august": "August", "september": "September",
    "oktober": "October", "november": "November", "dezember": "December",
    # French
    "janvier": "January", "février": "February", "mars": "March",
    "avril": "April", "juin": "June", "juillet": "July",
    "août": "August", "septembre": "September", "octobre": "October",
}

_SEPARATOR = "=========="


def _translate_month(s: str) -> str:
    """Replace i18n month names with English equivalents."""
    for foreign, english in _MONTH_TRANSLATIONS.items():
        s = re.sub(foreign, english, s, flags=re.IGNORECASE)
    return s


def _normalise_date_str(raw: str) -> str:
    """Normalise i18n date strings to formats strptime understands."""
    # "16 de agosto de 2025 8:30:00" -> "August 16, 2025 8:30:00"
    m = re.match(r"(\d+)\s+de\s+(\w+)\s+de\s+(\d{4})\s+(\d+:\d+:\d+)", raw, re.IGNORECASE)
    if m:
        day, month, year, time = m.group(1), m.group(2), m.group(3), m.group(4)
        month_en = _MONTH_TRANSLATIONS.get(month.lower(), month)
        return f"{month_en} {day}, {year} {time}"
    # German: "4. August 2024 10:15:30"
    m = re.match(r"(\d+)\.\s+(\w+)\s+(\d{4})\s+(\d+:\d+:\d+)", raw, re.IGNORECASE)
    if m:
        day, month, year, time = m.group(1), m.group(2), m.group(3), m.group(4)
        month_en = _MONTH_TRANSLATIONS.get(month.lower(), month)
        return f"{month_en} {day}, {year} {time}"
    # French: "4 août 2024 10:15:30"
    m = re.match(r"(\d+)\s+(\w+)\s+(\d{4})\s+(\d+:\d+:\d+)", raw, re.IGNORECASE)
    if m:
        day, month, year, time = m.group(1), m.group(2), m.group(3), m.group(4)
        month_en = _MONTH_TRANSLATIONS.get(month.lower(), month)
        return f"{month_en} {day}, {year} {time}"
    return raw


def _parse_date(meta_line: str) -> datetime | None:
    for pattern in _DATE_PATTERNS:
        m = re.search(pattern, meta_line, re.IGNORECASE)
        if m:
            raw = m.group(1).strip()
            # Try as-is first (English)
            for fmt in _DATE_FORMATS:
                try:
                    return datetime.strptime(raw, fmt)
                except ValueError:
                    pass
            # Try with ordinal suffix removal
            cleaned = re.sub(r"(\d+)(st|nd|rd|th)", r"\1", raw)
            for fmt in _DATE_FORMATS:
                try:
                    return datetime.strptime(cleaned, fmt)
                except ValueError:
                    pass
            # Try normalising i18n date string
            normalised = _normalise_date_str(raw)
            for fmt in _DATE_FORMATS:
                try:
                    return datetime.strptime(normalised, fmt)
                except ValueError:
                    pass
            # Also try "%B %d, %Y %H:%M:%S" without AM/PM
            try:
                return datetime.strptime(normalised, "%B %d, %Y %H:%M:%S")
            except ValueError:
                pass
    return None


def _parse_location(meta_line: str) -> tuple[int | None, int | None]:
    # English: Location / Locations; Spanish: Ubicación; German: Position; French: Emplacement
    m = re.search(
        r"(?:Location[s]?|Ubicaci[oó]n|Position|Emplacement)\s+(\d+)(?:-(\d+))?",
        meta_line,
        re.IGNORECASE,
    )
    if m:
        start = int(m.group(1))
        end = int(m.group(2)) if m.group(2) else start
        return start, end
    return None, None


def _parse_kind(meta_line: str) -> str:
    for pattern, kind in _KIND_PATTERNS:
        if re.search(pattern, meta_line, re.IGNORECASE):
            return kind
    return "highlight"


def slugify(s: str) -> str:
    """Convert a string to a URL-safe slug."""
    s = unicodedata.normalize("NFKD", s)
    s = s.encode("ascii", "ignore").decode("ascii")
    s = re.sub(r"[^\w\s-]", "", s).strip().lower()
    return re.sub(r"[\s-]+", "-", s)


@dataclass
class Clipping:
    book_title: str
    authors: str
    kind: str  # 'highlight' | 'note' | 'bookmark'
    location_start: int | None
    added_at: datetime | None
    text: str

    def word_count(self) -> int:
        return len(self.text.split()) if self.text else 0


def parse_clippings(path: Path) -> list[Clipping]:
    """Parse a Kindle My Clippings.txt file and return de-duped Clipping list."""
    raw = path.read_bytes()
    # Strip UTF-8 BOM if present
    text = raw.decode("utf-8-sig")

    entries = text.split(_SEPARATOR)
    clippings: list[Clipping] = []
    # dedup key: (book_title_lower, location_start) -> index in clippings list
    seen: dict[tuple[str, int | None], int] = {}

    for entry in entries:
        lines = [l.rstrip() for l in entry.strip().splitlines()]
        if len(lines) < 2:
            continue

        title_line = lines[0].strip()
        if not title_line:
            continue

        # Parse "Title (Author)" or "Title - Author"
        author_match = re.match(r"^(.+?)\s*\(([^)]+)\)\s*$", title_line)
        if author_match:
            book_title = author_match.group(1).strip()
            authors = author_match.group(2).strip()
        else:
            dash_match = re.match(r"^(.+?)\s+-\s+(.+)$", title_line)
            if dash_match:
                book_title = dash_match.group(1).strip()
                authors = dash_match.group(2).strip()
            else:
                book_title = title_line
                authors = ""

        if len(lines) < 2:
            continue

        meta_line = lines[1]
        kind = _parse_kind(meta_line)
        location_start, _ = _parse_location(meta_line)
        added_at = _parse_date(meta_line)

        # Content is everything after the blank line following the meta line
        content_lines: list[str] = []
        found_blank = False
        for line in lines[2:]:
            if not found_blank and line == "":
                found_blank = True
                continue
            if found_blank:
                content_lines.append(line)

        clip_text = " ".join(content_lines).strip()

        # Skip entirely empty entries (bookmarks with no text are ok to keep)
        if kind == "highlight" and not clip_text:
            continue

        c = Clipping(
            book_title=book_title,
            authors=authors,
            kind=kind,
            location_start=location_start,
            added_at=added_at,
            text=clip_text,
        )

        # Dedup: same book + same location → keep longest text
        dedup_key = (book_title.lower(), location_start)
        if dedup_key in seen:
            existing_idx = seen[dedup_key]
            existing = clippings[existing_idx]
            if c.word_count() > existing.word_count():
                clippings[existing_idx] = c
        else:
            seen[dedup_key] = len(clippings)
            clippings.append(c)

    return clippings
