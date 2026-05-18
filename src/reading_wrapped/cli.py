from __future__ import annotations

import glob
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from . import __version__
from .parser import parse_clippings
from .render import render_html
from .stats import compute_stats

app = typer.Typer(
    name="reading-wrapped",
    help="Spotify Wrapped for your Kindle. Reads My Clippings.txt, generates a beautiful HTML report.",
    add_completion=False,
)
console = Console()


def _auto_detect_clippings() -> Path | None:
    """Try to find My Clippings.txt on a mounted Kindle or in Kindle app containers."""
    patterns = [
        # Mounted Kindle device (macOS)
        "/Volumes/*/documents/My Clippings.txt",
        "/Volumes/*/Documents/My Clippings.txt",
        # Kindle app on macOS
        str(
            Path.home()
            / "Library/Containers/com.amazon.Kindle/Data/Library/Application Support"
            / "Kindle/My Clippings.txt"
        ),
        # Kindle app alternate location
        str(Path.home() / "Library/Application Support/Kindle/My Clippings.txt"),
        # Linux Kindle mount
        "/media/*/documents/My Clippings.txt",
    ]
    for pattern in patterns:
        matches = glob.glob(pattern)
        if matches:
            return Path(matches[0])
    return None


def _most_recent_year(clippings_path: Path) -> int:
    """Parse just enough to find the most recent year with data."""
    from .parser import parse_clippings as _parse

    clips = _parse(clippings_path)
    years = {c.added_at.year for c in clips if c.added_at and c.kind == "highlight"}
    if not years:
        raise typer.BadParameter("No highlights with valid dates found in the file.")
    return max(years)


@app.command()
def generate(
    path: Optional[Path] = typer.Argument(
        None,
        help="Path to My Clippings.txt. Auto-detected if omitted.",
        exists=False,
    ),
    year: Optional[int] = typer.Option(
        None, "--year", "-y", help="Filter to a specific year (default: most recent year with data)."
    ),
    out: Optional[Path] = typer.Option(
        None, "--out", "-o", help="Output HTML file (default: reading-wrapped-YYYY.html in cwd)."
    ),
    open_browser: bool = typer.Option(
        False, "--open", help="Open the report in your browser after generating."
    ),
    version: bool = typer.Option(
        False, "--version", "-V", help="Show version and exit.", is_eager=True
    ),
) -> None:
    """Generate a Wrapped-style HTML report from your Kindle highlights."""
    if version:
        console.print(f"reading-wrapped {__version__}")
        raise typer.Exit()

    # --- Resolve clippings path ---
    if path is None:
        console.print("[dim]Auto-detecting Kindle...[/dim]")
        path = _auto_detect_clippings()
        if path is None:
            console.print(
                "[red]Could not auto-detect My Clippings.txt.[/red]\n"
                "Pass the path explicitly: [bold]reading-wrapped generate /path/to/My\\ Clippings.txt[/bold]"
            )
            raise typer.Exit(code=1)
        console.print(f"[dim]Found:[/dim] {path}")
    else:
        if not path.exists():
            console.print(f"[red]File not found:[/red] {path}")
            raise typer.Exit(code=1)

    # --- Parse ---
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
        transient=True,
    ) as progress:
        progress.add_task("Parsing clippings...", total=None)
        clippings = parse_clippings(path)

    console.print(f"  Parsed [bold]{len(clippings)}[/bold] clippings")

    # --- Determine year ---
    if year is None:
        highlights_years = {
            c.added_at.year for c in clippings if c.added_at and c.kind == "highlight"
        }
        if not highlights_years:
            console.print("[red]No highlights with valid dates found.[/red]")
            raise typer.Exit(code=1)
        year = max(highlights_years)
        console.print(f"  Using year [bold]{year}[/bold] (most recent with data)")

    # --- Compute stats ---
    try:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
            transient=True,
        ) as progress:
            progress.add_task("Computing stats...", total=None)
            stats = compute_stats(clippings, year)
    except ValueError as exc:
        console.print(f"[red]{exc}[/red]")
        raise typer.Exit(code=1)

    console.print(
        f"  [bold]{stats.total_books}[/bold] books · "
        f"[bold]{stats.total_highlights}[/bold] highlights · "
        f"[bold]{stats.reading_days}[/bold] reading days"
    )

    # --- Render ---
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
        transient=True,
    ) as progress:
        progress.add_task("Rendering HTML...", total=None)
        html = render_html(stats)

    # --- Write output ---
    if out is None:
        out = Path.cwd() / f"reading-wrapped-{year}.html"

    out.write_text(html, encoding="utf-8")
    console.print(f"\n[bold green]✓[/bold green] Written to [bold]{out}[/bold]")

    if open_browser:
        _open_in_browser(out)
        console.print(f"[bold green]✓[/bold green] Opened [bold]{out.name}[/bold] in browser")


def _open_in_browser(path: Path) -> None:
    if sys.platform == "darwin":
        subprocess.run(["open", str(path)], check=False)
    else:
        subprocess.run(["xdg-open", str(path)], check=False)


def main() -> None:
    app()


if __name__ == "__main__":
    main()
