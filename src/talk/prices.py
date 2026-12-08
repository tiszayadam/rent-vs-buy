"""House-price series for the talk tab.

OECD real and Eurostat nominal indices come from ``european_home_prices_all/``.
Budapest versus Hungary comes from the KSH monthly file already in the repo.
These series are display-only. They do not enter the wealth model.
"""

from __future__ import annotations

import csv
import io
import zipfile
from dataclasses import dataclass
from datetime import datetime
from functools import lru_cache
from pathlib import Path

from indices.ksh_yearly import HISTORICAL_DIR

REPO_ROOT = Path(__file__).resolve().parents[2]
EUROPE_DIR = REPO_ROOT / "european_home_prices_all"
EUROPE_ZIP = REPO_ROOT / "european_home_prices_all.zip"


@dataclass(frozen=True)
class Series:
    dates: tuple[str, ...]
    values: tuple[float, ...]

    def at(self, date: str) -> float | None:
        for d, v in zip(self.dates, self.values):
            if d == date:
                return v
        return None


@dataclass(frozen=True)
class PriceDeck:
    real_hungary: Series
    real_euro_area: Series
    nominal_hungary: Series
    nominal_euro_area: Series
    ksh_dates: tuple[str, ...]
    ksh_hungary_real: tuple[float, ...]
    ksh_budapest_real: tuple[float, ...]


def _read_table(name: str) -> list[dict[str, str]]:
    """``name`` is a path inside the Europe folder, e.g. ``non_eurozone/HU_Hungary.csv``."""
    path = EUROPE_DIR / name
    if path.exists():
        with path.open(newline="", encoding="utf-8-sig") as handle:
            return list(csv.DictReader(handle))
    if EUROPE_ZIP.exists():
        with zipfile.ZipFile(EUROPE_ZIP) as archive:
            text = archive.read(name).decode("utf-8-sig")
            return list(csv.DictReader(io.StringIO(text)))
    raise FileNotFoundError(
        f"missing {path} (and {EUROPE_ZIP.name} is not in the repo root)"
    )


def _series(rows: list[dict[str, str]]) -> Series:
    rows = sorted(rows, key=lambda row: row["date"])
    return Series(
        dates=tuple(row["date"] for row in rows),
        values=tuple(float(row["value"]) for row in rows),
    )


def _ksh_dates(labels: list[str]) -> tuple[str, ...]:
    out: list[str] = []
    for label in labels:
        year_s, month_s = label.strip().strip(".").split(".")[:2]
        out.append(f"{int(year_s):04d}-{int(month_s):02d}-01")
    return tuple(out)


@lru_cache(maxsize=1)
def load_price_deck() -> PriceDeck:
    hungary = _read_table("non_eurozone/HU_Hungary.csv")
    euro_area = _read_table("eurozone/EA_Euro_area.csv")

    real_hungary = _series(
        [
            row
            for row in hungary
            if row["series_type"] == "real_index_official"
            and row["frequency"] == "Q"
            and "RHP.IX" in row["source_series_id"]
        ]
    )
    real_euro = _series(
        [
            row
            for row in euro_area
            if row["series_type"] == "real_index_official"
            and row["frequency"] == "Q"
            and row["source"] == "OECD"
            and "Real house price" in row.get("series_description", "")
        ]
    )
    nominal_hungary = _series(
        [
            row
            for row in hungary
            if row["series_type"] == "nominal_index"
            and "prc_hpi_q: Q.TOTAL.I15_Q.HU" in row["source_series_id"]
        ]
    )
    nominal_euro = _series(
        [
            row
            for row in euro_area
            if row["series_type"] == "nominal_index"
            and row["source"] == "Eurostat"
            and row["base_period"] == "2015=100"
            and row.get("series_description")
            == "House price index, total (new + existing dwellings)"
        ]
    )
    if not real_hungary.dates or not real_euro.dates:
        raise ValueError("OECD real house-price series missing from the Europe zip")
    if not nominal_hungary.dates or not nominal_euro.dates:
        raise ValueError("Eurostat nominal house-price series missing from the Europe zip")

    ksh_path = HISTORICAL_DIR / "KSH_home_price_index.csv"
    labels: list[str] = []
    ksh_hu: list[float] = []
    ksh_bp: list[float] = []
    with ksh_path.open(newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            labels.append(row["Month"])
            ksh_hu.append(float(row["Hungary real home price index"]))
            ksh_bp.append(float(row["Budapest real home price index"]))
    if not labels:
        raise ValueError(f"{ksh_path} has no rows")

    return PriceDeck(
        real_hungary=real_hungary,
        real_euro_area=real_euro,
        nominal_hungary=nominal_hungary,
        nominal_euro_area=nominal_euro,
        ksh_dates=_ksh_dates(labels),
        ksh_hungary_real=tuple(ksh_hu),
        ksh_budapest_real=tuple(ksh_bp),
    )


def quarter_label(iso_date: str) -> str:
    parsed = datetime.strptime(iso_date, "%Y-%m-%d")
    return f"{parsed.year} Q{(parsed.month - 1) // 3 + 1}"


def month_label(iso_date: str) -> str:
    parsed = datetime.strptime(iso_date, "%Y-%m-%d")
    return f"{parsed.strftime('%b')} {parsed.year}"


def budapest_vs_euro_area_real(
    deck: PriceDeck,
) -> tuple[list[str], list[float], list[float]]:
    """KSH Budapest real and OECD euro-area real, both 100 at the first shared quarter.

    The two indices do not share a base or a geography. Rebasing at the overlap
    makes the paths comparable. It is not a euro-per-square-metre price level.
    """
    budapest = dict(zip(deck.ksh_dates, deck.ksh_budapest_real))
    shared = [date for date in deck.real_euro_area.dates if date in budapest]
    if len(shared) < 2:
        raise ValueError("no overlap between Budapest and euro-area real house prices")
    base = shared[0]
    budapest_base = budapest[base]
    euro_base = deck.real_euro_area.at(base)
    if not budapest_base or not euro_base:
        raise ValueError("zero house-price index at the rebase date")
    budapest_path = [100.0 * budapest[date] / budapest_base for date in shared]
    euro_path = [100.0 * (deck.real_euro_area.at(date) or 0.0) / euro_base for date in shared]
    return shared, budapest_path, euro_path


def common_from(left: Series, right: Series, start: str) -> tuple[str, str, float, float, float, float]:
    """First and last shared dates on or after ``start``, with both levels."""
    shared = sorted(set(left.dates) & set(right.dates))
    window = [date for date in shared if date >= start]
    if len(window) < 2:
        raise ValueError(f"no overlapping dates on or after {start}")
    first, last = window[0], window[-1]
    return (
        first,
        last,
        left.at(first) or 0.0,
        left.at(last) or 0.0,
        right.at(first) or 0.0,
        right.at(last) or 0.0,
    )
