"""Real European house-price series for the static-data tab.

One published real series per country. Nothing is spliced across sources.
The plot window starts in 1960; earlier observations are dropped.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
EUROPE_DIR = REPO_ROOT / "european_home_prices_all"
PLOT_START = "1960-01-01"

# BIS selected real index is quarterly and already 2010=100 in every country.
# Jordà–Schularick–Taylor real index is annual and already 1990=100.
_BIS_GROUPS: tuple[tuple[str, tuple[str, ...]], ...] = (
    (
        "Western Europe and the euro area",
        ("DE", "FR", "IT", "ES", "GB", "NL", "EA"),
    ),
    (
        "Nordics and Switzerland",
        ("SE", "NO", "DK", "FI", "IS", "CH"),
    ),
    (
        "Austria, Belgium, Ireland and southern Europe",
        ("AT", "BE", "IE", "PT", "GR", "LU", "CY", "MT"),
    ),
    (
        "Central and eastern Europe",
        ("HU", "PL", "CZ", "SK", "SI", "HR", "RO", "BG"),
    ),
    (
        "Baltics, Balkans, Russia and Türkiye",
        ("EE", "LV", "LT", "RS", "MK", "RU", "TR"),
    ),
)

_JST_GROUPS: tuple[tuple[str, tuple[str, ...]], ...] = (
    (
        "Western Europe, since 1960",
        ("DE", "FR", "GB", "IT", "ES", "NL", "BE", "IE"),
    ),
    (
        "Nordics, Switzerland and Portugal, since 1960",
        ("SE", "NO", "DK", "FI", "CH", "PT"),
    ),
)


@dataclass(frozen=True)
class RealSeries:
    code: str
    name: str
    dates: tuple[str, ...]
    values: tuple[float, ...]


@dataclass(frozen=True)
class RealChart:
    title: str
    y_title: str
    caption: str
    series: tuple[RealSeries, ...]


def _rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def _series_from_rows(rows: list[dict[str, str]]) -> RealSeries | None:
    kept = [row for row in rows if row.get("date", "") >= PLOT_START and row.get("value")]
    if len(kept) < 2:
        return None
    kept.sort(key=lambda row: row["date"])
    return RealSeries(
        code=kept[0]["country_code"],
        name=kept[0]["country"],
        dates=tuple(row["date"] for row in kept),
        values=tuple(float(row["value"]) for row in kept),
    )


def _is_bis_real(row: dict[str, str]) -> bool:
    source = row.get("source") or ""
    series_id = row.get("source_series_id") or ""
    return (
        row.get("series_type") == "real_index_official"
        and row.get("frequency") == "Q"
        and (source == "BIS" or source.startswith("BIS "))
        and "R.628" in series_id
    )


def _is_jst_real(row: dict[str, str]) -> bool:
    return (
        row.get("geography") == "national"
        and row.get("series_type") == "real_index_derived"
        and row.get("source_series_id") == "hpnom/cpi"
        and row.get("frequency") == "annual"
        and "Jorda-Schularick-Taylor" in (row.get("source") or "")
    )


@lru_cache(maxsize=1)
def _bis_by_code() -> dict[str, RealSeries]:
    if not EUROPE_DIR.is_dir():
        raise FileNotFoundError(f"missing {EUROPE_DIR}")
    found: dict[str, RealSeries] = {}
    for folder in ("eurozone", "non_eurozone"):
        for path in sorted((EUROPE_DIR / folder).glob("*.csv")):
            rows = [row for row in _rows(path) if _is_bis_real(row)]
            series = _series_from_rows(rows)
            if series is not None:
                found[series.code] = series
    return found


@lru_cache(maxsize=1)
def _jst_by_code() -> dict[str, RealSeries]:
    if not EUROPE_DIR.is_dir():
        raise FileNotFoundError(f"missing {EUROPE_DIR}")
    found: dict[str, RealSeries] = {}
    folder = EUROPE_DIR / "historical"
    for path in sorted(folder.glob("*.csv")):
        if path.name == "coverage_summary.csv":
            continue
        rows = [row for row in _rows(path) if _is_jst_real(row)]
        series = _series_from_rows(rows)
        if series is not None:
            found[series.code] = series
    return found


def _charts(
    groups: tuple[tuple[str, tuple[str, ...]], ...],
    by_code: dict[str, RealSeries],
    y_title: str,
    caption: str,
) -> tuple[RealChart, ...]:
    charts: list[RealChart] = []
    for title, codes in groups:
        missing = [code for code in codes if code not in by_code]
        if missing:
            raise ValueError(f"{title}: missing real series for {', '.join(missing)}")
        series = tuple(by_code[code] for code in codes)
        charts.append(RealChart(title=title, y_title=y_title, caption=caption, series=series))
    return tuple(charts)


def europe_real_charts() -> tuple[RealChart, ...]:
    """Long-run JST charts first, then BIS charts that cover every country."""
    jst_caption = (
        "Jordà–Schularick–Taylor real index (nominal house prices / CPI), annual, "
        "1990 = 100. Shown from 1960 through 2020. Germany resumes in 1962 after a "
        "wartime gap. Italy starts in 1970, Spain in 1971, Portugal in 1988. "
        "Not spliced onto later official indices."
    )
    bis_caption = (
        "BIS selected real residential property prices, quarterly, deflated by "
        "national CPI, 2010 = 100. The same base in every country. Italy is shown "
        "from 1960 (published from 1947); the UK from 1968; most of western Europe "
        "from 1970. Czechia starts in 2008, Romania in 2009, Poland and Türkiye in "
        "2010. Runs through 2026 where published."
    )
    return _charts(_JST_GROUPS, _jst_by_code(), "Real index, 1990 = 100", jst_caption) + _charts(
        _BIS_GROUPS, _bis_by_code(), "Real index, 2010 = 100", bis_caption
    )
