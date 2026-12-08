"""One-at-a-time sensitivity of the real wealth gap.

Used for rent vs buy and buy-to-let vs invest. Evaluation month T is the
baseline mortgage length, even when mortgage length is the parameter being
moved. Cash parameters are shocked with Expected-indices paths held fixed.
Inflation and equity returns get a ±0.1 pp parallel shift; the real house
index gets ±1 point after the 2027 base so H_m/H_0 moves.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

from indices.series import inflation_deflator, nominal_index, real_huf
from model import WealthModel
from parameters import (
    MIN_DOWN_PAYMENT_RATE,
    MODE_LET_VS_INVEST,
    MODE_RENT_VS_BUY,
    Scenario,
)

DOWN_SHOCK = 1_000_000.0
RATE_SHOCK = 0.001
YEARS_SHOCK = 1
RENT_SHOCK = 10_000.0
RATE_PATH_SHOCK = 0.1
HOUSE_PATH_SHOCK = 1.0

DOWN_H = 100_000.0
RATE_H = 0.0005
RENT_H = 1_000.0
RATE_PATH_H = 0.05
HOUSE_PATH_H = 0.5

RATE_MAX = 0.25
YEARS_MIN = 1
YEARS_MAX = 50
RENT_MAX_MULT = 20.0
INF_FLIP_LO = -15.0
INF_FLIP_HI = 20.0
HOUSE_FLIP_LO = -80.0
HOUSE_FLIP_HI = 80.0
EQUITY_FLIP_LO = -30.0
EQUITY_FLIP_HI = 40.0


@dataclass(frozen=True)
class SensitivityRow:
    key: str
    label: str
    shock_label: str
    baseline_display: str
    minus_delta: float | None
    plus_delta: float | None
    elasticity: float | None
    breakeven_display: str


@dataclass(frozen=True)
class SensitivityReport:
    month_t: int
    baseline_gap: float
    house_label: str
    other_label: str
    rows: list[SensitivityRow]


def real_wealth_gap(scenario: Scenario, deflator: list[float], month: int) -> float:
    model = WealthModel(scenario, horizon_months=month)
    point = model.at(month)
    buying = real_huf(point.buying_wealth, deflator, month)
    renting = real_huf(point.renting_wealth, deflator, month)
    return buying - renting


def _clamp_down(price: float, down: float) -> float:
    lo = MIN_DOWN_PAYMENT_RATE * price
    hi = price
    return min(hi, max(lo, down))


def _with_down(scenario: Scenario, down: float) -> Scenario:
    buying = scenario.buying
    return replace(
        scenario,
        buying=replace(buying, down_payment=_clamp_down(buying.purchase_price, down)),
    )


def _with_rate(scenario: Scenario, rate: float) -> Scenario:
    return replace(
        scenario,
        buying=replace(scenario.buying, mortgage_interest_rate=max(0.0, rate)),
    )


def _with_years(scenario: Scenario, years: int) -> Scenario:
    return replace(
        scenario,
        buying=replace(scenario.buying, mortgage_length_years=max(1, int(years))),
    )


def _with_tenant_rent(scenario: Scenario, rent: float) -> Scenario:
    renting = scenario.renting
    assert renting is not None
    return replace(scenario, renting=replace(renting, current_rent=max(0.0, rent)))


def _add_parallel(values: list[float], delta: float, *, from_idx: int = 0) -> list[float]:
    out = [float(v) for v in values]
    start = max(0, from_idx)
    for i in range(start, len(out)):
        out[i] += float(delta)
    return out


def _path_label(values: list[float], suffix: str) -> str:
    if not values:
        return "—"
    if max(values) - min(values) < 1e-6:
        return f"{values[0]:.1f}{suffix}"
    mean = sum(values) / len(values)
    return f"path (mean {mean:.1f}{suffix})"


def _parallel_flip_text(values: list[float], delta: float | None, suffix: str) -> str:
    if delta is None:
        return "no flip in range"
    if values and max(values) - min(values) < 1e-6:
        return f"{values[0] + delta:.1f}{suffix} (parallel)"
    return f"{delta:+.1f}{suffix} parallel"


def _mean(values: list[float]) -> float:
    if not values:
        return 0.0
    return sum(values) / len(values)


def _with_let_rent(scenario: Scenario, rent: float) -> Scenario:
    letting = scenario.letting
    assert letting is not None
    return replace(scenario, letting=replace(letting, initial_rent=max(0.0, rent)))


def _elasticity(theta: float, gap: float, slope: float | None) -> float | None:
    if slope is None or abs(gap) < 1.0 or theta == 0:
        return None
    return theta / abs(gap) * slope


def _central_slope(lo: float | None, hi: float | None, h: float) -> float | None:
    if lo is None or hi is None or h == 0:
        return None
    return (hi - lo) / (2.0 * h)


def _bisect_root(
    fn,
    lo: float,
    hi: float,
    *,
    steps: int = 40,
) -> float | None:
    lo_v = fn(lo)
    hi_v = fn(hi)
    if abs(lo_v) < 1.0:
        return lo
    if abs(hi_v) < 1.0:
        return hi
    if lo_v * hi_v > 0:
        return None
    for _ in range(steps):
        mid = (lo + hi) / 2.0
        mid_v = fn(mid)
        if abs(mid_v) < 1.0:
            return mid
        if lo_v * mid_v <= 0:
            hi, hi_v = mid, mid_v
        else:
            lo, lo_v = mid, mid_v
    return (lo + hi) / 2.0


def _years_root(fn, baseline_years: int) -> int | None:
    best: tuple[float, int] | None = None
    prev_y = YEARS_MIN
    prev_v = fn(prev_y)
    if abs(prev_v) < 1.0:
        return prev_y
    for years in range(YEARS_MIN + 1, YEARS_MAX + 1):
        value = fn(years)
        if abs(value) < 1.0:
            return years
        if best is None or abs(value) < best[0]:
            best = (abs(value), years)
        if prev_v * value < 0:
            return years if abs(value) < abs(prev_v) else prev_y
        prev_y, prev_v = years, value
    if baseline_years == 0:
        return None
    return None


def analyze(
    scenario: Scenario,
    deflator: list[float],
    inflation_pct: list[float],
    real_house_index: list[float],
    real_rent_index: list[float],
) -> SensitivityReport:
    if scenario.mode == MODE_RENT_VS_BUY:
        renting = scenario.renting
        assert renting is not None
        rent = renting.current_rent
        set_rent = _with_tenant_rent
        rent_label = "Current monthly rent"
        house_label = "buying"
        other_label = "renting"
    elif scenario.mode == MODE_LET_VS_INVEST:
        letting = scenario.letting
        assert letting is not None
        rent = letting.initial_rent
        set_rent = _with_let_rent
        rent_label = "Initial monthly net rent (after tax)"
        house_label = "buy-to-let"
        other_label = "the investment account"
    else:
        raise ValueError("sensitivity is defined for rent vs buy and buy-to-let vs invest")

    month_t = scenario.buying.mortgage_length_years * 12
    if month_t <= 0:
        raise ValueError("mortgage length must be at least one year for sensitivity")

    def gap_of(s: Scenario, prices: list[float] | None = None) -> float:
        return real_wealth_gap(s, deflator if prices is None else prices, month_t)

    def with_inflation(delta: float) -> tuple[Scenario, list[float]]:
        shocked = _add_parallel(inflation_pct, delta)
        return (
            replace(
                scenario,
                nominal_house_index=nominal_index(real_house_index, shocked),
                nominal_rent_index=nominal_index(real_rent_index, shocked),
            ),
            inflation_deflator(shocked),
        )

    def gap_inflation(delta: float) -> float:
        shocked, prices = with_inflation(delta)
        return gap_of(shocked, prices)

    def with_house(delta: float) -> Scenario:
        shocked_real = _add_parallel(real_house_index, delta, from_idx=1)
        return replace(
            scenario,
            nominal_house_index=nominal_index(shocked_real, inflation_pct),
        )

    def with_equity(delta: float) -> Scenario:
        return replace(
            scenario,
            investment_return_pct=_add_parallel(scenario.investment_return_pct, delta),
        )

    baseline_gap = gap_of(scenario)
    buying = scenario.buying
    price = buying.purchase_price
    down = buying.down_payment
    down_min = MIN_DOWN_PAYMENT_RATE * price
    rate = buying.mortgage_interest_rate
    years = buying.mortgage_length_years

    down_minus_v = _clamp_down(price, down - DOWN_SHOCK)
    down_plus_v = _clamp_down(price, down + DOWN_SHOCK)
    down_minus = (
        gap_of(_with_down(scenario, down_minus_v)) - baseline_gap
        if down_minus_v < down - 1e-6
        else None
    )
    down_plus = (
        gap_of(_with_down(scenario, down_plus_v)) - baseline_gap
        if down_plus_v > down + 1e-6
        else None
    )
    down_lo = gap_of(_with_down(scenario, _clamp_down(price, down - DOWN_H)))
    down_hi = gap_of(_with_down(scenario, _clamp_down(price, down + DOWN_H)))
    down_slope = _central_slope(down_lo, down_hi, DOWN_H)
    down_flip = _bisect_root(
        lambda value: gap_of(_with_down(scenario, value)),
        down_min,
        price,
    )

    rate_minus_v = max(0.0, rate - RATE_SHOCK)
    rate_plus_v = min(RATE_MAX, rate + RATE_SHOCK)
    rate_minus = (
        gap_of(_with_rate(scenario, rate_minus_v)) - baseline_gap
        if rate_minus_v < rate - 1e-18
        else None
    )
    rate_plus = (
        gap_of(_with_rate(scenario, rate_plus_v)) - baseline_gap
        if rate_plus_v > rate + 1e-18
        else None
    )
    rate_lo = gap_of(_with_rate(scenario, max(0.0, rate - RATE_H)))
    rate_hi = gap_of(_with_rate(scenario, min(RATE_MAX, rate + RATE_H)))
    rate_slope = _central_slope(rate_lo, rate_hi, RATE_H)
    rate_flip = _bisect_root(
        lambda value: gap_of(_with_rate(scenario, value)),
        0.0,
        RATE_MAX,
    )

    years_minus_v = max(YEARS_MIN, years - YEARS_SHOCK)
    years_plus_v = min(YEARS_MAX, years + YEARS_SHOCK)
    years_minus = (
        gap_of(_with_years(scenario, years_minus_v)) - baseline_gap
        if years_minus_v != years
        else None
    )
    years_plus = (
        gap_of(_with_years(scenario, years_plus_v)) - baseline_gap
        if years_plus_v != years
        else None
    )
    years_slope = None
    if years > YEARS_MIN and years < YEARS_MAX:
        years_slope = (
            gap_of(_with_years(scenario, years + 1))
            - gap_of(_with_years(scenario, years - 1))
        ) / 2.0
    years_flip = _years_root(lambda value: gap_of(_with_years(scenario, value)), years)

    rent_minus_v = max(0.0, rent - RENT_SHOCK)
    rent_plus_v = rent + RENT_SHOCK
    rent_minus = (
        gap_of(set_rent(scenario, rent_minus_v)) - baseline_gap
        if rent_minus_v < rent
        else None
    )
    rent_plus = gap_of(set_rent(scenario, rent_plus_v)) - baseline_gap
    rent_lo = gap_of(set_rent(scenario, max(0.0, rent - RENT_H)))
    rent_hi = gap_of(set_rent(scenario, rent + RENT_H))
    rent_slope = _central_slope(rent_lo, rent_hi, RENT_H)
    rent_hi_search = max(rent * RENT_MAX_MULT, rent + RENT_SHOCK, 1.0)
    rent_flip = _bisect_root(
        lambda value: gap_of(set_rent(scenario, value)),
        0.0,
        rent_hi_search,
    )

    def pct_flip(value: float | None) -> str:
        if value is None:
            return "no flip in range"
        return f"{value * 100:.1f}%"

    def huf_text(value: float) -> str:
        return f"{value:,.0f}".replace(",", " ")

    def rent_flip_text(value: float | None) -> str:
        if value is None:
            return "no flip in range"
        return huf_text(value) + " HUF / month"

    def down_flip_text(value: float | None) -> str:
        if value is None:
            return "no flip in range"
        share = value / price * 100 if price else 0.0
        return f"{huf_text(value)} HUF ({share:.1f}%)"

    rows = [
        SensitivityRow(
            key="down",
            label="Down payment",
            shock_label="±1 000 000 HUF",
            baseline_display=(
                f"{huf_text(down)} HUF"
                + (f" ({down / price * 100:.1f}%)" if price else "")
            ),
            minus_delta=down_minus,
            plus_delta=down_plus,
            elasticity=_elasticity(down, baseline_gap, down_slope),
            breakeven_display=down_flip_text(down_flip),
        ),
        SensitivityRow(
            key="rate",
            label="Mortgage rate",
            shock_label="±0.1 pp",
            baseline_display=f"{rate * 100:.1f}% / year",
            minus_delta=rate_minus,
            plus_delta=rate_plus,
            elasticity=_elasticity(rate, baseline_gap, rate_slope),
            breakeven_display=pct_flip(rate_flip),
        ),
        SensitivityRow(
            key="years",
            label="Mortgage length",
            shock_label="±1 year (gap still at original T)",
            baseline_display=f"{years} years",
            minus_delta=years_minus,
            plus_delta=years_plus,
            elasticity=_elasticity(float(years), baseline_gap, years_slope),
            breakeven_display=(
                "no flip in 1–50 years" if years_flip is None else f"{years_flip} years"
            ),
        ),
        SensitivityRow(
            key="rent",
            label=rent_label,
            shock_label="±10 000 HUF",
            baseline_display=f"{rent:,.0f}".replace(",", " ") + " HUF",
            minus_delta=rent_minus,
            plus_delta=rent_plus,
            elasticity=_elasticity(rent, baseline_gap, rent_slope),
            breakeven_display=rent_flip_text(rent_flip),
        ),
        SensitivityRow(
            key="inflation",
            label="Inflation",
            shock_label="±0.1 pp parallel",
            baseline_display=_path_label(inflation_pct, "% / year"),
            minus_delta=gap_inflation(-RATE_PATH_SHOCK) - baseline_gap,
            plus_delta=gap_inflation(RATE_PATH_SHOCK) - baseline_gap,
            elasticity=_elasticity(
                _mean(inflation_pct),
                baseline_gap,
                _central_slope(
                    gap_inflation(-RATE_PATH_H),
                    gap_inflation(RATE_PATH_H),
                    RATE_PATH_H,
                ),
            ),
            breakeven_display=_parallel_flip_text(
                inflation_pct,
                _bisect_root(gap_inflation, INF_FLIP_LO, INF_FLIP_HI),
                "%",
            ),
        ),
        SensitivityRow(
            key="house",
            label="House price index",
            shock_label="±1 pt parallel (2027 base held)",
            baseline_display=_path_label(real_house_index, ""),
            minus_delta=gap_of(with_house(-HOUSE_PATH_SHOCK)) - baseline_gap,
            plus_delta=gap_of(with_house(HOUSE_PATH_SHOCK)) - baseline_gap,
            elasticity=_elasticity(
                _mean(real_house_index),
                baseline_gap,
                _central_slope(
                    gap_of(with_house(-HOUSE_PATH_H)),
                    gap_of(with_house(HOUSE_PATH_H)),
                    HOUSE_PATH_H,
                ),
            ),
            breakeven_display=_parallel_flip_text(
                real_house_index[1:] or real_house_index,
                _bisect_root(
                    lambda delta: gap_of(with_house(delta)),
                    HOUSE_FLIP_LO,
                    HOUSE_FLIP_HI,
                ),
                " pts",
            ),
        ),
        SensitivityRow(
            key="equity",
            label="Equity return",
            shock_label="±0.1 pp parallel",
            baseline_display=_path_label(scenario.investment_return_pct, "% / year"),
            minus_delta=gap_of(with_equity(-RATE_PATH_SHOCK)) - baseline_gap,
            plus_delta=gap_of(with_equity(RATE_PATH_SHOCK)) - baseline_gap,
            elasticity=_elasticity(
                _mean(scenario.investment_return_pct),
                baseline_gap,
                _central_slope(
                    gap_of(with_equity(-RATE_PATH_H)),
                    gap_of(with_equity(RATE_PATH_H)),
                    RATE_PATH_H,
                ),
            ),
            breakeven_display=_parallel_flip_text(
                scenario.investment_return_pct,
                _bisect_root(
                    lambda delta: gap_of(with_equity(delta)),
                    EQUITY_FLIP_LO,
                    EQUITY_FLIP_HI,
                ),
                "%",
            ),
        ),
    ]
    return SensitivityReport(
        month_t=month_t,
        baseline_gap=baseline_gap,
        house_label=house_label,
        other_label=other_label,
        rows=rows,
    )


def analyze_rent_vs_buy(
    scenario: Scenario,
    deflator: list[float],
    inflation_pct: list[float],
    real_house_index: list[float],
    real_rent_index: list[float],
) -> SensitivityReport:
    return analyze(
        scenario,
        deflator,
        inflation_pct,
        real_house_index,
        real_rent_index,
    )
