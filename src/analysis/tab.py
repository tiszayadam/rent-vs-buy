"""Static historical analysis: realized returns, not the wealth model."""

from __future__ import annotations

import statistics
from datetime import datetime

import plotly.graph_objects as go
import streamlit as st

from analysis.europe_prices import RealChart, europe_real_charts
from indices.historical import house_history, implied_inflation_pct, vwce_return_history
from talk.prices import budapest_vs_euro_area_real, load_price_deck, quarter_label


def _yoy_pct(years: list[int], values: list[float]) -> tuple[list[int], list[float]]:
    """Return earned during year t, from the t to t+1 index levels."""
    out_years: list[int] = []
    out_vals: list[float] = []
    for i in range(len(years) - 1):
        if years[i + 1] != years[i] + 1 or values[i] == 0:
            continue
        out_years.append(years[i])
        out_vals.append(100.0 * (values[i + 1] / values[i] - 1.0))
    return out_years, out_vals


def paired_real_house_and_equity_returns() -> tuple[list[int], list[float], list[float]]:
    """Overlapping calendar years of real Budapest house yoy and real VWCE HUF returns.

    House real return in year t is the KSH real index from t to t+1 (January
    Budapest). Equity is that year's nominal VWCE HUF total return deflated with
    inflation implied from the same house nom/real step, so both series share
    one deflator and the same t → t+1 window. 2026 YTD equity is unused because
    there is no 2027 house index.
    """
    house_years, house_nom, house_real = house_history()
    equity_years, equity_nom = vwce_return_history()
    inf_years, inf_pct = implied_inflation_pct(house_years, house_nom, house_real)
    house_ret_years, house_ret = _yoy_pct(house_years, house_real)
    equity_map = dict(zip(equity_years, equity_nom))
    inf_map = dict(zip(inf_years, inf_pct))

    years: list[int] = []
    house: list[float] = []
    equity: list[float] = []
    for year, house_pct in zip(house_ret_years, house_ret):
        if year not in equity_map or year not in inf_map:
            continue
        inf = inf_map[year]
        if inf <= -100.0:
            continue
        nom = equity_map[year]
        real_equity = 100.0 * ((1.0 + nom / 100.0) / (1.0 + inf / 100.0) - 1.0)
        years.append(year)
        house.append(house_pct)
        equity.append(real_equity)
    return years, house, equity


def _render_budapest_vs_euro_area() -> None:
    st.markdown("**Real house prices** (Budapest vs euro area)")
    try:
        deck = load_price_deck()
        dates, budapest, euro_area = budapest_vs_euro_area_real(deck)
    except (FileNotFoundError, ValueError) as exc:
        st.warning(f"House-price comparison not available: {exc}")
        return
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=dates,
            y=budapest,
            name="Budapest",
            mode="lines",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=dates,
            y=euro_area,
            name="Euro area",
            mode="lines",
        )
    )
    fig.add_hline(y=100, line_width=1, line_color="rgba(128,128,128,0.5)")
    fig.update_layout(
        xaxis_title="Quarter",
        yaxis_title="Real index, 100 at first shared quarter",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        margin=dict(t=40, b=40),
        hovermode="x unified",
        height=480,
        separators=". ",
    )
    st.plotly_chart(fig, width="stretch")
    st.caption(
        "Budapest: KSH real home-price index. "
        "Euro area: OECD real house-price index (private-consumption deflator). "
        f"Both rebased to 100 in {quarter_label(dates[0])}, "
        f"through {quarter_label(dates[-1])}: "
        f"Budapest {budapest[-1]:.0f}, euro area {euro_area[-1]:.0f}. "
        "This compares paths, not euros per square metre. "
        "It does not feed the wealth model."
    )


def _with_gaps(dates: tuple[str, ...], values: tuple[float, ...], max_gap_days: int) -> tuple[list[str | None], list[float | None]]:
    """Break the line where the source skipped a period, so Plotly does not connect across it."""
    xs: list[str | None] = []
    ys: list[float | None] = []
    previous: datetime | None = None
    for date, value in zip(dates, values):
        current = datetime.strptime(date, "%Y-%m-%d")
        if previous is not None and (current - previous).days > max_gap_days:
            xs.append(None)
            ys.append(None)
        xs.append(date)
        ys.append(value)
        previous = current
    return xs, ys


def _render_real_chart(chart: RealChart) -> None:
    annual = "1990" in chart.y_title
    max_gap_days = 500 if annual else 120
    fig = go.Figure()
    last_date = "1960-01-01"
    for series in chart.series:
        xs, ys = _with_gaps(series.dates, series.values, max_gap_days)
        fig.add_trace(go.Scatter(x=xs, y=ys, name=series.name, mode="lines"))
        if series.dates[-1] > last_date:
            last_date = series.dates[-1]
    end_year = int(last_date[:4]) + 1
    fig.add_hline(y=100, line_width=1, line_color="rgba(128,128,128,0.5)")
    fig.update_layout(
        xaxis_title="Year",
        yaxis_title=chart.y_title,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        margin=dict(t=80, b=40),
        hovermode="x unified",
        height=520,
        separators=". ",
        xaxis=dict(range=["1960-01-01", f"{end_year}-01-01"]),
    )
    st.plotly_chart(fig, width="stretch")


def _render_europe_real_prices() -> None:
    st.markdown("**Real house prices, Europe**")
    st.caption(
        "Each line is one real residential price index. The axis starts in 1960; "
        "a line starts in the first period that series is published. "
        "These charts do not feed the wealth model."
    )
    try:
        charts = europe_real_charts()
    except (FileNotFoundError, ValueError) as exc:
        st.warning(f"European house prices not available: {exc}")
        return
    shown_caption: str | None = None
    for chart in charts:
        if chart.caption != shown_caption:
            st.caption(chart.caption)
            shown_caption = chart.caption
        st.markdown(f"**{chart.title}**")
        _render_real_chart(chart)


def render_static_data_tab() -> None:
    st.subheader("Static data")
    st.caption(
        "Realized history only. These charts do not use Expected-indices paths "
        "and do not feed the wealth model."
    )
    try:
        years, house_real, equity_real = paired_real_house_and_equity_returns()
    except FileNotFoundError as exc:
        st.warning(f"Historical files not found: {exc}")
        _render_budapest_vs_euro_area()
        _render_europe_real_prices()
        return

    st.markdown("**Real annual returns** (Budapest house vs VWCE in HUF)")
    st.caption(
        "House: year-to-year change in the KSH real Budapest house-price index "
        "(January). Equity: calendar-year VWCE total return in HUF, deflated with "
        "inflation implied from that same house nom/real step. Correlation uses "
        "overlapping full years only."
    )

    if len(years) < 2:
        st.info("Need at least two overlapping years to plot returns and correlation.")
        _render_budapest_vs_euro_area()
        _render_europe_real_prices()
        return

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=years,
            y=house_real,
            name="Real house return",
            mode="lines+markers",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=years,
            y=equity_real,
            name="Real equity return",
            mode="lines+markers",
        )
    )
    fig.add_hline(y=0, line_width=1, line_color="rgba(128,128,128,0.5)")
    fig.update_layout(
        xaxis_title="Year",
        yaxis_title="Real return (% / year)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        margin=dict(t=40, b=40),
        hovermode="x unified",
        height=480,
        separators=". ",
        yaxis=dict(tickformat="+.1f"),
        xaxis=dict(dtick=1),
    )
    st.plotly_chart(fig, width="stretch")

    corr = statistics.correlation(house_real, equity_real)
    house_mean = statistics.mean(house_real)
    equity_mean = statistics.mean(equity_real)
    m1, m2, m3 = st.columns(3)
    m1.metric("Pearson correlation", f"{corr * 100:+.0f} %")
    m2.metric("Mean real house return", f"{house_mean:+.1f} %")
    m3.metric("Mean real equity return", f"{equity_mean:+.1f} %")
    st.caption(
        f"n = {len(years)} years ({years[0]}–{years[-1]}). "
        "A correlation near 0 or negative means the two real return series "
        "moved independently or opposite, so they diversified each other in "
        "this sample. A correlation near +100% means they moved together. "
        "This is a short Hungarian sample (Budapest houses, VWCE in HUF); "
        "it is not a forecast."
    )
    _render_budapest_vs_euro_area()
    _render_europe_real_prices()
