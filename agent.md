# Agent context — rent vs buy

This file is for future coding agents. Follow the user's methodology; do not invent extra cashflows or economic effects.

## What this project is

A Streamlit tool in **HUF** with three modes: **buying vs renting** a home to live in, **buy-to-let vs a cash investment account**, and **house A vs house B** as two buy-to-let investments. Horizon is origination (month 0) through the last mortgage payment (the longer loan, in two-house mode). The model is static and month-by-month.

Do not change the wealth equations unless the user asks. Keep transfer duty and the 10% down-payment floor as fixed rules unless they change them.

## Layout

User-facing (keep at repo root):

- `README.md` — how to run
- `start.bat` — Windows launcher (creates `.venv` on first run, starts Streamlit; puts Git on PATH so the Deploy button can see GitHub)
- `start.sh` — same for Git Bash / Unix
- `streamlit_app.py` — root entrypoint for Streamlit Community Cloud / in-app Deploy (loads `src/app.py`)
- `requirements.txt`

Implementation (do not scatter new Python at the repo root except `streamlit_app.py`):

- `src/indices/` — expected inflation / real rent / real house index graphs (independent of the wealth model for now)
- `src/analysis/` — static historical charts (realized returns; does not feed the wealth model)
- `src/app.py` — Streamlit UI
- `src/parameters.py` — dataclasses and constants
- `src/mortgage.py` — fully amortizing fixed-rate mortgage
- `src/model.py` — `WealthModel` / `WealthPoint`
- `src/sensitivity.py` — rent-vs-buy real wealth-gap tornado (one-at-a-time)

Run with: `.venv\Scripts\python.exe -m streamlit run streamlit_app.py`

GitHub: `https://github.com/tiszayadam/rent-vs-buy` (public). Prefer branch `main` for Community Cloud. `cursor/static-wealth-model` was the original working branch.

## Parameters

Rates in code are **annual decimals** (`0.03` = 3%). The UI shows percents and divides by 100.

**Buying** (`BuyingParameters`): `purchase_price`, `down_payment`, `mortgage_length_years`, `mortgage_interest_rate`, `amortization_rate` (default 0.25%/year value haircut), `repairs_rate` (default 0.75%/year cash on current house value), `lawyer_admin_rate` (default 1% of purchase price, user-editable), `inception_discount` (HUF; positive = paid below market, default 0). UI is HUF with ±1 000 000 steps.

Derived: `loan_amount = purchase_price - down_payment`, `transfer_duty = purchase_price * TRANSFER_DUTY_RATE`, `lawyer_admin_cost = purchase_price * lawyer_admin_rate`, `inception_market_value = purchase_price + inception_discount`. Duty, lawyer, down-payment floor, and the loan use the price paid, not market value.

**Renting** (`RentingParameters`, rent-vs-buy only): `deposit`, `current_rent` (monthly HUF).

**Letting** (`LettingParameters`): `initial_rent` (monthly HUF if fully occupied) and `occupancy_rate` (default 95%, user-editable). No tenant deposit. Used in let-vs-invest (one house) and house-vs-house (both houses). Rent-vs-buy tenant rent is not scaled by occupancy.

**Two-house** (`buying` / `letting` = house A, `buying_b` / `letting_b` = house B). Shared leftover equity-return path and the same nominal house/rent indices.

**Shared:** `Scenario.investment_return_pct` — yearly nominal HUF equity returns (percent) for leftover cash on both paths, from the Expected indices tab (default 8%; 2026 YTD history is 12%). `nominal_house_index` and `nominal_rent_index` are yearly series (`nominal = real × inflation deflator / 100`). Exactly one comparison: renting, letting (vs cash), or two houses.

**Fixed constants** in `parameters.py`:

- `TRANSFER_DUTY_RATE = 0.04` (not user-editable). In the UI this is labelled as Hungarian *vagyonszerzési illeték*.
- `MIN_DOWN_PAYMENT_RATE = 0.10`
- `DEFAULT_LAWYER_ADMIN_RATE = 0.01` (UI default; the rate itself is editable)
- `DEFAULT_OCCUPANCY_RATE = 0.95` (UI default for letting; the rate itself is editable)
- `DEFAULT_AMORTIZATION_RATE = 0.0025` (UI default; editable in 0.25 pp steps)
- `DEFAULT_REPAIRS_RATE = 0.0075` (UI default; editable in 0.25 pp steps)

## Model rules (do not drift)

Positive cashflow = net outflow. Rent received on the let path reduces (or reverses) the landlord’s monthly outflow.

- Month 0: house path pays down payment + transfer duty + lawyer/admin cost. Rent-vs-buy: renter pays deposit. Let-vs-invest: the cash account pays nothing. House-vs-house: each house pays its own down payment + duty + lawyer/admin. No mortgage payment and no rent yet. Lawyer/admin does not change the loan amount.
- Months 1…N: house path pays the constant fully amortizing instalment (principal + interest, monthly rate = annual / 12) while the loan is outstanding, else 0, **plus** repairs `house_value * repairs_rate / 12` (current marked house value; month 0 has no repairs). Rent-vs-buy: renter pays `current_rent * R_y / R_0` with `y = (month - 1) // 12` and does not pay repairs. Let-vs-invest: landlord *receives* `initial_rent * R_y / R_0 * occupancy_rate` (a constant occupancy haircut, not random vacant months); net house-path cashflow is instalment plus repairs minus that rent; cash account cashflow is 0. House-vs-house: each house’s net cashflow is instalment plus its own repairs minus its own occupancy-scaled indexed rent. `R` is the yearly nominal rent index (last value held if the horizon runs past the series).
- Leftover: compare net outflows each stage; the cheaper path (smaller outflow / larger inflow) invests the difference. Grow existing investment balances first at that year’s equity return (`(1 + r_y)**(1/12) - 1` with `y = (month - 1) // 12`, last `r` held past the series), then add that month's leftover.
- House value: `inception_market_value * (H_m / H_0) * (1 - amortization_rate) ** (month / 12)`. `H_m` is the nominal house index linearly interpolated between yearly points. A positive inception discount raises marked house value (and wealth) from month 0 by that amount; it is not extra leftover cash. Amortization is a value haircut versus the index, not cash. Repairs are cash, not a second markdown. Two-house mode uses each house’s own purchase price, inception discount, amort rate, and repairs rate on the shared index.
- Remaining principal after `month` payments; ~0 after that house’s last payment.
- House-path wealth = investment + house − remaining principal.
- Rent-vs-buy other wealth = deposit (face value, not invested) + investment.
- Let-vs-invest other wealth = investment only.
- House-vs-house other wealth = house B investment + house B value − house B remaining principal. Default horizon is `max` of the two mortgage lengths. `WealthModel(scenario, horizon_months=T)` may stop earlier or continue after the last payment (instalment 0; rent-vs-buy renter still pays indexed rent).
- The leftover engine stays nominal. The wealth chart and end metrics divide that stock by the Expected-indices CPI deflator (100 in 2027, linear between yearly points) so they are real 2027 HUF. Instalments and month-1 cashflow captions stay nominal.

API: `WealthModel(scenario).at(month)` or `.timeline()`. Optional `horizon_months` for evaluation past or before the last payment.

Sensitivity (`src/sensitivity.py`): rent vs buy and buy-to-let vs invest. One-at-a-time shocks to down payment, mortgage rate, mortgage length, rent (tenant `current_rent`, or landlord `initial_rent` with occupancy held fixed), plus parallel ±0.1 pp of expected inflation, ±1 point on the real house index after the 2027 base, and ±0.1 pp of equity return. Real rent is held when inflation or house is shocked; inflation rebuilds nominal house, nominal rent, and the real-wealth deflator. Outcome is real 2027 HUF \(\Delta W_T = W_{\text{house path}}-W_{\text{other path}}\) at the *baseline* mortgage horizon. Tornado uses ±1 000 000 HUF down payment (price fixed, 10% floor), ±0.1 pp rate, ±1 year, ±10 000 HUF rent, ±0.1 pp inflation, ±1 house-index point, ±0.1 pp equity. Flip is a 1-D root of that gap. Not used in house-vs-house mode.

## UI conventions

- Mode radio at the top of **Wealth comparison**: Rent vs buy / Buy-to-let vs invest / House A vs house B.
- Tabs: Wealth comparison | Expected indices | Static data. Index graphs live in `src/indices/`. Static data lives in `src/analysis/` (realized KSH/VWCE history only). Realized KSH history through 2026 (rebased so 2026 = 100) is shown locked. VWCE HUF calendar-year returns are locked through 2026 (CSV 2015–2025 plus 12% YTD for 2026). Expected knots are the next five years then every five years (2027–2031, 2036, …, 2056); click a knot and use the vertical slider or its +/− buttons (from each series’ default, successive +/− steps are 1, 1, 1, 2, 2, 3, 3, 3, 4, 5, 5, then 10). Other expected years are linear interpolations of those knots. Rent and house index edits are level shifts: later years move by the same amount. Inflation and equity returns edit that year only. Rent and house plots show real and nominal. Historical inflation is implied from KSH rent real vs nominal. Leftover cash uses the expected equity-return path. The wealth model uses only the expected (post-2026) series.
- Parameters live on the **main page** (three columns: Buying, Renting or Letting, Investment), not a sidebar.
- HUF **inputs** use Streamlit `st.number_input` so +/- sit inside the field (native spinbuttons). Native HTML number fields cannot show `70 000 000` grouping; captions, metrics, and the chart axis use space-separated thousands via `format_grouped`.
- Default steps: purchase/down/inception ±1 000 000; deposit/rent ±10 000; percents ±0.1 except amortization and repairs ±0.25; years ±1.
- Defaults: purchase 70 000 000, down 15 000 000, mortgage 25 years at 5% (house B 6%), amortization 0.25%/year, repairs 0.75%/year, lawyer+admin 1% of purchase price, occupancy 95% (letting only), deposit 500 000, rent 250 000, equity return 8%/year (2026 YTD history 12%), inflation 3%/year, real rent/house indices 100.
- Chart: real wealth vs years (2027 HUF); Plotly `separators=". "` and grouped HUF ticks. Series names follow the mode (Buying/Renting, Buy-to-let/Investment account, or House A/House B). End metrics: the two real wealths and larger/smaller as a percent. Static-data Pearson correlation is shown in percent.
- Rent vs buy and buy-to-let vs invest: a **Sensitivity** tornado and table under the wealth chart (real gap at original T; cash shocks freeze Expected indices; inflation / equity ±0.1 pp parallel, house index ±1 pt).

## What not to do

- Do not add interest-only mortgages, extra cash outflows (tax, insurance as cash), FX, or different investment returns per path unless the user specifies them. Nominal inflation and real rent/house paths are user-editable on Expected indices; do not invent other price processes.
- Do not put implementation Python back in the repo root.
- Do not treat `model_description.md` as current — that file was merged into `README.md` and removed.
