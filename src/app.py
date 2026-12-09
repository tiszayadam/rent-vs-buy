"""Streamlit UI: set parameters and plot wealth over the mortgage."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from analysis.tab import render_static_data_tab
from talk.tab import render_talk_tab
from indices.series import real_huf
from indices.tab import (
    current_equity_return_pct,
    current_expected_levels,
    current_nominal_paths,
    current_price_deflator,
    render_expected_indices_tab,
)
from model import WealthModel
from sensitivity import analyze
from parameters import (
    DEFAULT_AMORTIZATION_RATE,
    DEFAULT_LAWYER_ADMIN_RATE,
    DEFAULT_OCCUPANCY_RATE,
    DEFAULT_REPAIRS_RATE,
    MIN_DOWN_PAYMENT_RATE,
    MODE_HOUSE_VS_HOUSE,
    MODE_LET_VS_INVEST,
    MODE_RENT_VS_BUY,
    BuyingParameters,
    LettingParameters,
    RentingParameters,
    Scenario,
    TRANSFER_DUTY_RATE,
)


def format_grouped(value: float) -> str:
    negative = value < 0
    magnitude = abs(value)
    if abs(magnitude - round(magnitude)) < 1e-9:
        body = f"{int(round(magnitude)):,}".replace(",", " ")
    else:
        int_part, frac_part = f"{magnitude:.2f}".split(".")
        body = f"{int(int_part):,}".replace(",", " ") + "." + frac_part
    return f"-{body}" if negative else body


def wealth_ratio_pct(left: float, right: float) -> str:
    """Larger end wealth as a percent of the smaller (100% if equal)."""
    larger = max(left, right)
    smaller = min(left, right)
    if smaller <= 0:
        return "—"
    return f"{100.0 * larger / smaller:.1f} %"


def render_inception_discount(purchase_price: float, key: str | None = None) -> float:
    """Positive HUF = paid below market. Step is 1 million HUF."""
    min_discount = -purchase_price if purchase_price > 0 else 0.0
    discount = st.number_input(
        "Inception discount vs market (HUF)",
        min_value=float(min_discount),
        value=0.0,
        step=1_000_000.0,
        format="%.0f",
        key=key,
    )
    market = purchase_price + float(discount)
    st.caption(
        "Positive: you paid below market; house wealth at purchase includes that gap. "
        "Negative: a premium. Cash, duty, loan, and down payment still use the purchase price. "
        "The +/- buttons move by 1 000 000 HUF."
    )
    st.caption(f"Market value at purchase is {format_grouped(market)} HUF.")
    return float(discount)


RENT_VS_BUY_DESCRIPTION = """
This is a static, month-by-month comparison of two housing paths — **buying** and **renting** — from origination (month 0) through the last mortgage payment.

The two paths are assumed to face the same choice of housing spend at each stage. Whoever spends less invests the difference. Both investment accounts grow at the same annual return, compounded monthly.

**Horizon and timing**

- Horizon is the mortgage length in months.
- Month 0 is the upfront cash outlay only (no mortgage instalment and no rent yet).
- Months 1 through $N$ are the monthly cashflows. After $N$ payments the loan principal is zero.

**Buying cashflows**

- **Upfront:** down payment plus transfer duty (*vagyonszerzési illeték*) plus lawyer and admin costs. Transfer duty is a fixed 4% of purchase price. Lawyer and admin default to 1% of purchase price and are editable. Down payment must be at least 10% of purchase price.
- **Loan:** purchase price minus down payment.
- **Inception:** you may mark the house above or below the price paid (discount or premium, in HUF; +/- steps of 1 000 000). Cash outlay does not change. Month-0 wealth uses market value, so a 1 000 000 HUF discount raises buying wealth by 1 000 000 HUF at purchase.
- **Each month:** a constant instalment on a fully amortizing mortgage (equal monthly payments, fixed annual rate, monthly rate = annual rate / 12), **plus** repairs as a cash outflow equal to that month’s house value times the annual repairs rate / 12. The instalment covers principal and interest, not interest only.

House value at month $m$ follows the **nominal house index** $H$ from the Expected indices tab (linearly interpolated between yearly points), starting from inception market value (purchase price + discount). Amortization is an extra value haircut versus that index (default 0.25%/year). Repairs are cash that keeps the house on the index path (default 0.75%/year of current house value); they are not a second markdown.

$$
(\\text{purchase price} + \\text{inception discount}) \\times \\frac{H_m}{H_0} \\times (1 - \\text{amortization})^{m/12}.
$$

**Renting cashflows**

- **Upfront:** the rental deposit, held at face value (it does not earn the investment return).
- **Each month:** current monthly rent scaled by the **nominal rent index** $R$ (months 1–12 use year 0, then one step per year): $\\text{current rent} \\times R_y / R_0$ with $y = \\lfloor (m-1)/12 \\rfloor$.

**Leftover cash**

At every stage, outgoing cashflows are compared:

- if buying costs more, the renter invests the difference;
- if renting costs more, the buyer invests the difference.

Existing investment balances then grow one month at a time at

$$
(1 + r_y)^{1/12} - 1
$$

where $r_y$ is that year’s **nominal HUF equity return** from the Expected indices tab ($y = \\lfloor (m-1)/12 \\rfloor$; last value held if the horizon runs past the series). Then that month’s leftover (if any) is added.

**Wealth**

- **Buying:** investment account + house value − remaining mortgage principal.
- **Renting:** deposit + investment account.

The chart and end-of-horizon figures are in **real 2027 HUF** (nominal wealth divided by the cumulative inflation deflator from Expected indices). Cashflows and the mortgage instalment stay nominal.
"""

LET_VS_INVEST_DESCRIPTION = """
This is a static, month-by-month comparison of two *investment* paths — **buying a house and renting it out**, versus **keeping the money in an investment account**. You already have somewhere to live; this is not a decision about where to live.

The two paths face the same cash choice at each stage. Whoever has the smaller net outflow (or the larger net inflow) invests the difference. Both investment accounts grow at the same annual return, compounded monthly.

**Horizon and timing**

- Horizon is the mortgage length in months.
- Month 0 is the upfront cash outlay only (no mortgage instalment and no rent received yet).
- Months 1 through $N$ are the monthly cashflows. After $N$ payments the loan principal is zero.

**Buy-to-let cashflows**

- **Upfront:** down payment plus transfer duty (*vagyonszerzési illeték*) plus lawyer and admin costs. Transfer duty is a fixed 4% of purchase price. Lawyer and admin default to 1% of purchase price and are editable. Down payment must be at least 10% of purchase price.
- **Loan:** purchase price minus down payment.
- **Inception:** you may mark the house above or below the price paid (discount or premium, in HUF; +/- steps of 1 000 000). Cash outlay does not change. Month-0 wealth uses market value, so a 1 000 000 HUF discount raises buy-to-let wealth by 1 000 000 HUF at purchase.
- **Each month:** the constant fully amortizing mortgage instalment **plus** repairs (current house value × annual repairs rate / 12) *minus* rent received. Rent received starts at the initial monthly **net (after-tax)** rent, follows the **nominal rent index** $R$ (months 1–12 use year 0, then one step per year), and is then scaled by occupancy (default 95%) so vacancy and tenant turnover reduce income every month. Enter rent already net of income tax; the model does not deduct tax. If rent exceeds instalment plus repairs, that month is a net inflow.

House value at month $m$ follows the **nominal house index** $H$ from the Expected indices tab (linearly interpolated between yearly points), starting from inception market value (purchase price + discount). Amortization is an extra value haircut versus that index (default 0.25%/year). Repairs are cash (default 0.75%/year of current house value), not a second markdown.

$$
(\\text{purchase price} + \\text{inception discount}) \\times \\frac{H_m}{H_0} \\times (1 - \\text{amortization})^{m/12}.
$$

**Investment-account cashflows**

- **Every stage:** zero. There is no purchase, no mortgage, and no rent paid.

**Leftover cash**

At every stage, net cashflows are compared (outflow is positive):

- if buy-to-let has the larger net outflow, the investment account receives the difference;
- if buy-to-let has a smaller outflow or a net inflow, the landlord invests the difference.

Existing investment balances then grow one month at a time at

$$
(1 + r_y)^{1/12} - 1
$$

where $r_y$ is that year’s **nominal HUF equity return** from the Expected indices tab ($y = \\lfloor (m-1)/12 \\rfloor$; last value held if the horizon runs past the series). Then that month’s leftover (if any) is added.

**Wealth**

- **Buy-to-let:** investment account + house value − remaining mortgage principal.
- **Investment account:** investment account only.

The chart and end-of-horizon figures are in **real 2027 HUF** (nominal wealth divided by the cumulative inflation deflator from Expected indices). Cashflows and the mortgage instalment stay nominal.
"""


HOUSE_VS_HOUSE_DESCRIPTION = """
This is a static, month-by-month comparison of two *investment* houses — **house A** versus **house B**. You already have somewhere to live; both properties are bought and rented out.

The two paths face the same cash choice at each stage. Whoever has the smaller net outflow (or the larger net inflow) invests the difference. Both leftover investment accounts grow at the same annual return, compounded monthly.

**Horizon and timing**

- Horizon is the longer of the two mortgages, in months. After a loan is repaid, that house still receives rent and its value still follows the house index.
- Month 0 is the upfront cash outlay only (no mortgage instalment and no rent received yet).
- Months 1 through $N$ are the monthly cashflows.

**Each house’s cashflows**

- **Upfront:** down payment plus transfer duty (*vagyonszerzési illeték*) plus lawyer and admin costs. Transfer duty is a fixed 4% of that house’s purchase price. Lawyer and admin default to 1% of purchase price and are editable. Down payment must be at least 10% of purchase price.
- **Loan:** purchase price minus down payment.
- **Inception:** each house may be marked above or below the price paid. Cash outlay does not change. Month-0 wealth uses that house’s market value.
- **Each month (while the mortgage runs):** the constant fully amortizing instalment **plus** repairs (current house value × that house’s annual repairs rate / 12) *minus* rent received. Rent received starts at that house’s initial monthly **net (after-tax)** rent, follows the **nominal rent index** $R$, and is scaled by that house’s occupancy (default 95%). Enter rent already net of income tax; the model does not deduct tax. If rent exceeds instalment plus repairs, that month is a net inflow.
- **Each month (after that house’s mortgage ends):** repairs minus occupancy-scaled net rent received.

House value at month $m$ follows the shared **nominal house index** $H$ from the Expected indices tab, starting from that house’s inception market value. Amortization is an extra value haircut versus that index; repairs are cash, not a second markdown.

$$
(\\text{purchase price} + \\text{inception discount}) \\times \\frac{H_m}{H_0} \\times (1 - \\text{amortization})^{m/12}.
$$

Each house has its own purchase price, inception discount, mortgage, rent, occupancy, amortization rate, repairs rate, and lawyer/admin rate.

**Leftover cash**

At every stage, net cashflows are compared (outflow is positive):

- if house A has the larger net outflow, house B’s investment account receives the difference;
- if house B has the larger net outflow (or A has a net inflow relative to B), house A invests the difference.

Existing investment balances then grow one month at a time at

$$
(1 + r_y)^{1/12} - 1
$$

where $r_y$ is that year’s **nominal HUF equity return** from the Expected indices tab ($y = \\lfloor (m-1)/12 \\rfloor$; last value held if the horizon runs past the series). Then that month’s leftover (if any) is added.

**Wealth**

- **Each house:** that house’s investment account + house value − remaining mortgage principal.

The chart and end-of-horizon figures are in **real 2027 HUF** (nominal wealth divided by the cumulative inflation deflator from Expected indices). Cashflows and the mortgage instalment stay nominal.
"""


def render_investment_house_inputs(
    header: str,
    *,
    key_prefix: str,
    default_price: float,
    default_down: float,
    default_years: int,
    default_rate_pct: float,
    default_amort_pct: float,
    default_repairs_pct: float,
    default_lawyer_admin_pct: float,
    default_rent: float,
    default_occupancy_pct: float,
) -> tuple[float, float, float, int, float, float, float, float, float, float]:
    st.header(header)
    purchase_price = st.number_input(
        "Purchase price (HUF)",
        min_value=0.0,
        value=default_price,
        step=1_000_000.0,
        format="%.0f",
        key=f"{key_prefix}_purchase",
    )
    inception_discount = render_inception_discount(
        purchase_price, key=f"{key_prefix}_inception"
    )
    min_down = MIN_DOWN_PAYMENT_RATE * purchase_price
    down_payment = st.number_input(
        "Down payment (HUF)",
        min_value=float(min_down),
        max_value=float(purchase_price) if purchase_price > 0 else 0.0,
        value=max(default_down, min_down),
        step=1_000_000.0,
        format="%.0f",
        key=f"{key_prefix}_down",
    )
    st.caption(
        f"Minimum {MIN_DOWN_PAYMENT_RATE:.0%} of purchase price "
        f"({format_grouped(min_down)} HUF)."
    )
    mortgage_years = st.number_input(
        "Mortgage length (years)",
        min_value=1,
        value=default_years,
        step=1,
        key=f"{key_prefix}_years",
    )
    mortgage_rate_pct = st.number_input(
        "Fixed mortgage interest rate (% / year)",
        min_value=0.0,
        value=default_rate_pct,
        step=0.1,
        format="%.1f",
        key=f"{key_prefix}_mortgage_rate",
    )
    amort_pct = st.number_input(
        "Amortization (% of home value / year)",
        min_value=0.0,
        max_value=99.75,
        value=default_amort_pct,
        step=0.25,
        format="%.2f",
        key=f"{key_prefix}_amortization",
    )
    st.caption("Value haircut versus the house index (not a cash cost).")
    repairs_pct = st.number_input(
        "Repairs (% of home value / year)",
        min_value=0.0,
        value=default_repairs_pct,
        step=0.25,
        format="%.2f",
        key=f"{key_prefix}_repairs",
    )
    st.caption(
        f"Monthly repairs cash at the current purchase price is "
        f"{format_grouped((purchase_price + inception_discount) * repairs_pct / 100 / 12)} HUF "
        f"(scales with indexed market house value)."
    )
    lawyer_admin_pct = st.number_input(
        "Lawyer + admin (% of purchase price)",
        min_value=0.0,
        value=default_lawyer_admin_pct,
        step=0.1,
        format="%.1f",
        key=f"{key_prefix}_lawyer_admin",
    )
    st.caption(
        f"Lawyer and admin cost is {format_grouped(purchase_price * lawyer_admin_pct / 100)} HUF."
    )
    initial_rent = st.number_input(
        "Initial monthly net rent after tax (HUF)",
        min_value=0.0,
        value=default_rent,
        step=10_000.0,
        format="%.0f",
        key=f"{key_prefix}_rent",
    )
    occupancy_pct = st.number_input(
        "Occupancy (% of time rented)",
        min_value=0.0,
        max_value=100.0,
        value=default_occupancy_pct,
        step=0.1,
        format="%.1f",
        key=f"{key_prefix}_occupancy",
    )
    st.caption(
        "Enter rent net of income tax (for example Hungarian SZJA). "
        "The model does not deduct tax from this amount."
    )
    st.caption(
        f"Rent received after occupancy is "
        f"{format_grouped(initial_rent * occupancy_pct / 100)} HUF / month "
        f"at the initial net rent (vacancy and tenant turnover)."
    )
    st.caption(
        f"Transfer duty (vagyonszerzési illeték) is fixed at {TRANSFER_DUTY_RATE:.0%} of purchase price "
        f"({format_grouped(purchase_price * TRANSFER_DUTY_RATE)} HUF)."
    )
    st.caption("House value and net rent follow the nominal indices on the Expected indices tab.")
    return (
        purchase_price,
        inception_discount,
        down_payment,
        int(mortgage_years),
        mortgage_rate_pct,
        amort_pct,
        repairs_pct,
        lawyer_admin_pct,
        initial_rent,
        occupancy_pct,
    )


def render_wealth_tab() -> None:
    mode = st.radio(
        "Comparison",
        options=(MODE_RENT_VS_BUY, MODE_LET_VS_INVEST, MODE_HOUSE_VS_HOUSE),
        format_func=lambda m: {
            MODE_RENT_VS_BUY: "Rent vs buy",
            MODE_LET_VS_INVEST: "Buy-to-let vs invest",
            MODE_HOUSE_VS_HOUSE: "House A vs house B",
        }[m],
        horizontal=True,
    )

    if mode == MODE_LET_VS_INVEST:
        st.caption("Wealth from origination through the last mortgage payment — as an investment.")
        st.markdown(LET_VS_INVEST_DESCRIPTION)
    elif mode == MODE_HOUSE_VS_HOUSE:
        st.caption("Wealth from origination through the longer mortgage — two houses as investments.")
        st.markdown(HOUSE_VS_HOUSE_DESCRIPTION)
    else:
        st.caption("Wealth from origination through the last mortgage payment.")
        st.markdown(RENT_VS_BUY_DESCRIPTION)

    if mode == MODE_HOUSE_VS_HOUSE:
        col_a, col_b, inv_col = st.columns(3)
        with col_a:
            (
                purchase_a,
                inception_a,
                down_a,
                years_a,
                rate_a_pct,
                amort_a_pct,
                repairs_a_pct,
                lawyer_a_pct,
                rent_a,
                occupancy_a_pct,
            ) = render_investment_house_inputs(
                "House A",
                key_prefix="house_a",
                default_price=70_000_000.0,
                default_down=15_000_000.0,
                default_years=25,
                default_rate_pct=5.0,
                default_amort_pct=DEFAULT_AMORTIZATION_RATE * 100,
                default_repairs_pct=DEFAULT_REPAIRS_RATE * 100,
                default_lawyer_admin_pct=DEFAULT_LAWYER_ADMIN_RATE * 100,
                default_rent=250_000.0,
                default_occupancy_pct=DEFAULT_OCCUPANCY_RATE * 100,
            )
        with col_b:
            (
                purchase_b,
                inception_b,
                down_b,
                years_b,
                rate_b_pct,
                amort_b_pct,
                repairs_b_pct,
                lawyer_b_pct,
                rent_b,
                occupancy_b_pct,
            ) = render_investment_house_inputs(
                "House B",
                key_prefix="house_b",
                default_price=55_000_000.0,
                default_down=12_000_000.0,
                default_years=20,
                default_rate_pct=6.0,
                default_amort_pct=DEFAULT_AMORTIZATION_RATE * 100,
                default_repairs_pct=DEFAULT_REPAIRS_RATE * 100,
                default_lawyer_admin_pct=DEFAULT_LAWYER_ADMIN_RATE * 100,
                default_rent=220_000.0,
                default_occupancy_pct=DEFAULT_OCCUPANCY_RATE * 100,
            )
        with inv_col:
            st.header("Investment")
            st.caption(
                "Leftover cash follows the expected yearly nominal HUF equity return "
                "on the Expected indices tab. Shared leftover account for both houses."
            )
    else:
        buy_col, mid_col, inv_col = st.columns(3)
        with buy_col:
            st.header("Buying")
            purchase_price = st.number_input(
                "Purchase price (HUF)",
                min_value=0.0,
                value=70_000_000.0,
                step=1_000_000.0,
                format="%.0f",
            )
            inception_discount = render_inception_discount(
                purchase_price, key="buying_inception"
            )
            min_down = MIN_DOWN_PAYMENT_RATE * purchase_price
            down_payment = st.number_input(
                "Down payment (HUF)",
                min_value=float(min_down),
                max_value=float(purchase_price) if purchase_price > 0 else 0.0,
                value=max(15_000_000.0, min_down),
                step=1_000_000.0,
                format="%.0f",
            )
            st.caption(
                f"Minimum {MIN_DOWN_PAYMENT_RATE:.0%} of purchase price "
                f"({format_grouped(min_down)} HUF)."
            )
            mortgage_years = st.number_input("Mortgage length (years)", min_value=1, value=25, step=1)
            mortgage_rate_pct = st.number_input(
                "Fixed mortgage interest rate (% / year)",
                min_value=0.0,
                value=5.0,
                step=0.1,
                format="%.1f",
                key="buying_mortgage_rate",
            )
            amort_pct = st.number_input(
                "Amortization (% of home value / year)",
                min_value=0.0,
                max_value=99.75,
                value=DEFAULT_AMORTIZATION_RATE * 100,
                step=0.25,
                format="%.2f",
            )
            st.caption("Value haircut versus the house index (not a cash cost).")
            repairs_pct = st.number_input(
                "Repairs (% of home value / year)",
                min_value=0.0,
                value=DEFAULT_REPAIRS_RATE * 100,
                step=0.25,
                format="%.2f",
            )
            st.caption(
                f"Monthly repairs cash at the current purchase price is "
                f"{format_grouped((purchase_price + inception_discount) * repairs_pct / 100 / 12)} HUF "
                f"(scales with indexed market house value)."
            )
            lawyer_admin_pct = st.number_input(
                "Lawyer + admin (% of purchase price)",
                min_value=0.0,
                value=DEFAULT_LAWYER_ADMIN_RATE * 100,
                step=0.1,
                format="%.1f",
            )
            st.caption(
                f"Lawyer and admin cost is {format_grouped(purchase_price * lawyer_admin_pct / 100)} HUF."
            )
            st.caption(
                f"Transfer duty (vagyonszerzési illeték) is fixed at {TRANSFER_DUTY_RATE:.0%} of purchase price "
                f"({format_grouped(purchase_price * TRANSFER_DUTY_RATE)} HUF)."
            )
            st.caption("House value follows the nominal house index on the Expected indices tab.")

        with mid_col:
            if mode == MODE_LET_VS_INVEST:
                st.header("Letting")
                initial_rent = st.number_input(
                    "Initial monthly net rent after tax (HUF)",
                    min_value=0.0,
                    value=250_000.0,
                    step=10_000.0,
                    format="%.0f",
                )
                occupancy_pct = st.number_input(
                    "Occupancy (% of time rented)",
                    min_value=0.0,
                    max_value=100.0,
                    value=DEFAULT_OCCUPANCY_RATE * 100,
                    step=0.1,
                    format="%.1f",
                )
                st.caption(
                    "Enter rent net of income tax (for example Hungarian SZJA). "
                    "The model does not deduct tax from this amount."
                )
                st.caption(
                    f"Rent received after occupancy is "
                    f"{format_grouped(initial_rent * occupancy_pct / 100)} HUF / month "
                    f"at the initial net rent (vacancy and tenant turnover)."
                )
                st.caption("Net rent follows the nominal rent index on the Expected indices tab.")
            else:
                st.header("Renting")
                deposit = st.number_input(
                    "Deposit (HUF)",
                    min_value=0.0,
                    value=500_000.0,
                    step=10_000.0,
                    format="%.0f",
                )
                current_rent = st.number_input(
                    "Current monthly rent (HUF)",
                    min_value=0.0,
                    value=250_000.0,
                    step=10_000.0,
                    format="%.0f",
                )
                st.caption("Rent follows the nominal rent index on the Expected indices tab.")

        with inv_col:
            st.header("Investment")
            st.caption(
                "Leftover cash follows the expected yearly nominal HUF equity return "
                "on the Expected indices tab."
            )

    try:
        house_index, rent_index = current_nominal_paths()
        equity_return_pct = current_equity_return_pct()
        if mode == MODE_HOUSE_VS_HOUSE:
            scenario = Scenario(
                buying=BuyingParameters(
                    purchase_price=purchase_a,
                    down_payment=down_a,
                    mortgage_length_years=years_a,
                    mortgage_interest_rate=rate_a_pct / 100,
                    amortization_rate=amort_a_pct / 100,
                    repairs_rate=repairs_a_pct / 100,
                    lawyer_admin_rate=lawyer_a_pct / 100,
                    inception_discount=inception_a,
                ),
                investment_return_pct=equity_return_pct,
                nominal_house_index=house_index,
                nominal_rent_index=rent_index,
                letting=LettingParameters(
                    initial_rent=rent_a,
                    occupancy_rate=occupancy_a_pct / 100,
                ),
                buying_b=BuyingParameters(
                    purchase_price=purchase_b,
                    down_payment=down_b,
                    mortgage_length_years=years_b,
                    mortgage_interest_rate=rate_b_pct / 100,
                    amortization_rate=amort_b_pct / 100,
                    repairs_rate=repairs_b_pct / 100,
                    lawyer_admin_rate=lawyer_b_pct / 100,
                    inception_discount=inception_b,
                ),
                letting_b=LettingParameters(
                    initial_rent=rent_b,
                    occupancy_rate=occupancy_b_pct / 100,
                ),
            )
        else:
            buying = BuyingParameters(
                purchase_price=purchase_price,
                down_payment=down_payment,
                mortgage_length_years=int(mortgage_years),
                mortgage_interest_rate=mortgage_rate_pct / 100,
                amortization_rate=amort_pct / 100,
                repairs_rate=repairs_pct / 100,
                lawyer_admin_rate=lawyer_admin_pct / 100,
                inception_discount=inception_discount,
            )
            if mode == MODE_LET_VS_INVEST:
                scenario = Scenario(
                    buying=buying,
                    investment_return_pct=equity_return_pct,
                    nominal_house_index=house_index,
                    nominal_rent_index=rent_index,
                    letting=LettingParameters(
                        initial_rent=initial_rent,
                        occupancy_rate=occupancy_pct / 100,
                    ),
                )
            else:
                scenario = Scenario(
                    buying=buying,
                    investment_return_pct=equity_return_pct,
                    nominal_house_index=house_index,
                    nominal_rent_index=rent_index,
                    renting=RentingParameters(
                        deposit=deposit,
                        current_rent=current_rent,
                    ),
                )
        model = WealthModel(scenario)
    except ValueError as exc:
        st.error(str(exc))
        st.stop()

    points = model.timeline()
    deflator = current_price_deflator()
    real_buying = [real_huf(p.buying_wealth, deflator, p.month) for p in points]
    real_other = [real_huf(p.renting_wealth, deflator, p.month) for p in points]
    years = [p.month / 12 for p in points]

    if mode == MODE_HOUSE_VS_HOUSE:
        house_label = "House A"
        other_label = "House B"
    elif mode == MODE_LET_VS_INVEST:
        house_label = "Buy-to-let"
        other_label = "Investment account"
    else:
        house_label = "Buying"
        other_label = "Renting"

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=years,
            y=real_buying,
            name=house_label,
            mode="lines",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=years,
            y=real_other,
            name=other_label,
            mode="lines",
        )
    )
    fig.update_layout(
        xaxis_title="Years",
        yaxis_title="Real wealth (2027 HUF)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        margin=dict(t=40, b=40),
        hovermode="x unified",
        height=520,
        separators=". ",
        yaxis=dict(tickformat=",.0f"),
    )
    st.plotly_chart(fig, width="stretch")

    m1, m2, m3 = st.columns(3)
    m1.metric(
        f"{house_label} real wealth at end",
        f"{format_grouped(real_buying[-1])} HUF",
    )
    m2.metric(
        f"{other_label} real wealth at end",
        f"{format_grouped(real_other[-1])} HUF",
    )
    m3.metric(
        "Larger / smaller real wealth",
        wealth_ratio_pct(real_buying[-1], real_other[-1]),
    )
    if mode == MODE_HOUSE_VS_HOUSE:
        p1 = model.at(1)
        def _flow_word(cashflow: float) -> str:
            return "outflow" if cashflow >= 0 else "inflow"

        st.caption(
            f"Month-1 net cashflow (instalment + repairs − rent): "
            f"house A {format_grouped(p1.buying_cashflow)} HUF ({_flow_word(p1.buying_cashflow)}), "
            f"house B {format_grouped(p1.renting_cashflow)} HUF ({_flow_word(p1.renting_cashflow)})."
        )
    elif mode == MODE_LET_VS_INVEST:
        net_month_one = model.at(1).buying_cashflow
        st.caption(
            f"Month-1 net buy-to-let cashflow (instalment + repairs − rent): "
            f"{format_grouped(net_month_one)} HUF "
            f"({'outflow' if net_month_one >= 0 else 'inflow'})."
        )

    if mode in (MODE_RENT_VS_BUY, MODE_LET_VS_INVEST):
        render_sensitivity(scenario, deflator)


def _sensitivity_delta_text(value: float | None) -> str:
    if value is None:
        return "—"
    return f"{format_grouped(value)} HUF"


def render_sensitivity(scenario: Scenario, deflator: list[float]) -> None:
    st.subheader("Sensitivity")
    inflation_pct, real_house, real_rent = current_expected_levels()
    try:
        report = analyze(
            scenario, deflator, inflation_pct, real_house, real_rent
        )
    except ValueError as exc:
        st.info(str(exc))
        return

    occupancy_note = (
        " Occupancy is held at its current value when net (after-tax) rent is shocked."
        if scenario.mode == MODE_LET_VS_INVEST
        else ""
    )
    st.caption(
        f"How the real wealth gap ({report.house_label} minus {report.other_label}) "
        "at the original mortgage horizon moves when one input changes. "
        "Cash inputs keep Expected-indices paths fixed. Inflation and equity return "
        "move in parallel by ±0.1 pp; the house price index moves by ±1 index point. "
        "Real rent stays put, and a house-index shock holds the 2027 base so later years "
        "are 1 point higher or lower. "
        f"A positive bar means the shock helps {report.house_label} relative to "
        f"{report.other_label}. "
        "Mortgage length still reports the gap at the original date T, not at the new loan’s last payment. "
        "Flip is the value of that input that would make the gap zero, holding everything else."
        + occupancy_note
    )

    winner = report.house_label if report.baseline_gap > 0 else report.other_label
    if abs(report.baseline_gap) < 1.0:
        winner = "neither (gap is ~0)"
    st.caption(
        f"Baseline gap at {report.month_t / 12:.0f} years: "
        f"{format_grouped(report.baseline_gap)} HUF real 2027 "
        f"({winner} ahead)."
    )

    rows = list(report.rows)
    rows.sort(
        key=lambda row: max(abs(row.minus_delta or 0.0), abs(row.plus_delta or 0.0)),
        reverse=True,
    )
    labels = [row.label for row in rows]
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            y=labels,
            x=[row.minus_delta if row.minus_delta is not None else 0.0 for row in rows],
            name="− shock",
            orientation="h",
            marker_color="#9b5de5",
        )
    )
    fig.add_trace(
        go.Bar(
            y=labels,
            x=[row.plus_delta if row.plus_delta is not None else 0.0 for row in rows],
            name="+ shock",
            orientation="h",
            marker_color="#1c83e1",
        )
    )
    fig.update_layout(
        barmode="relative",
        xaxis_title="Change in real wealth gap (2027 HUF)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        margin=dict(t=40, b=40),
        height=420,
        separators=". ",
        xaxis=dict(tickformat=",.0f"),
        yaxis=dict(autorange="reversed"),
    )
    st.plotly_chart(fig, width="stretch")

    lines = [
        "| Parameter | Baseline | Shock | Δ gap − | Δ gap + | Elasticity | Flip at |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in report.rows:
        elasticity = "—" if row.elasticity is None else f"{row.elasticity:.2f}"
        lines.append(
            f"| {row.label} | {row.baseline_display} | {row.shock_label} | "
            f"{_sensitivity_delta_text(row.minus_delta)} | "
            f"{_sensitivity_delta_text(row.plus_delta)} | {elasticity} | "
            f"{row.breakeven_display} |"
        )
    st.markdown("\n".join(lines))
    st.caption(
        "Elasticity is (parameter / |gap|) × slope, so it is unit-free. "
        "Leftover can switch accounts, so the gap is not always smooth."
    )


st.set_page_config(page_title="Rent vs buy", layout="wide")
st.title("Rent vs buy")
wealth_tab, indices_tab, static_tab, talk_tab, github_tab = st.tabs(
    ["Wealth comparison", "Expected indices", "Static data", "Talk", "GitHub"]
)
# Index widgets first so a slider edit is visible to the wealth model on the same rerun.
with indices_tab:
    render_expected_indices_tab()
with static_tab:
    render_static_data_tab()
with wealth_tab:
    render_wealth_tab()
with talk_tab:
    render_talk_tab()
with github_tab:
    st.subheader("GitHub")
    st.markdown(
        "This repository is public. Feel free to fork it.\n\n"
        "[github.com/tiszayadam/rent-vs-buy]"
        "(https://github.com/tiszayadam/rent-vs-buy)"
    )
