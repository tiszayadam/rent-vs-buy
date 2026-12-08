# Real and nominal residential house price indices — European countries outside the eurozone

Collected 7 Dec 2026 (Europe/Budapest). Scope: EU non-euro members CZ, DK, HU, PL, RO, SE, plus GB, CH, NO, IS, TR, RS, MK, RU.
Eurozone countries and long-run historical compilations (Jordà–Schularick–Taylor etc.) are handled by other agents in `../eurozone/` and `../historical/`.
Bulgaria (euro from 2026) is handled by the eurozone agent.

## Files

- One CSV per country in this folder: `<ISO2>_<Country>.csv` (Türkiye is written as `TR_Turkiye.csv`).
- `raw/` — raw downloads from Eurostat, OECD, BIS and IMF. `raw/national/` — raw downloads from national sources.
- `scripts/` — build scripts. Run `build_house_prices.py`, then `deflators.py`, then `derived.py`, then `assemble.py`.

## Columns

| column | meaning |
|---|---|
| country_code, country | ISO2 code and English country name |
| period | `2005Q1` (quarter), `2005` (year), `2005M01` (month) |
| date | first day of the period, YYYY-MM-DD |
| frequency | Q / A / M |
| source | publishing source. Derived rows start with `DERIVED:` followed by the source of the nominal index |
| series_type | `nominal_index`, `real_index_official` (real index as published by OECD, BIS, MNB or Nationwide), `real_index_derived` (computed here), `deflator` (consumer price index used for deflating) |
| value | index value as published, or as computed for derived rows |
| base_period | base of the published index. All derived real indices and deflators are 2015=100 |
| unit | description of the unit |
| deflator | for derived rows: which deflator was used, with its key in brackets |
| source_series_id | series key at the source (plus a description). For derived rows: `<nominal series id>  \|\| deflator: <key>` |
| source_url | download or landing URL |

## Method for derived real indices

`real_derived(t) = [nominal(t) / mean(nominal in 2015)] / [deflator(t) / mean(deflator in 2015)] × 100`

- The nominal index and the deflator are each rebased so that their 2015 average equals 100. Quarterly and monthly series use the average of their 2015 sub-periods. Annual series use the 2015 annual value.
- Frequencies are matched. A quarterly nominal index is divided by the quarterly average of the monthly deflator, and only quarters where all 3 months are available are used. An annual nominal index is divided by the annual deflator, or by the average of 12 monthly values. A monthly nominal index is divided by the monthly deflator.
- Nothing is interpolated or extrapolated. A derived value exists only where both the nominal value and the deflator value exist.
- **Primary deflator: HICP.** This is the Eurostat HICP (the new `prc_hicp_minr` dataset, ECOICOP ver.2, back-extended with the old `prc_hicp_midx` where needed). For GB, Eurostat's HICP stops in 2020-11, so the OECD HICP is used instead; it equals the ONS CPI (D7BT) and runs to 2026-10. For RU, no HICP exists, so the IMF CPI is used.
- **Long-run national CPI deflators.** Where a nominal house-price series starts before the primary deflator, extra derived rows are added for the earlier periods only. These use a longer national CPI, so each derived series uses one deflator concept throughout:
  - OECD national CPI: DK, SE, CH, IS, HU
  - IMF CPI: MK
  - GB: OECD national CPI (equals ONS CPIH), and separately the ONS long-run RPI (CDKO)
  - NO: Statistics Norway CPI monthly (table 14710), Statistics Norway CPI historical annual (table 14711), and Norges Bank HMFS CPI annual
- If a nominal series has no observations in 2015, no derived real index is produced. This affects the Swiss FSO indices from 2017 (SNB TP3 and BIS DPP CH) and Iceland's Eurostat existing-dwellings index from 2016.
- **Official real series differ in their deflator.** OECD RHP uses the private consumption deflator. BIS SPP real uses CPI. The MNB real index uses CPI. Nationwide's real index uses the RPI. Because of this, official and derived real indices differ slightly even when rebased to the same year.

## Coverage summary

| Country | File | Sources (house prices) | Earliest HP period | Latest HP period | Official real series | Derived real (deflators) | Rows |
|---|---|---|---|---|---|---|---|
| CZ Czechia | CZ_Czechia.csv | BIS selected RPP, OECD RHPI, Eurostat HPI, OECD analytical HP, CZSO CEN0401 | 2008Q1 | 2026Q2 | y: BIS selected RPP, OECD analytical HP | Eurostat HICP | 2192 |
| DK Denmark | DK_Denmark.csv | OECD analytical HP, BIS selected RPP, BIS detailed RPP, DST EJ56, OECD RHPI, Eurostat HPI | 1970Q1 | 2026Q2 | y: BIS selected RPP, OECD analytical HP | Eurostat HICP, OECD national CPI | 5890 |
| HU Hungary | HU_Hungary.csv | BIS detailed RPP, OECD RHPI long-run OHPI, MNB HPI, BIS selected RPP, OECD analytical HP, OECD RHPI, Eurostat HPI | 1990Q1 | 2026Q3 | y: BIS selected RPP, MNB HPI, OECD analytical HP | Eurostat HICP, OECD national CPI | 3904 |
| PL Poland | PL_Poland.csv | OECD analytical HP, OECD RHPI, NBP BaRN, BIS selected RPP, Eurostat HPI | 2005Q1 | 2026Q3 | y: BIS selected RPP, OECD analytical HP | Eurostat HICP | 2083 |
| RO Romania | RO_Romania.csv | BIS selected RPP, Eurostat HPI, OECD RHPI, OECD analytical HP | 2009Q1 | 2026Q2 | y: BIS selected RPP, OECD analytical HP | Eurostat HICP | 1885 |
| SE Sweden | SE_Sweden.csv | BIS selected RPP, OECD analytical HP, SCB FastpiPSRegKv, OECD RHPI long-run OHPI, BIS detailed RPP, OECD RHPI, Eurostat HPI | 1970Q1 | 2026Q3 | y: BIS selected RPP, OECD analytical HP | Eurostat HICP, OECD national CPI | 5088 |
| GB United Kingdom | GB_United_Kingdom.csv | Nationwide HPI, UK HPI (HM Land Registry/ONS), OECD analytical HP, BIS selected RPP, OECD RHPI, Eurostat HPI | 1952Q4 | 2026M11 | y: BIS selected RPP, Nationwide HPI, OECD analytical HP | OECD HICP (=ONS CPI), OECD national CPI (=ONS CPIH), ONS long-run RPI (CDKO) | 13431 |
| CH Switzerland | CH_Switzerland.csv | BIS selected RPP, SNB plimoinchq, OECD analytical HP, OECD RHPI, BIS detailed RPP, Eurostat HPI | 1970Q1 | 2026Q3 | y: BIS selected RPP, OECD analytical HP | Eurostat HICP, OECD national CPI | 5575 |
| NO Norway | NO_Norway.csv | BIS detailed RPP, OECD analytical HP, BIS selected RPP, OECD RHPI, SSB 07221, Eurostat HPI | 1819 | 2026Q3 | y: BIS selected RPP, OECD analytical HP | Eurostat HICP, Norges Bank HMFS CPI (annual), Statistics Norway CPI (monthly, table 14710), Statistics Norway CPI historical (annual, table 14711) | 8144 |
| IS Iceland | IS_Iceland.csv | BIS selected RPP, OECD RHPI, Statistics Iceland VIS01106, BIS detailed RPP, OECD analytical HP, Eurostat HPI | 1981Q1 | 2026M11 | y: BIS selected RPP, OECD analytical HP | Eurostat HICP, OECD national CPI | 6001 |
| TR Türkiye | TR_Turkiye.csv | BIS detailed RPP, OECD RHPI, Eurostat HPI, OECD analytical HP, BIS selected RPP | 2010M01 | 2026M10 | y: BIS selected RPP, OECD analytical HP | Eurostat HICP | 3348 |
| RS Serbia | RS_Serbia.csv | BIS selected RPP | 2000Q1 | 2026Q2 | y: BIS selected RPP | Eurostat HICP | 545 |
| MK North Macedonia | MK_North_Macedonia.csv | BIS selected RPP | 2000Q1 | 2026Q2 | y: BIS selected RPP | Eurostat HICP, IMF CPI | 869 |
| RU Russia | RU_Russia.csv | BIS selected RPP, OECD analytical HP, OECD RHPI | 2001Q1 | 2026Q2 | y: BIS selected RPP, OECD analytical HP | IMF CPI | 1778 |

Notes on the table: "earliest" and "latest" cover all house-price rows (nominal, official real and derived). Latest periods dated 2026Q3 or 2026M10/M11 are the most recent published data at download time.

## General caveats

- **Bases differ between sources.** Nominal indices keep their published base (see `base_period`). To compare levels across sources, rebase them. Derived real indices are all 2015=100.
- **Duplicate series.** Several sources republish the same national index. For example, OECD RHPI GB monthly is the UK HPI rescaled, BIS DPP HU is the MNB index, and BIS DPP IS is Statistics Iceland VIS01106. All copies are kept and labelled with their source.
- **Breakdowns.** Eurostat HPI and OECD RHPI include breakdowns by new/existing dwellings and by flats/houses, as well as the total. All are kept.
- **OECD analytical house prices ratios.** The raw file `raw/oecd_house_prices_all.csv` also contains price-to-income (HPI_YDH) and price-to-rent (HPI_RPI) ratios. These are not included in the country CSVs, because they are not price indices and do not fit the required `series_type` values.
- **Price levels in currency** (e.g. price per m² in RS, RU, PL) are not included. Only indices are included.
- **Deflator rows** are the consumer price indices used, rebased to 2015=100. They are included so the derived real series can be reproduced.

## Per-country detail

### CZ — Czechia (`CZ_Czechia.csv`)
- **House-price sources:** Eurostat HPI (quarterly and annual; total, new, existing), OECD analytical house prices (nominal HPI and real RHP), OECD RHPI (total, new, existing), BIS SPP (nominal and real), CZSO open data CEN0401 (flats and family houses, separately).
- **Official real:** OECD analytical RHP and BIS SPP real, both from 2008Q1.
- **Derived real:** nominal / Eurostat HICP.
- **Caveats:** all Czech house-price series start in 2008. The CZSO open-data file only contains data from 2015 and has no combined total index. No longer Czech national series was found.

#### CZ — Czechia: series list

| series_type | source | series id | freq | first | last | n | base |
|---|---|---|---|---|---|---|---|
| nominal_index | BIS Selected residential property prices (WS_SPP) | WS_SPP Q.CZ.N.628 — nominal | Q | 2008Q1 | 2026Q2 | 74 | 2010=100 |
| nominal_index | Czech Statistical Office (CZSO) open data CEN0401 | CEN0401 Česko, Byty (flats (apartments)), Bazický index (2015 = 100) | A | 2015 | 2025 | 11 | 2015=100 |
| nominal_index | Czech Statistical Office (CZSO) open data CEN0401 | CEN0401 Česko, Byty (flats (apartments)), Bazický index (2015 = 100) | Q | 2015Q1 | 2025Q4 | 44 | 2015=100 |
| nominal_index | Czech Statistical Office (CZSO) open data CEN0401 | CEN0401 Česko, Rodinné domy (family houses), Bazický index (2015 = 100) | A | 2015 | 2025 | 11 | 2015=100 |
| nominal_index | Czech Statistical Office (CZSO) open data CEN0401 | CEN0401 Česko, Rodinné domy (family houses), Bazický index (2015 = 100) | Q | 2015Q1 | 2025Q4 | 44 | 2015=100 |
| nominal_index | Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_EXST.I15_A_AVG.CZ — existing dwellings | A | 2008 | 2025 | 18 | 2015=100 (annual average) |
| nominal_index | Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_NEW.I15_A_AVG.CZ — new dwellings | A | 2008 | 2025 | 18 | 2015=100 (annual average) |
| nominal_index | Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.TOTAL.I15_A_AVG.CZ — all dwellings (new + existing) | A | 2008 | 2025 | 18 | 2015=100 (annual average) |
| nominal_index | Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_EXST.I15_Q.CZ — existing dwellings | Q | 2008Q1 | 2026Q2 | 74 | 2015=100 |
| nominal_index | Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_NEW.I15_Q.CZ — new dwellings | Q | 2008Q1 | 2026Q2 | 74 | 2015=100 |
| nominal_index | Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.TOTAL.I15_Q.CZ — all dwellings (new + existing) | Q | 2008Q1 | 2026Q2 | 74 | 2015=100 |
| nominal_index | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN CZE.A.HPI.IX — Nominal house price index | A | 2008 | 2025 | 18 | 2015=100 |
| nominal_index | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN CZE.Q.HPI.IX — Nominal house price index | Q | 2008Q1 | 2026Q2 | 74 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI CZE.A.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all | A | 2008 | 2025 | 18 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI CZE.A.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all | A | 2008 | 2025 | 18 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI CZE.A.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all | A | 2008 | 2025 | 18 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI CZE.Q.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all | Q | 2008Q1 | 2026Q2 | 74 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI CZE.Q.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all | Q | 2008Q1 | 2026Q2 | 74 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI CZE.Q.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all | Q | 2008Q1 | 2026Q2 | 74 | 2015=100 |
| real_index_official | BIS Selected residential property prices (WS_SPP) | WS_SPP Q.CZ.R.628 — real (CPI-deflated by BIS) | Q | 2008Q1 | 2026Q2 | 74 | 2010=100 |
| real_index_official | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN CZE.A.RHP.IX — RHP, OECD real (private consumption deflator) | A | 2008 | 2025 | 18 | 2015=100 |
| real_index_official | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN CZE.Q.RHP.IX — RHP, OECD real (private consumption deflator) | Q | 2008Q1 | 2026Q2 | 74 | 2015=100 |
| real_index_derived | DERIVED: BIS Selected residential property prices (WS_SPP) | WS_SPP Q.CZ.N.628 — nominal ‖ deflator: eurostat_hicp | Q | 2008Q1 | 2026Q2 | 74 | 2015=100 |
| real_index_derived | DERIVED: Czech Statistical Office (CZSO) open data CEN0401 | CEN0401 Česko, Byty (flats (apartments)), Bazický index (2015 = 100) ‖ deflator: eurostat_hicp | A | 2015 | 2025 | 11 | 2015=100 |
| real_index_derived | DERIVED: Czech Statistical Office (CZSO) open data CEN0401 | CEN0401 Česko, Byty (flats (apartments)), Bazický index (2015 = 100) ‖ deflator: eurostat_hicp | Q | 2015Q1 | 2025Q4 | 44 | 2015=100 |
| real_index_derived | DERIVED: Czech Statistical Office (CZSO) open data CEN0401 | CEN0401 Česko, Rodinné domy (family houses), Bazický index (2015 = 100) ‖ deflator: eurostat_hicp | A | 2015 | 2025 | 11 | 2015=100 |
| real_index_derived | DERIVED: Czech Statistical Office (CZSO) open data CEN0401 | CEN0401 Česko, Rodinné domy (family houses), Bazický index (2015 = 100) ‖ deflator: eurostat_hicp | Q | 2015Q1 | 2025Q4 | 44 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_EXST.I15_A_AVG.CZ — existing dwellings ‖ deflator: eurostat_hicp | A | 2008 | 2025 | 18 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_NEW.I15_A_AVG.CZ — new dwellings ‖ deflator: eurostat_hicp | A | 2008 | 2025 | 18 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.TOTAL.I15_A_AVG.CZ — all dwellings (new + existing) ‖ deflator: eurostat_hicp | A | 2008 | 2025 | 18 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_EXST.I15_Q.CZ — existing dwellings ‖ deflator: eurostat_hicp | Q | 2008Q1 | 2026Q2 | 74 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_NEW.I15_Q.CZ — new dwellings ‖ deflator: eurostat_hicp | Q | 2008Q1 | 2026Q2 | 74 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.TOTAL.I15_Q.CZ — all dwellings (new + existing) ‖ deflator: eurostat_hicp | Q | 2008Q1 | 2026Q2 | 74 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN CZE.A.HPI.IX — Nominal house price index ‖ deflator: eurostat_hicp | A | 2008 | 2025 | 18 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN CZE.Q.HPI.IX — Nominal house price index ‖ deflator: eurostat_hicp | Q | 2008Q1 | 2026Q2 | 74 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI CZE.A.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all ‖ deflator: eurostat_hicp | A | 2008 | 2025 | 18 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI CZE.A.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all ‖ deflator: eurostat_hicp | A | 2008 | 2025 | 18 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI CZE.A.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all ‖ deflator: eurostat_hicp | A | 2008 | 2025 | 18 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI CZE.Q.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all ‖ deflator: eurostat_hicp | Q | 2008Q1 | 2026Q2 | 74 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI CZE.Q.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all ‖ deflator: eurostat_hicp | Q | 2008Q1 | 2026Q2 | 74 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI CZE.Q.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all ‖ deflator: eurostat_hicp | Q | 2008Q1 | 2026Q2 | 74 | 2015=100 |
| deflator | Eurostat HICP monthly index (prc_hicp_minr, ECOICOP ver.2; earlier months from prc_hicp_midx) | prc_hicp_minr M.I15.TOTAL.CZ [eurostat_hicp] | M | 1996M01 | 2026M10 | 370 | 2015=100 |

### DK — Denmark (`DK_Denmark.csv`)
- **House-price sources:** OECD analytical (HPI and RHP) from 1970, BIS SPP (nominal and real) from 1970, BIS detailed (Statistics Denmark single-family houses from 1971, flats from 1992), Statistics Denmark StatBank EJ56 (one-family houses and owner-occupied flats, 1992Q1–2026Q2, 2022=100), OECD RHPI, Eurostat HPI.
- **Official real:** OECD RHP and BIS real, both from 1970.
- **Derived real:** Eurostat HICP. OECD national CPI is used for 1970–1995.
- **Caveats:** the long series (OECD analytical and BIS SPP) combine several national sources over time, as documented by BIS and OECD.

#### DK — Denmark: series list

| series_type | source | series id | freq | first | last | n | base |
|---|---|---|---|---|---|---|---|
| nominal_index | BIS Detailed residential property prices (WS_DPP) | WS_DPP Q.DK.0.2.0.1.6.0 — Denmark, whole country, single-family houses, nominal, source: Statistics Denmark | Q | 1971Q1 | 2026Q2 | 222 | 2022=100 |
| nominal_index | BIS Detailed residential property prices (WS_DPP) | WS_DPP Q.DK.0.8.0.1.6.0 — Denmark, whole country, flats, nominal, source: Statistics Denmark | Q | 1992Q1 | 2026Q2 | 138 | 2022=100 |
| nominal_index | BIS Selected residential property prices (WS_SPP) | WS_SPP Q.DK.N.628 — nominal | Q | 1970Q1 | 2026Q2 | 226 | 2010=100 |
| nominal_index | Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_EXST.I15_A_AVG.DK — existing dwellings | A | 2005 | 2025 | 21 | 2015=100 (annual average) |
| nominal_index | Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_NEW.I15_A_AVG.DK — new dwellings | A | 2005 | 2025 | 21 | 2015=100 (annual average) |
| nominal_index | Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.TOTAL.I15_A_AVG.DK — all dwellings (new + existing) | A | 2005 | 2025 | 21 | 2015=100 (annual average) |
| nominal_index | Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_EXST.I15_Q.DK — existing dwellings | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| nominal_index | Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_NEW.I15_Q.DK — new dwellings | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| nominal_index | Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.TOTAL.I15_Q.DK — all dwellings (new + existing) | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| nominal_index | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN DNK.A.HPI.IX — Nominal house price index | A | 1970 | 2025 | 56 | 2015=100 |
| nominal_index | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN DNK.Q.HPI.IX — Nominal house price index | Q | 1970Q1 | 2026Q2 | 226 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI DNK.A.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all | A | 2003 | 2025 | 23 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI DNK.A.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all | A | 2005 | 2025 | 21 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI DNK.A.RHPI.IX.N._Z._T.MULTI_F — RPPI nominal; vintage=all; dwellings=multi-family | A | 1992 | 2025 | 34 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI DNK.A.RHPI.IX.N._Z._T.SINGLE_F — RPPI nominal; vintage=all; dwellings=single-family | A | 1992 | 2025 | 34 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI DNK.A.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all | A | 2003 | 2025 | 23 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI DNK.Q.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all | Q | 2002Q4 | 2026Q2 | 95 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI DNK.Q.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI DNK.Q.RHPI.IX.N._Z._T.MULTI_F — RPPI nominal; vintage=all; dwellings=multi-family | Q | 1992Q1 | 2026Q2 | 138 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI DNK.Q.RHPI.IX.N._Z._T.SINGLE_F — RPPI nominal; vintage=all; dwellings=single-family | Q | 1992Q1 | 2026Q2 | 138 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI DNK.Q.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all | Q | 2002Q4 | 2026Q2 | 95 | 2015=100 |
| nominal_index | Statistics Denmark StatBank table EJ56 | EJ56 OMRÅDE=All Denmark, TAL=Index, EJENDOMSKATE=One-family houses | Q | 1992Q1 | 2026Q2 | 138 | 2022=100 |
| nominal_index | Statistics Denmark StatBank table EJ56 | EJ56 OMRÅDE=All Denmark, TAL=Index, EJENDOMSKATE=Owner-occupied flats, total | Q | 1992Q1 | 2026Q2 | 138 | 2022=100 |
| real_index_official | BIS Selected residential property prices (WS_SPP) | WS_SPP Q.DK.R.628 — real (CPI-deflated by BIS) | Q | 1970Q1 | 2026Q2 | 226 | 2010=100 |
| real_index_official | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN DNK.A.RHP.IX — RHP, OECD real (private consumption deflator) | A | 1970 | 2025 | 56 | 2015=100 |
| real_index_official | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN DNK.Q.RHP.IX — RHP, OECD real (private consumption deflator) | Q | 1970Q1 | 2026Q2 | 226 | 2015=100 |
| real_index_derived | DERIVED: BIS Detailed residential property prices (WS_DPP) | WS_DPP Q.DK.0.2.0.1.6.0 — Denmark, whole country, single-family houses, nominal, source: Statistics Denmark ‖ deflator: eurostat_hicp | Q | 1996Q1 | 2026Q2 | 122 | 2015=100 |
| real_index_derived | DERIVED: BIS Detailed residential property prices (WS_DPP) | WS_DPP Q.DK.0.2.0.1.6.0 — Denmark, whole country, single-family houses, nominal, source: Statistics Denmark ‖ deflator: oecd_natcpi | Q | 1971Q1 | 1995Q4 | 100 | 2015=100 |
| real_index_derived | DERIVED: BIS Detailed residential property prices (WS_DPP) | WS_DPP Q.DK.0.8.0.1.6.0 — Denmark, whole country, flats, nominal, source: Statistics Denmark ‖ deflator: eurostat_hicp | Q | 1996Q1 | 2026Q2 | 122 | 2015=100 |
| real_index_derived | DERIVED: BIS Detailed residential property prices (WS_DPP) | WS_DPP Q.DK.0.8.0.1.6.0 — Denmark, whole country, flats, nominal, source: Statistics Denmark ‖ deflator: oecd_natcpi | Q | 1992Q1 | 1995Q4 | 16 | 2015=100 |
| real_index_derived | DERIVED: BIS Selected residential property prices (WS_SPP) | WS_SPP Q.DK.N.628 — nominal ‖ deflator: eurostat_hicp | Q | 1996Q1 | 2026Q2 | 122 | 2015=100 |
| real_index_derived | DERIVED: BIS Selected residential property prices (WS_SPP) | WS_SPP Q.DK.N.628 — nominal ‖ deflator: oecd_natcpi | Q | 1970Q1 | 1995Q4 | 104 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_EXST.I15_A_AVG.DK — existing dwellings ‖ deflator: eurostat_hicp | A | 2005 | 2025 | 21 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_NEW.I15_A_AVG.DK — new dwellings ‖ deflator: eurostat_hicp | A | 2005 | 2025 | 21 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.TOTAL.I15_A_AVG.DK — all dwellings (new + existing) ‖ deflator: eurostat_hicp | A | 2005 | 2025 | 21 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_EXST.I15_Q.DK — existing dwellings ‖ deflator: eurostat_hicp | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_NEW.I15_Q.DK — new dwellings ‖ deflator: eurostat_hicp | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.TOTAL.I15_Q.DK — all dwellings (new + existing) ‖ deflator: eurostat_hicp | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN DNK.A.HPI.IX — Nominal house price index ‖ deflator: eurostat_hicp | A | 1996 | 2025 | 30 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN DNK.A.HPI.IX — Nominal house price index ‖ deflator: oecd_natcpi | A | 1970 | 1995 | 26 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN DNK.Q.HPI.IX — Nominal house price index ‖ deflator: eurostat_hicp | Q | 1996Q1 | 2026Q2 | 122 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN DNK.Q.HPI.IX — Nominal house price index ‖ deflator: oecd_natcpi | Q | 1970Q1 | 1995Q4 | 104 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI DNK.A.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all ‖ deflator: eurostat_hicp | A | 2003 | 2025 | 23 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI DNK.A.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all ‖ deflator: eurostat_hicp | A | 2005 | 2025 | 21 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI DNK.A.RHPI.IX.N._Z._T.MULTI_F — RPPI nominal; vintage=all; dwellings=multi-family ‖ deflator: eurostat_hicp | A | 1996 | 2025 | 30 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI DNK.A.RHPI.IX.N._Z._T.MULTI_F — RPPI nominal; vintage=all; dwellings=multi-family ‖ deflator: oecd_natcpi | A | 1992 | 1995 | 4 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI DNK.A.RHPI.IX.N._Z._T.SINGLE_F — RPPI nominal; vintage=all; dwellings=single-family ‖ deflator: eurostat_hicp | A | 1996 | 2025 | 30 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI DNK.A.RHPI.IX.N._Z._T.SINGLE_F — RPPI nominal; vintage=all; dwellings=single-family ‖ deflator: oecd_natcpi | A | 1992 | 1995 | 4 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI DNK.A.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all ‖ deflator: eurostat_hicp | A | 2003 | 2025 | 23 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI DNK.Q.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all ‖ deflator: eurostat_hicp | Q | 2002Q4 | 2026Q2 | 95 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI DNK.Q.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all ‖ deflator: eurostat_hicp | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI DNK.Q.RHPI.IX.N._Z._T.MULTI_F — RPPI nominal; vintage=all; dwellings=multi-family ‖ deflator: eurostat_hicp | Q | 1996Q1 | 2026Q2 | 122 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI DNK.Q.RHPI.IX.N._Z._T.MULTI_F — RPPI nominal; vintage=all; dwellings=multi-family ‖ deflator: oecd_natcpi | Q | 1992Q1 | 1995Q4 | 16 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI DNK.Q.RHPI.IX.N._Z._T.SINGLE_F — RPPI nominal; vintage=all; dwellings=single-family ‖ deflator: eurostat_hicp | Q | 1996Q1 | 2026Q2 | 122 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI DNK.Q.RHPI.IX.N._Z._T.SINGLE_F — RPPI nominal; vintage=all; dwellings=single-family ‖ deflator: oecd_natcpi | Q | 1992Q1 | 1995Q4 | 16 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI DNK.Q.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all ‖ deflator: eurostat_hicp | Q | 2002Q4 | 2026Q2 | 95 | 2015=100 |
| real_index_derived | DERIVED: Statistics Denmark StatBank table EJ56 | EJ56 OMRÅDE=All Denmark, TAL=Index, EJENDOMSKATE=One-family houses ‖ deflator: eurostat_hicp | Q | 1996Q1 | 2026Q2 | 122 | 2015=100 |
| real_index_derived | DERIVED: Statistics Denmark StatBank table EJ56 | EJ56 OMRÅDE=All Denmark, TAL=Index, EJENDOMSKATE=One-family houses ‖ deflator: oecd_natcpi | Q | 1992Q1 | 1995Q4 | 16 | 2015=100 |
| real_index_derived | DERIVED: Statistics Denmark StatBank table EJ56 | EJ56 OMRÅDE=All Denmark, TAL=Index, EJENDOMSKATE=Owner-occupied flats, total ‖ deflator: eurostat_hicp | Q | 1996Q1 | 2026Q2 | 122 | 2015=100 |
| real_index_derived | DERIVED: Statistics Denmark StatBank table EJ56 | EJ56 OMRÅDE=All Denmark, TAL=Index, EJENDOMSKATE=Owner-occupied flats, total ‖ deflator: oecd_natcpi | Q | 1992Q1 | 1995Q4 | 16 | 2015=100 |
| deflator | Eurostat HICP monthly index (prc_hicp_minr, ECOICOP ver.2; earlier months from prc_hicp_midx) | prc_hicp_minr M.I15.TOTAL.DK [eurostat_hicp] | M | 1996M01 | 2026M10 | 370 | 2015=100 |
| deflator | OECD Prices database (DSD_PRICES), national CPI | OECD.SDD.TPS:DSD_PRICES@DF_PRICES_ALL DNK.M.N.CPI.IX._T.N._Z [oecd_natcpi] | M | 1967M01 | 2025M12 | 708 | 2015=100 |

### HU — Hungary (`HU_Hungary.csv`)
- **House-price sources:** MNB House Price Index workbook 2026Q3 (sheet 1.1 nominal, sheet 1.2 real deflated by CPI; 1990Q1–2026Q3, 2001Q1=100), BIS detailed (the MNB index), BIS SPP (nominal from 1990, real from 1992), OECD RHPI long-run OHPI (owner-occupied, from 1990), OECD analytical (from 2007), OECD RHPI, Eurostat HPI (from 2007).
- **Official real:** MNB real (1990Q1–2026Q3), OECD RHP (2007+), BIS real (1992+).
- **Derived real:** Eurostat HICP. OECD national CPI is used for 1990–1995. The derived series matches the MNB official real index closely.
- **Caveats:** the 1990s MNB data rely on a smaller transaction sample, and MNB notes that the 1990s series has limited coverage. KSH (the Hungarian statistical office) HPI is available through Eurostat, because Hungary's Eurostat HPI comes from KSH.

#### HU — Hungary: series list

| series_type | source | series id | freq | first | last | n | base |
|---|---|---|---|---|---|---|---|
| nominal_index | BIS Detailed residential property prices (WS_DPP) | WS_DPP Q.HU.0.1.0.0.6.0 — Hungary, whole country, nominal, source: Magyar Nemzeti Bank (MNB) house price index | Q | 1990Q1 | 2026Q2 | 146 | 2001Q1=100 |
| nominal_index | BIS Selected residential property prices (WS_SPP) | WS_SPP Q.HU.N.628 — nominal | Q | 1990Q1 | 2026Q2 | 146 | 2010=100 |
| nominal_index | Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_EXST.I15_A_AVG.HU — existing dwellings | A | 2007 | 2025 | 19 | 2015=100 (annual average) |
| nominal_index | Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_NEW.I15_A_AVG.HU — new dwellings | A | 2007 | 2025 | 19 | 2015=100 (annual average) |
| nominal_index | Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.TOTAL.I15_A_AVG.HU — all dwellings (new + existing) | A | 2007 | 2025 | 19 | 2015=100 (annual average) |
| nominal_index | Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_EXST.I15_Q.HU — existing dwellings | Q | 2007Q1 | 2026Q2 | 78 | 2015=100 |
| nominal_index | Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_NEW.I15_Q.HU — new dwellings | Q | 2007Q1 | 2026Q2 | 78 | 2015=100 |
| nominal_index | Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.TOTAL.I15_Q.HU — all dwellings (new + existing) | Q | 2007Q1 | 2026Q2 | 78 | 2015=100 |
| nominal_index | MNB (Magyar Nemzeti Bank) House Price Index | MNB_house_price_index_2026Q3.xlsx sheet 1.1 — Aggregated nominal MNB House Price Index | Q | 1990Q1 | 2026Q3 | 147 | 2001Q1=100 |
| nominal_index | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN HUN.A.HPI.IX — Nominal house price index | A | 2007 | 2025 | 19 | 2015=100 |
| nominal_index | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN HUN.Q.HPI.IX — Nominal house price index | Q | 2007Q1 | 2026Q2 | 78 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI HUN.A.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all | A | 2007 | 2025 | 19 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI HUN.A.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all | A | 2007 | 2025 | 19 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI HUN.A.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all | A | 2007 | 2025 | 19 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI HUN.Q.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all | Q | 2007Q1 | 2026Q2 | 78 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI HUN.Q.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all | Q | 2007Q1 | 2026Q2 | 78 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI HUN.Q.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all | Q | 2007Q1 | 2026Q2 | 78 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI), OHPI long-run series | OECD-RHPI HUN.A.OHPI.IX.N._Z._T._T — Long-run nominal housing price index (owner-occupied) | A | 1990 | 2025 | 36 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI), OHPI long-run series | OECD-RHPI HUN.Q.OHPI.IX.N._Z._T._T — Long-run nominal housing price index (owner-occupied) | Q | 1990Q1 | 2026Q2 | 146 | 2015=100 |
| real_index_official | BIS Selected residential property prices (WS_SPP) | WS_SPP Q.HU.R.628 — real (CPI-deflated by BIS) | Q | 1992Q1 | 2026Q2 | 138 | 2010=100 |
| real_index_official | MNB (Magyar Nemzeti Bank) House Price Index | MNB_house_price_index_2026Q3.xlsx sheet 1.2 — Aggregated real MNB House Price Index (deflated by consumer price index) | Q | 1990Q1 | 2026Q3 | 147 | 2001Q1=100 |
| real_index_official | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN HUN.A.RHP.IX — RHP, OECD real (private consumption deflator) | A | 2007 | 2025 | 19 | 2015=100 |
| real_index_official | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN HUN.Q.RHP.IX — RHP, OECD real (private consumption deflator) | Q | 2007Q1 | 2026Q2 | 78 | 2015=100 |
| real_index_derived | DERIVED: BIS Detailed residential property prices (WS_DPP) | WS_DPP Q.HU.0.1.0.0.6.0 — Hungary, whole country, nominal, source: Magyar Nemzeti Bank (MNB) house price index ‖ deflator: eurostat_hicp | Q | 1996Q1 | 2026Q2 | 122 | 2015=100 |
| real_index_derived | DERIVED: BIS Detailed residential property prices (WS_DPP) | WS_DPP Q.HU.0.1.0.0.6.0 — Hungary, whole country, nominal, source: Magyar Nemzeti Bank (MNB) house price index ‖ deflator: oecd_natcpi | Q | 1990Q1 | 1995Q4 | 24 | 2015=100 |
| real_index_derived | DERIVED: BIS Selected residential property prices (WS_SPP) | WS_SPP Q.HU.N.628 — nominal ‖ deflator: eurostat_hicp | Q | 1996Q1 | 2026Q2 | 122 | 2015=100 |
| real_index_derived | DERIVED: BIS Selected residential property prices (WS_SPP) | WS_SPP Q.HU.N.628 — nominal ‖ deflator: oecd_natcpi | Q | 1990Q1 | 1995Q4 | 24 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_EXST.I15_A_AVG.HU — existing dwellings ‖ deflator: eurostat_hicp | A | 2007 | 2025 | 19 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_NEW.I15_A_AVG.HU — new dwellings ‖ deflator: eurostat_hicp | A | 2007 | 2025 | 19 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.TOTAL.I15_A_AVG.HU — all dwellings (new + existing) ‖ deflator: eurostat_hicp | A | 2007 | 2025 | 19 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_EXST.I15_Q.HU — existing dwellings ‖ deflator: eurostat_hicp | Q | 2007Q1 | 2026Q2 | 78 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_NEW.I15_Q.HU — new dwellings ‖ deflator: eurostat_hicp | Q | 2007Q1 | 2026Q2 | 78 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.TOTAL.I15_Q.HU — all dwellings (new + existing) ‖ deflator: eurostat_hicp | Q | 2007Q1 | 2026Q2 | 78 | 2015=100 |
| real_index_derived | DERIVED: MNB (Magyar Nemzeti Bank) House Price Index | MNB_house_price_index_2026Q3.xlsx sheet 1.1 — Aggregated nominal MNB House Price Index ‖ deflator: eurostat_hicp | Q | 1996Q1 | 2026Q3 | 123 | 2015=100 |
| real_index_derived | DERIVED: MNB (Magyar Nemzeti Bank) House Price Index | MNB_house_price_index_2026Q3.xlsx sheet 1.1 — Aggregated nominal MNB House Price Index ‖ deflator: oecd_natcpi | Q | 1990Q1 | 1995Q4 | 24 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN HUN.A.HPI.IX — Nominal house price index ‖ deflator: eurostat_hicp | A | 2007 | 2025 | 19 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN HUN.Q.HPI.IX — Nominal house price index ‖ deflator: eurostat_hicp | Q | 2007Q1 | 2026Q2 | 78 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI HUN.A.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all ‖ deflator: eurostat_hicp | A | 2007 | 2025 | 19 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI HUN.A.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all ‖ deflator: eurostat_hicp | A | 2007 | 2025 | 19 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI HUN.A.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all ‖ deflator: eurostat_hicp | A | 2007 | 2025 | 19 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI HUN.Q.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all ‖ deflator: eurostat_hicp | Q | 2007Q1 | 2026Q2 | 78 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI HUN.Q.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all ‖ deflator: eurostat_hicp | Q | 2007Q1 | 2026Q2 | 78 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI HUN.Q.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all ‖ deflator: eurostat_hicp | Q | 2007Q1 | 2026Q2 | 78 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI), OHPI long-run series | OECD-RHPI HUN.A.OHPI.IX.N._Z._T._T — Long-run nominal housing price index (owner-occupied) ‖ deflator: eurostat_hicp | A | 1996 | 2025 | 30 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI), OHPI long-run series | OECD-RHPI HUN.A.OHPI.IX.N._Z._T._T — Long-run nominal housing price index (owner-occupied) ‖ deflator: oecd_natcpi | A | 1990 | 1995 | 6 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI), OHPI long-run series | OECD-RHPI HUN.Q.OHPI.IX.N._Z._T._T — Long-run nominal housing price index (owner-occupied) ‖ deflator: eurostat_hicp | Q | 1996Q1 | 2026Q2 | 122 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI), OHPI long-run series | OECD-RHPI HUN.Q.OHPI.IX.N._Z._T._T — Long-run nominal housing price index (owner-occupied) ‖ deflator: oecd_natcpi | Q | 1990Q1 | 1995Q4 | 24 | 2015=100 |
| deflator | Eurostat HICP monthly index (prc_hicp_minr, ECOICOP ver.2; earlier months from prc_hicp_midx) | prc_hicp_minr M.I15.TOTAL.HU [eurostat_hicp] | M | 1996M01 | 2026M10 | 370 | 2015=100 |
| deflator | OECD Prices database (DSD_PRICES), national CPI | OECD.SDD.TPS:DSD_PRICES@DF_PRICES_ALL HUN.M.N.CPI.IX._T.N._Z [oecd_natcpi] | M | 1980M01 | 2025M12 | 552 | 2015=100 |

### PL — Poland (`PL_Poland.csv`)
- **House-price sources:** OECD analytical (HPI and RHP) from 2005, Eurostat HPI (from 2005 for total; from 2010 for new/existing), OECD RHPI, BIS SPP (from 2010), NBP BaRN `ceny_mieszkan.xlsx` (harmonised hedonic index, existing flats, secondary market, 7 big cities; 2006Q4–2026Q3; 2006Q3=100).
- **Official real:** OECD RHP and BIS real.
- **Derived real:** Eurostat HICP.
- **Caveats:** the NBP index covers only the secondary market for flats in 7 large cities, so it is not a national index. The NBP file has no value for 2006Q3. No GUS index going further back was found as a downloadable file.

#### PL — Poland: series list

| series_type | source | series id | freq | first | last | n | base |
|---|---|---|---|---|---|---|---|
| nominal_index | BIS Selected residential property prices (WS_SPP) | WS_SPP Q.PL.N.628 — nominal | Q | 2010Q1 | 2026Q2 | 66 | 2010=100 |
| nominal_index | Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_EXST.I15_A_AVG.PL — existing dwellings | A | 2010 | 2025 | 16 | 2015=100 (annual average) |
| nominal_index | Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_NEW.I15_A_AVG.PL — new dwellings | A | 2010 | 2025 | 16 | 2015=100 (annual average) |
| nominal_index | Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.TOTAL.I15_A_AVG.PL — all dwellings (new + existing) | A | 2010 | 2025 | 16 | 2015=100 (annual average) |
| nominal_index | Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_EXST.I15_Q.PL — existing dwellings | Q | 2010Q1 | 2026Q2 | 66 | 2015=100 |
| nominal_index | Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_NEW.I15_Q.PL — new dwellings | Q | 2010Q1 | 2026Q2 | 66 | 2015=100 |
| nominal_index | Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.TOTAL.I15_Q.PL — all dwellings (new + existing) | Q | 2010Q1 | 2026Q2 | 66 | 2015=100 |
| nominal_index | Narodowy Bank Polski (NBP) BaRN database | ceny_mieszkan.xlsx, sheet 'Rynek wtórny', 'Zharmonizowany indeks (III kw. 2006 = 100)' — harmonized hedonic index, existing flats, 7 big cities | Q | 2006Q4 | 2026Q3 | 80 | 2006Q3=100 |
| nominal_index | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN POL.A.HPI.IX — Nominal house price index | A | 2005 | 2025 | 21 | 2015=100 |
| nominal_index | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN POL.Q.HPI.IX — Nominal house price index | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI POL.A.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all | A | 2010 | 2025 | 16 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI POL.A.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all | A | 2010 | 2025 | 16 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI POL.A.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all | A | 2005 | 2025 | 21 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI POL.Q.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all | Q | 2010Q1 | 2026Q2 | 66 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI POL.Q.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all | Q | 2010Q1 | 2026Q2 | 66 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI POL.Q.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| real_index_official | BIS Selected residential property prices (WS_SPP) | WS_SPP Q.PL.R.628 — real (CPI-deflated by BIS) | Q | 2010Q1 | 2026Q2 | 66 | 2010=100 |
| real_index_official | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN POL.A.RHP.IX — RHP, OECD real (private consumption deflator) | A | 2005 | 2025 | 21 | 2015=100 |
| real_index_official | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN POL.Q.RHP.IX — RHP, OECD real (private consumption deflator) | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| real_index_derived | DERIVED: BIS Selected residential property prices (WS_SPP) | WS_SPP Q.PL.N.628 — nominal ‖ deflator: eurostat_hicp | Q | 2010Q1 | 2026Q2 | 66 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_EXST.I15_A_AVG.PL — existing dwellings ‖ deflator: eurostat_hicp | A | 2010 | 2025 | 16 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_NEW.I15_A_AVG.PL — new dwellings ‖ deflator: eurostat_hicp | A | 2010 | 2025 | 16 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.TOTAL.I15_A_AVG.PL — all dwellings (new + existing) ‖ deflator: eurostat_hicp | A | 2010 | 2025 | 16 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_EXST.I15_Q.PL — existing dwellings ‖ deflator: eurostat_hicp | Q | 2010Q1 | 2026Q2 | 66 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_NEW.I15_Q.PL — new dwellings ‖ deflator: eurostat_hicp | Q | 2010Q1 | 2026Q2 | 66 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.TOTAL.I15_Q.PL — all dwellings (new + existing) ‖ deflator: eurostat_hicp | Q | 2010Q1 | 2026Q2 | 66 | 2015=100 |
| real_index_derived | DERIVED: Narodowy Bank Polski (NBP) BaRN database | ceny_mieszkan.xlsx, sheet 'Rynek wtórny', 'Zharmonizowany indeks (III kw. 2006 = 100)' — harmonized hedonic index, existing flats, 7 big cities ‖ deflator: eurostat_hicp | Q | 2006Q4 | 2026Q3 | 80 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN POL.A.HPI.IX — Nominal house price index ‖ deflator: eurostat_hicp | A | 2005 | 2025 | 21 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN POL.Q.HPI.IX — Nominal house price index ‖ deflator: eurostat_hicp | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI POL.A.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all ‖ deflator: eurostat_hicp | A | 2010 | 2025 | 16 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI POL.A.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all ‖ deflator: eurostat_hicp | A | 2010 | 2025 | 16 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI POL.A.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all ‖ deflator: eurostat_hicp | A | 2005 | 2025 | 21 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI POL.Q.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all ‖ deflator: eurostat_hicp | Q | 2010Q1 | 2026Q2 | 66 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI POL.Q.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all ‖ deflator: eurostat_hicp | Q | 2010Q1 | 2026Q2 | 66 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI POL.Q.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all ‖ deflator: eurostat_hicp | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| deflator | Eurostat HICP monthly index (prc_hicp_minr, ECOICOP ver.2; earlier months from prc_hicp_midx) | prc_hicp_minr M.I15.TOTAL.PL [eurostat_hicp] | M | 1996M01 | 2026M10 | 370 | 2015=100 |

### RO — Romania (`RO_Romania.csv`)
- **House-price sources:** Eurostat HPI (from 2009), OECD analytical (HPI and RHP, from 2009), OECD RHPI, BIS SPP.
- **Official real:** OECD RHP and BIS real.
- **Derived real:** Eurostat HICP.
- **Caveats:** the INS (Romanian national statistics) TEMPO database returned HTTP 500, so no national series was added. All series start in 2009.

#### RO — Romania: series list

| series_type | source | series id | freq | first | last | n | base |
|---|---|---|---|---|---|---|---|
| nominal_index | BIS Selected residential property prices (WS_SPP) | WS_SPP Q.RO.N.628 — nominal | Q | 2009Q1 | 2026Q2 | 70 | 2010=100 |
| nominal_index | Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_EXST.I15_A_AVG.RO — existing dwellings | A | 2009 | 2025 | 17 | 2015=100 (annual average) |
| nominal_index | Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_NEW.I15_A_AVG.RO — new dwellings | A | 2009 | 2025 | 17 | 2015=100 (annual average) |
| nominal_index | Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.TOTAL.I15_A_AVG.RO — all dwellings (new + existing) | A | 2009 | 2025 | 17 | 2015=100 (annual average) |
| nominal_index | Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_EXST.I15_Q.RO — existing dwellings | Q | 2009Q1 | 2026Q2 | 70 | 2015=100 |
| nominal_index | Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_NEW.I15_Q.RO — new dwellings | Q | 2009Q1 | 2026Q2 | 70 | 2015=100 |
| nominal_index | Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.TOTAL.I15_Q.RO — all dwellings (new + existing) | Q | 2009Q1 | 2026Q2 | 70 | 2015=100 |
| nominal_index | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN ROU.A.HPI.IX — Nominal house price index | A | 2009 | 2025 | 17 | 2015=100 |
| nominal_index | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN ROU.Q.HPI.IX — Nominal house price index | Q | 2009Q1 | 2026Q2 | 70 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI ROU.A.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all | A | 2009 | 2025 | 17 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI ROU.A.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all | A | 2009 | 2025 | 17 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI ROU.A.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all | A | 2009 | 2025 | 17 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI ROU.Q.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all | Q | 2009Q1 | 2026Q2 | 70 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI ROU.Q.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all | Q | 2009Q1 | 2026Q2 | 70 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI ROU.Q.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all | Q | 2009Q1 | 2026Q2 | 70 | 2015=100 |
| real_index_official | BIS Selected residential property prices (WS_SPP) | WS_SPP Q.RO.R.628 — real (CPI-deflated by BIS) | Q | 2009Q1 | 2026Q2 | 70 | 2010=100 |
| real_index_official | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN ROU.A.RHP.IX — RHP, OECD real (private consumption deflator) | A | 2009 | 2025 | 17 | 2015=100 |
| real_index_official | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN ROU.Q.RHP.IX — RHP, OECD real (private consumption deflator) | Q | 2009Q1 | 2026Q2 | 70 | 2015=100 |
| real_index_derived | DERIVED: BIS Selected residential property prices (WS_SPP) | WS_SPP Q.RO.N.628 — nominal ‖ deflator: eurostat_hicp | Q | 2009Q1 | 2026Q2 | 70 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_EXST.I15_A_AVG.RO — existing dwellings ‖ deflator: eurostat_hicp | A | 2009 | 2025 | 17 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_NEW.I15_A_AVG.RO — new dwellings ‖ deflator: eurostat_hicp | A | 2009 | 2025 | 17 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.TOTAL.I15_A_AVG.RO — all dwellings (new + existing) ‖ deflator: eurostat_hicp | A | 2009 | 2025 | 17 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_EXST.I15_Q.RO — existing dwellings ‖ deflator: eurostat_hicp | Q | 2009Q1 | 2026Q2 | 70 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_NEW.I15_Q.RO — new dwellings ‖ deflator: eurostat_hicp | Q | 2009Q1 | 2026Q2 | 70 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.TOTAL.I15_Q.RO — all dwellings (new + existing) ‖ deflator: eurostat_hicp | Q | 2009Q1 | 2026Q2 | 70 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN ROU.A.HPI.IX — Nominal house price index ‖ deflator: eurostat_hicp | A | 2009 | 2025 | 17 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN ROU.Q.HPI.IX — Nominal house price index ‖ deflator: eurostat_hicp | Q | 2009Q1 | 2026Q2 | 70 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI ROU.A.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all ‖ deflator: eurostat_hicp | A | 2009 | 2025 | 17 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI ROU.A.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all ‖ deflator: eurostat_hicp | A | 2009 | 2025 | 17 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI ROU.A.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all ‖ deflator: eurostat_hicp | A | 2009 | 2025 | 17 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI ROU.Q.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all ‖ deflator: eurostat_hicp | Q | 2009Q1 | 2026Q2 | 70 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI ROU.Q.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all ‖ deflator: eurostat_hicp | Q | 2009Q1 | 2026Q2 | 70 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI ROU.Q.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all ‖ deflator: eurostat_hicp | Q | 2009Q1 | 2026Q2 | 70 | 2015=100 |
| deflator | Eurostat HICP monthly index (prc_hicp_minr, ECOICOP ver.2; earlier months from prc_hicp_midx) | prc_hicp_minr M.I15.TOTAL.RO [eurostat_hicp] | M | 1996M01 | 2026M10 | 370 | 2015=100 |

### SE — Sweden (`SE_Sweden.csv`)
- **House-price sources:** OECD analytical (HPI and RHP) from 1970, BIS SPP from 1970, Statistics Sweden SCB FastpiPSRegKv (one- and two-dwelling buildings, 1986Q1–2026Q3, 1981=100), OECD RHPI long-run OHPI (from 1986), BIS detailed (SCB), OECD RHPI, Eurostat HPI.
- **Official real:** OECD RHP and BIS real, both from 1970.
- **Derived real:** Eurostat HICP. OECD national CPI is used for 1970–1995.
- **Caveats:** SCB's index covers one- and two-dwelling buildings (houses), not flats.

#### SE — Sweden: series list

| series_type | source | series id | freq | first | last | n | base |
|---|---|---|---|---|---|---|---|
| nominal_index | BIS Detailed residential property prices (WS_DPP) | WS_DPP Q.SE.0.2.0.1.0.0 — Sweden, whole country, one- and two-dwelling buildings, nominal, source: Statistics Sweden | Q | 1986Q1 | 2026Q3 | 163 | 1981=100 |
| nominal_index | BIS Selected residential property prices (WS_SPP) | WS_SPP Q.SE.N.628 — nominal | Q | 1970Q1 | 2026Q2 | 226 | 2010=100 |
| nominal_index | Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_EXST.I15_A_AVG.SE — existing dwellings | A | 2005 | 2025 | 21 | 2015=100 (annual average) |
| nominal_index | Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_NEW.I15_A_AVG.SE — new dwellings | A | 2005 | 2025 | 21 | 2015=100 (annual average) |
| nominal_index | Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.TOTAL.I15_A_AVG.SE — all dwellings (new + existing) | A | 2005 | 2025 | 21 | 2015=100 (annual average) |
| nominal_index | Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_EXST.I15_Q.SE — existing dwellings | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| nominal_index | Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_NEW.I15_Q.SE — new dwellings | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| nominal_index | Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.TOTAL.I15_Q.SE — all dwellings (new + existing) | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| nominal_index | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN SWE.A.HPI.IX — Nominal house price index | A | 1970 | 2025 | 56 | 2015=100 |
| nominal_index | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN SWE.Q.HPI.IX — Nominal house price index | Q | 1970Q1 | 2026Q2 | 226 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI SWE.A.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all | A | 2005 | 2025 | 21 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI SWE.A.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all | A | 2005 | 2025 | 21 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI SWE.A.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all | A | 2005 | 2025 | 21 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI SWE.Q.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI SWE.Q.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI SWE.Q.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI), OHPI long-run series | OECD-RHPI SWE.A.OHPI.IX.N._Z._T._T — Long-run nominal housing price index (owner-occupied) | A | 1986 | 2025 | 40 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI), OHPI long-run series | OECD-RHPI SWE.Q.OHPI.IX.N._Z._T._T — Long-run nominal housing price index (owner-occupied) | Q | 1986Q1 | 2026Q3 | 163 | 2015=100 |
| nominal_index | Statistics Sweden (SCB) table FastpiPSRegKv | FastpiPSRegKv Region=00 (Sweden), ContentsCode=BO0501K2 — real estate price index for one- and two-dwelling buildings for permanent living | Q | 1986Q1 | 2026Q3 | 163 | 1981=100 |
| real_index_official | BIS Selected residential property prices (WS_SPP) | WS_SPP Q.SE.R.628 — real (CPI-deflated by BIS) | Q | 1970Q1 | 2026Q2 | 226 | 2010=100 |
| real_index_official | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN SWE.A.RHP.IX — RHP, OECD real (private consumption deflator) | A | 1970 | 2025 | 56 | 2015=100 |
| real_index_official | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN SWE.Q.RHP.IX — RHP, OECD real (private consumption deflator) | Q | 1970Q1 | 2026Q2 | 226 | 2015=100 |
| real_index_derived | DERIVED: BIS Detailed residential property prices (WS_DPP) | WS_DPP Q.SE.0.2.0.1.0.0 — Sweden, whole country, one- and two-dwelling buildings, nominal, source: Statistics Sweden ‖ deflator: eurostat_hicp | Q | 1996Q1 | 2026Q3 | 123 | 2015=100 |
| real_index_derived | DERIVED: BIS Detailed residential property prices (WS_DPP) | WS_DPP Q.SE.0.2.0.1.0.0 — Sweden, whole country, one- and two-dwelling buildings, nominal, source: Statistics Sweden ‖ deflator: oecd_natcpi | Q | 1986Q1 | 1995Q4 | 40 | 2015=100 |
| real_index_derived | DERIVED: BIS Selected residential property prices (WS_SPP) | WS_SPP Q.SE.N.628 — nominal ‖ deflator: eurostat_hicp | Q | 1996Q1 | 2026Q2 | 122 | 2015=100 |
| real_index_derived | DERIVED: BIS Selected residential property prices (WS_SPP) | WS_SPP Q.SE.N.628 — nominal ‖ deflator: oecd_natcpi | Q | 1970Q1 | 1995Q4 | 104 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_EXST.I15_A_AVG.SE — existing dwellings ‖ deflator: eurostat_hicp | A | 2005 | 2025 | 21 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_NEW.I15_A_AVG.SE — new dwellings ‖ deflator: eurostat_hicp | A | 2005 | 2025 | 21 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.TOTAL.I15_A_AVG.SE — all dwellings (new + existing) ‖ deflator: eurostat_hicp | A | 2005 | 2025 | 21 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_EXST.I15_Q.SE — existing dwellings ‖ deflator: eurostat_hicp | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_NEW.I15_Q.SE — new dwellings ‖ deflator: eurostat_hicp | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.TOTAL.I15_Q.SE — all dwellings (new + existing) ‖ deflator: eurostat_hicp | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN SWE.A.HPI.IX — Nominal house price index ‖ deflator: eurostat_hicp | A | 1996 | 2025 | 30 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN SWE.A.HPI.IX — Nominal house price index ‖ deflator: oecd_natcpi | A | 1970 | 1995 | 26 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN SWE.Q.HPI.IX — Nominal house price index ‖ deflator: eurostat_hicp | Q | 1996Q1 | 2026Q2 | 122 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN SWE.Q.HPI.IX — Nominal house price index ‖ deflator: oecd_natcpi | Q | 1970Q1 | 1995Q4 | 104 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI SWE.A.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all ‖ deflator: eurostat_hicp | A | 2005 | 2025 | 21 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI SWE.A.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all ‖ deflator: eurostat_hicp | A | 2005 | 2025 | 21 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI SWE.A.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all ‖ deflator: eurostat_hicp | A | 2005 | 2025 | 21 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI SWE.Q.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all ‖ deflator: eurostat_hicp | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI SWE.Q.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all ‖ deflator: eurostat_hicp | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI SWE.Q.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all ‖ deflator: eurostat_hicp | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI), OHPI long-run series | OECD-RHPI SWE.A.OHPI.IX.N._Z._T._T — Long-run nominal housing price index (owner-occupied) ‖ deflator: eurostat_hicp | A | 1996 | 2025 | 30 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI), OHPI long-run series | OECD-RHPI SWE.A.OHPI.IX.N._Z._T._T — Long-run nominal housing price index (owner-occupied) ‖ deflator: oecd_natcpi | A | 1986 | 1995 | 10 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI), OHPI long-run series | OECD-RHPI SWE.Q.OHPI.IX.N._Z._T._T — Long-run nominal housing price index (owner-occupied) ‖ deflator: eurostat_hicp | Q | 1996Q1 | 2026Q3 | 123 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI), OHPI long-run series | OECD-RHPI SWE.Q.OHPI.IX.N._Z._T._T — Long-run nominal housing price index (owner-occupied) ‖ deflator: oecd_natcpi | Q | 1986Q1 | 1995Q4 | 40 | 2015=100 |
| real_index_derived | DERIVED: Statistics Sweden (SCB) table FastpiPSRegKv | FastpiPSRegKv Region=00 (Sweden), ContentsCode=BO0501K2 — real estate price index for one- and two-dwelling buildings for permanent living ‖ deflator: eurostat_hicp | Q | 1996Q1 | 2026Q3 | 123 | 2015=100 |
| real_index_derived | DERIVED: Statistics Sweden (SCB) table FastpiPSRegKv | FastpiPSRegKv Region=00 (Sweden), ContentsCode=BO0501K2 — real estate price index for one- and two-dwelling buildings for permanent living ‖ deflator: oecd_natcpi | Q | 1986Q1 | 1995Q4 | 40 | 2015=100 |
| deflator | Eurostat HICP monthly index (prc_hicp_minr, ECOICOP ver.2; earlier months from prc_hicp_midx) | prc_hicp_minr M.I15.TOTAL.SE [eurostat_hicp] | M | 1996M01 | 2026M10 | 370 | 2015=100 |
| deflator | OECD Prices database (DSD_PRICES), national CPI | OECD.SDD.TPS:DSD_PRICES@DF_PRICES_ALL SWE.M.N.CPI.IX._T.N._Z [oecd_natcpi] | M | 1955M01 | 2025M12 | 852 | 2015=100 |

### GB — United Kingdom (`GB_United_Kingdom.csv`)
- **House-price sources:**
  - UK HPI (HM Land Registry / ONS) full file, monthly 1968M04–2026M09, base January 2023=100.
  - Nationwide "UK house prices since 1952", quarterly 1952Q4–2026Q3, 1952Q4=100.
  - Nationwide monthly index, 1991M01–2026M11, 1993Q1=100.
  - OECD analytical (HPI and RHP), BIS SPP, OECD RHPI (monthly from 1968M04), Eurostat HPI (to 2019/2020Q3, because the UK left the EU).
- **Official real:**
  - OECD RHP (private consumption deflator).
  - BIS SPP real (CPI).
  - Nationwide "UK house prices adjusted for inflation" (deflated by the ONS RPI), quarterly 1975Q1–2026Q3. This series is expressed in the prices of the latest quarter in the file (2026Q3), i.e. in £ of 2026Q3, not as a 2015=100 index. The fitted "trend" column in that file is not included.
- **Deflators:** OECD HICP (equals ONS CPI D7BT, 1988M01–2026M10). For earlier periods, OECD national CPI (equals ONS CPIH, from 1955) and the ONS long-run RPI CDKO (annual from 1800, monthly from 1947M06).
- **Caveats:**
  - Nationwide uses mortgage-approval data, so it differs in method from the UK HPI, which is based on completed sales.
  - The UK HPI was revised in methodology in 2016 (hedonic mix-adjustment).
  - The pre-1988 derived series use CPIH or RPI. These are different price concepts from the CPI/HICP, and RPI runs higher.

#### GB — United Kingdom: series list

| series_type | source | series id | freq | first | last | n | base |
|---|---|---|---|---|---|---|---|
| nominal_index | BIS Selected residential property prices (WS_SPP) | WS_SPP Q.GB.N.628 — nominal | Q | 1968Q2 | 2026Q2 | 233 | 2010=100 |
| nominal_index | Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_EXST.I15_A_AVG.UK — existing dwellings | A | 2005 | 2019 | 15 | 2015=100 (annual average) |
| nominal_index | Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_NEW.I15_A_AVG.UK — new dwellings | A | 2005 | 2019 | 15 | 2015=100 (annual average) |
| nominal_index | Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.TOTAL.I15_A_AVG.UK — all dwellings (new + existing) | A | 2005 | 2019 | 15 | 2015=100 (annual average) |
| nominal_index | Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_EXST.I15_Q.UK — existing dwellings | Q | 2005Q1 | 2020Q3 | 63 | 2015=100 |
| nominal_index | Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_NEW.I15_Q.UK — new dwellings | Q | 2005Q1 | 2020Q3 | 63 | 2015=100 |
| nominal_index | Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.TOTAL.I15_Q.UK — all dwellings (new + existing) | Q | 2005Q1 | 2020Q3 | 63 | 2015=100 |
| nominal_index | Nationwide House Price Index (UK house prices since 1952) | UK house prices since 1952: All Houses (UK), Index (not seasonally adjusted) | Q | 1952Q4 | 2026Q3 | 296 | 1952Q4=100 |
| nominal_index | Nationwide House Price Index (monthly) | Monthly: UK, INDEX Q1 1993=100 (not seasonally adjusted) | M | 1991M01 | 2026M11 | 431 | 1993Q1=100 |
| nominal_index | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN GBR.A.HPI.IX — Nominal house price index | A | 1969 | 2025 | 57 | 2015=100 |
| nominal_index | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN GBR.Q.HPI.IX — Nominal house price index | Q | 1968Q2 | 2026Q2 | 233 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.A.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all | A | 2005 | 2025 | 21 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.A.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all | A | 2005 | 2025 | 21 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.A.RHPI.IX.N._Z._T.MULTI_F — RPPI nominal; vintage=all; dwellings=multi-family | A | 2005 | 2025 | 21 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.A.RHPI.IX.N._Z._T.SINGLE_F — RPPI nominal; vintage=all; dwellings=single-family | A | 2005 | 2025 | 21 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.A.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all | A | 1969 | 2025 | 57 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.M.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all | M | 2005M01 | 2026M07 | 259 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.M.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all | M | 2005M01 | 2026M07 | 259 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.M.RHPI.IX.N._Z._T.MULTI_F — RPPI nominal; vintage=all; dwellings=multi-family | M | 2005M01 | 2026M09 | 261 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.M.RHPI.IX.N._Z._T.SINGLE_F — RPPI nominal; vintage=all; dwellings=single-family | M | 2005M01 | 2026M09 | 261 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.M.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all | M | 1968M04 | 2026M09 | 702 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.Q.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.Q.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.Q.RHPI.IX.N._Z._T.MULTI_F — RPPI nominal; vintage=all; dwellings=multi-family | Q | 2005Q1 | 2026Q3 | 87 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.Q.RHPI.IX.N._Z._T.SINGLE_F — RPPI nominal; vintage=all; dwellings=single-family | Q | 2005Q1 | 2026Q3 | 87 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.Q.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all | Q | 1968Q2 | 2026Q3 | 234 | 2015=100 |
| nominal_index | UK House Price Index (HM Land Registry / ONS) | UK HPI full file: United Kingdom, Index (not seasonally adjusted) | M | 1968M04 | 2026M09 | 702 | January 2023=100 |
| real_index_official | BIS Selected residential property prices (WS_SPP) | WS_SPP Q.GB.R.628 — real (CPI-deflated by BIS) | Q | 1968Q2 | 2026Q2 | 233 | 2010=100 |
| real_index_official | Nationwide House Price Index (UK house prices adjusted for inflation) | RealHP: 'Real' House Price (See Note B) — Nationwide nominal house price adjusted for retail prices (ONS RPI), expressed in current prices | Q | 1975Q1 | 2026Q3 | 207 | latest quarter of file (2026Q3) prices; see README |
| real_index_official | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN GBR.A.RHP.IX — RHP, OECD real (private consumption deflator) | A | 1969 | 2025 | 57 | 2015=100 |
| real_index_official | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN GBR.Q.RHP.IX — RHP, OECD real (private consumption deflator) | Q | 1968Q2 | 2026Q2 | 233 | 2015=100 |
| real_index_derived | DERIVED: BIS Selected residential property prices (WS_SPP) | WS_SPP Q.GB.N.628 — nominal ‖ deflator: oecd_hicp | Q | 1988Q1 | 2026Q2 | 154 | 2015=100 |
| real_index_derived | DERIVED: BIS Selected residential property prices (WS_SPP) | WS_SPP Q.GB.N.628 — nominal ‖ deflator: oecd_natcpi | Q | 1968Q2 | 1987Q4 | 79 | 2015=100 |
| real_index_derived | DERIVED: BIS Selected residential property prices (WS_SPP) | WS_SPP Q.GB.N.628 — nominal ‖ deflator: ons_rpi_long | Q | 1968Q2 | 1987Q4 | 79 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_EXST.I15_A_AVG.UK — existing dwellings ‖ deflator: oecd_hicp | A | 2005 | 2019 | 15 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_NEW.I15_A_AVG.UK — new dwellings ‖ deflator: oecd_hicp | A | 2005 | 2019 | 15 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.TOTAL.I15_A_AVG.UK — all dwellings (new + existing) ‖ deflator: oecd_hicp | A | 2005 | 2019 | 15 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_EXST.I15_Q.UK — existing dwellings ‖ deflator: oecd_hicp | Q | 2005Q1 | 2020Q3 | 63 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_NEW.I15_Q.UK — new dwellings ‖ deflator: oecd_hicp | Q | 2005Q1 | 2020Q3 | 63 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.TOTAL.I15_Q.UK — all dwellings (new + existing) ‖ deflator: oecd_hicp | Q | 2005Q1 | 2020Q3 | 63 | 2015=100 |
| real_index_derived | DERIVED: Nationwide House Price Index (UK house prices since 1952) | UK house prices since 1952: All Houses (UK), Index (not seasonally adjusted) ‖ deflator: oecd_hicp | Q | 1988Q1 | 2026Q3 | 155 | 2015=100 |
| real_index_derived | DERIVED: Nationwide House Price Index (UK house prices since 1952) | UK house prices since 1952: All Houses (UK), Index (not seasonally adjusted) ‖ deflator: oecd_natcpi | Q | 1955Q1 | 1987Q4 | 132 | 2015=100 |
| real_index_derived | DERIVED: Nationwide House Price Index (UK house prices since 1952) | UK house prices since 1952: All Houses (UK), Index (not seasonally adjusted) ‖ deflator: ons_rpi_long | Q | 1952Q4 | 1987Q4 | 141 | 2015=100 |
| real_index_derived | DERIVED: Nationwide House Price Index (monthly) | Monthly: UK, INDEX Q1 1993=100 (not seasonally adjusted) ‖ deflator: oecd_hicp | M | 1991M01 | 2026M10 | 430 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN GBR.A.HPI.IX — Nominal house price index ‖ deflator: oecd_hicp | A | 1996 | 2025 | 30 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN GBR.A.HPI.IX — Nominal house price index ‖ deflator: oecd_natcpi | A | 1969 | 1995 | 27 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN GBR.A.HPI.IX — Nominal house price index ‖ deflator: ons_rpi_long | A | 1969 | 1995 | 27 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN GBR.Q.HPI.IX — Nominal house price index ‖ deflator: oecd_hicp | Q | 1988Q1 | 2026Q2 | 154 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN GBR.Q.HPI.IX — Nominal house price index ‖ deflator: oecd_natcpi | Q | 1968Q2 | 1987Q4 | 79 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN GBR.Q.HPI.IX — Nominal house price index ‖ deflator: ons_rpi_long | Q | 1968Q2 | 1987Q4 | 79 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.A.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all ‖ deflator: oecd_hicp | A | 2005 | 2025 | 21 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.A.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all ‖ deflator: oecd_hicp | A | 2005 | 2025 | 21 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.A.RHPI.IX.N._Z._T.MULTI_F — RPPI nominal; vintage=all; dwellings=multi-family ‖ deflator: oecd_hicp | A | 2005 | 2025 | 21 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.A.RHPI.IX.N._Z._T.SINGLE_F — RPPI nominal; vintage=all; dwellings=single-family ‖ deflator: oecd_hicp | A | 2005 | 2025 | 21 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.A.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all ‖ deflator: oecd_hicp | A | 1996 | 2025 | 30 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.A.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all ‖ deflator: oecd_natcpi | A | 1969 | 1995 | 27 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.A.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all ‖ deflator: ons_rpi_long | A | 1969 | 1995 | 27 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.M.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all ‖ deflator: oecd_hicp | M | 2005M01 | 2026M07 | 259 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.M.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all ‖ deflator: oecd_hicp | M | 2005M01 | 2026M07 | 259 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.M.RHPI.IX.N._Z._T.MULTI_F — RPPI nominal; vintage=all; dwellings=multi-family ‖ deflator: oecd_hicp | M | 2005M01 | 2026M09 | 261 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.M.RHPI.IX.N._Z._T.SINGLE_F — RPPI nominal; vintage=all; dwellings=single-family ‖ deflator: oecd_hicp | M | 2005M01 | 2026M09 | 261 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.M.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all ‖ deflator: oecd_hicp | M | 1988M01 | 2026M09 | 465 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.M.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all ‖ deflator: oecd_natcpi | M | 1968M04 | 1987M12 | 237 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.M.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all ‖ deflator: ons_rpi_long | M | 1968M04 | 1987M12 | 237 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.Q.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all ‖ deflator: oecd_hicp | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.Q.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all ‖ deflator: oecd_hicp | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.Q.RHPI.IX.N._Z._T.MULTI_F — RPPI nominal; vintage=all; dwellings=multi-family ‖ deflator: oecd_hicp | Q | 2005Q1 | 2026Q3 | 87 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.Q.RHPI.IX.N._Z._T.SINGLE_F — RPPI nominal; vintage=all; dwellings=single-family ‖ deflator: oecd_hicp | Q | 2005Q1 | 2026Q3 | 87 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.Q.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all ‖ deflator: oecd_hicp | Q | 1988Q1 | 2026Q3 | 155 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.Q.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all ‖ deflator: oecd_natcpi | Q | 1968Q2 | 1987Q4 | 79 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI GBR.Q.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all ‖ deflator: ons_rpi_long | Q | 1968Q2 | 1987Q4 | 79 | 2015=100 |
| real_index_derived | DERIVED: UK House Price Index (HM Land Registry / ONS) | UK HPI full file: United Kingdom, Index (not seasonally adjusted) ‖ deflator: oecd_hicp | M | 1988M01 | 2026M09 | 465 | 2015=100 |
| real_index_derived | DERIVED: UK House Price Index (HM Land Registry / ONS) | UK HPI full file: United Kingdom, Index (not seasonally adjusted) ‖ deflator: oecd_natcpi | M | 1968M04 | 1987M12 | 237 | 2015=100 |
| real_index_derived | DERIVED: UK House Price Index (HM Land Registry / ONS) | UK HPI full file: United Kingdom, Index (not seasonally adjusted) ‖ deflator: ons_rpi_long | M | 1968M04 | 1987M12 | 237 | 2015=100 |
| deflator | OECD Prices database (DSD_PRICES), HICP methodology | OECD.SDD.TPS:DSD_PRICES@DF_PRICES_ALL GBR.M.HICP.CPI.IX._T.N._Z [oecd_hicp] | M | 1988M01 | 2026M10 | 466 | 2015=100 |
| deflator | OECD Prices database (DSD_PRICES), national CPI | OECD.SDD.TPS:DSD_PRICES@DF_PRICES_ALL GBR.M.N.CPI.IX._T.N._Z [oecd_natcpi] | M | 1955M01 | 2026M10 | 862 | 2015=100 |
| deflator | ONS Retail Prices Index: long run series 1800- (CDKO) | ONS CDKO (MM23), annual [ons_rpi_long] | A | 1800 | 2025 | 226 | 2015=100 |
| deflator | ONS Retail Prices Index: long run series 1800- (CDKO) | ONS CDKO (MM23), monthly [ons_rpi_long] | M | 1947M06 | 2026M10 | 953 | 2015=100 |

### CH — Switzerland (`CH_Switzerland.csv`)
- **House-price sources:**
  - OECD analytical (HPI and RHP) from 1970.
  - BIS SPP from 1970.
  - SNB data portal cube `plimoinchq`: privately owned apartments and single-family houses, by provider:
    - Wüest Partner asking prices from 1970Q1.
    - Wüest Partner, FPRE and IAZI transaction prices from 2000Q1 (IAZI from 1996Q4).
    - FSO transaction prices from 2017Q1.
  - OECD RHPI (multi-family and single-family), BIS detailed (FSO IMPI), Eurostat HPI (2025=100 base, from 2017).
- **Official real:** OECD RHP and BIS real, both from 1970.
- **Derived real:** Eurostat HICP (from 2005). OECD national CPI is used for 1970–2004.
- **Caveats:**
  - Wüest Partner AP series are **asking prices**, not transaction prices.
  - The SNB series are 2000Q1=100, except the FSO series (TP3), which is 2019Q4=100.
  - No derived real index is produced for the FSO series from 2017, because it has no 2015 observations to rebase on.

#### CH — Switzerland: series list

| series_type | source | series id | freq | first | last | n | base |
|---|---|---|---|---|---|---|---|
| nominal_index | BIS Detailed residential property prices (WS_DPP) | WS_DPP Q.CH.0.0.0.1.6.0 — Switzerland, whole country, quarterly, nominal, source: Swiss Federal Statistical Office IMPI | Q | 2017Q1 | 2026Q3 | 39 | 2019Q4=100 |
| nominal_index | BIS Selected residential property prices (WS_SPP) | WS_SPP Q.CH.N.628 — nominal | Q | 1970Q1 | 2026Q2 | 226 | 2010=100 |
| nominal_index | Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.TOTAL.I25_A_AVG.CH — all dwellings (new + existing) | A | 2017 | 2025 | 9 | 2025=100 (annual average) |
| nominal_index | Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.TOTAL.I25_Q.CH — all dwellings (new + existing) | Q | 2017Q1 | 2026Q2 | 38 | 2025=100 |
| nominal_index | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN CHE.A.HPI.IX — Nominal house price index | A | 1970 | 2025 | 56 | 2015=100 |
| nominal_index | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN CHE.Q.HPI.IX — Nominal house price index | Q | 1970Q1 | 2026Q2 | 226 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI CHE.A.RHPI.IX.N._Z._T.MULTI_F — RPPI nominal; vintage=all; dwellings=multi-family | A | 2000 | 2025 | 26 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI CHE.A.RHPI.IX.N._Z._T.SINGLE_F — RPPI nominal; vintage=all; dwellings=single-family | A | 2000 | 2025 | 26 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI CHE.Q.RHPI.IX.N._Z._T.MULTI_F — RPPI nominal; vintage=all; dwellings=multi-family | Q | 2000Q1 | 2026Q2 | 106 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI CHE.Q.RHPI.IX.N._Z._T.SINGLE_F — RPPI nominal; vintage=all; dwellings=single-family | Q | 2000Q1 | 2026Q2 | 106 | 2015=100 |
| nominal_index | Swiss National Bank data portal, cube plimoinchq (residential property prices) | plimoinchq EH.AP — single-family houses, Wüest Partner, asking price | Q | 1970Q1 | 2026Q3 | 227 | 2000Q1=100 |
| nominal_index | Swiss National Bank data portal, cube plimoinchq (residential property prices) | plimoinchq EH.TP — single-family houses, Wüest Partner, transaction price | Q | 2000Q1 | 2026Q3 | 107 | 2000Q1=100 |
| nominal_index | Swiss National Bank data portal, cube plimoinchq (residential property prices) | plimoinchq EH.TP1 — single-family houses, Fahrländer Partner (FPRE), transaction price | Q | 2000Q1 | 2026Q3 | 107 | 2000Q1=100 |
| nominal_index | Swiss National Bank data portal, cube plimoinchq (residential property prices) | plimoinchq EH.TP2 — single-family houses, IAZI, transaction price | Q | 1996Q4 | 2026Q3 | 120 | 2000Q1=100 |
| nominal_index | Swiss National Bank data portal, cube plimoinchq (residential property prices) | plimoinchq EH.TP3 — single-family houses, Swiss Federal Statistical Office, transaction price | Q | 2017Q1 | 2026Q3 | 39 | 2019Q4=100 |
| nominal_index | Swiss National Bank data portal, cube plimoinchq (residential property prices) | plimoinchq EW.AP — privately owned apartments, Wüest Partner, asking price | Q | 1970Q1 | 2026Q3 | 227 | 2000Q1=100 |
| nominal_index | Swiss National Bank data portal, cube plimoinchq (residential property prices) | plimoinchq EW.TP — privately owned apartments, Wüest Partner, transaction price | Q | 2000Q1 | 2026Q3 | 107 | 2000Q1=100 |
| nominal_index | Swiss National Bank data portal, cube plimoinchq (residential property prices) | plimoinchq EW.TP1 — privately owned apartments, Fahrländer Partner (FPRE), transaction price | Q | 2000Q1 | 2026Q3 | 107 | 2000Q1=100 |
| nominal_index | Swiss National Bank data portal, cube plimoinchq (residential property prices) | plimoinchq EW.TP2 — privately owned apartments, IAZI, transaction price | Q | 1996Q4 | 2026Q3 | 120 | 2000Q1=100 |
| nominal_index | Swiss National Bank data portal, cube plimoinchq (residential property prices) | plimoinchq EW.TP3 — privately owned apartments, Swiss Federal Statistical Office, transaction price | Q | 2017Q1 | 2026Q3 | 39 | 2019Q4=100 |
| real_index_official | BIS Selected residential property prices (WS_SPP) | WS_SPP Q.CH.R.628 — real (CPI-deflated by BIS) | Q | 1970Q1 | 2026Q2 | 226 | 2010=100 |
| real_index_official | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN CHE.A.RHP.IX — RHP, OECD real (private consumption deflator) | A | 1970 | 2025 | 56 | 2015=100 |
| real_index_official | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN CHE.Q.RHP.IX — RHP, OECD real (private consumption deflator) | Q | 1970Q1 | 2026Q2 | 226 | 2015=100 |
| real_index_derived | DERIVED: BIS Selected residential property prices (WS_SPP) | WS_SPP Q.CH.N.628 — nominal ‖ deflator: eurostat_hicp | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| real_index_derived | DERIVED: BIS Selected residential property prices (WS_SPP) | WS_SPP Q.CH.N.628 — nominal ‖ deflator: oecd_natcpi | Q | 1970Q1 | 2004Q4 | 140 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN CHE.A.HPI.IX — Nominal house price index ‖ deflator: eurostat_hicp | A | 2005 | 2025 | 21 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN CHE.A.HPI.IX — Nominal house price index ‖ deflator: oecd_natcpi | A | 1970 | 2004 | 35 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN CHE.Q.HPI.IX — Nominal house price index ‖ deflator: eurostat_hicp | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN CHE.Q.HPI.IX — Nominal house price index ‖ deflator: oecd_natcpi | Q | 1970Q1 | 2004Q4 | 140 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI CHE.A.RHPI.IX.N._Z._T.MULTI_F — RPPI nominal; vintage=all; dwellings=multi-family ‖ deflator: eurostat_hicp | A | 2005 | 2025 | 21 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI CHE.A.RHPI.IX.N._Z._T.MULTI_F — RPPI nominal; vintage=all; dwellings=multi-family ‖ deflator: oecd_natcpi | A | 2000 | 2004 | 5 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI CHE.A.RHPI.IX.N._Z._T.SINGLE_F — RPPI nominal; vintage=all; dwellings=single-family ‖ deflator: eurostat_hicp | A | 2005 | 2025 | 21 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI CHE.A.RHPI.IX.N._Z._T.SINGLE_F — RPPI nominal; vintage=all; dwellings=single-family ‖ deflator: oecd_natcpi | A | 2000 | 2004 | 5 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI CHE.Q.RHPI.IX.N._Z._T.MULTI_F — RPPI nominal; vintage=all; dwellings=multi-family ‖ deflator: eurostat_hicp | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI CHE.Q.RHPI.IX.N._Z._T.MULTI_F — RPPI nominal; vintage=all; dwellings=multi-family ‖ deflator: oecd_natcpi | Q | 2000Q1 | 2004Q4 | 20 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI CHE.Q.RHPI.IX.N._Z._T.SINGLE_F — RPPI nominal; vintage=all; dwellings=single-family ‖ deflator: eurostat_hicp | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI CHE.Q.RHPI.IX.N._Z._T.SINGLE_F — RPPI nominal; vintage=all; dwellings=single-family ‖ deflator: oecd_natcpi | Q | 2000Q1 | 2004Q4 | 20 | 2015=100 |
| real_index_derived | DERIVED: Swiss National Bank data portal, cube plimoinchq (residential property prices) | plimoinchq EH.AP — single-family houses, Wüest Partner, asking price ‖ deflator: eurostat_hicp | Q | 2005Q1 | 2026Q3 | 87 | 2015=100 |
| real_index_derived | DERIVED: Swiss National Bank data portal, cube plimoinchq (residential property prices) | plimoinchq EH.AP — single-family houses, Wüest Partner, asking price ‖ deflator: oecd_natcpi | Q | 1970Q1 | 2004Q4 | 140 | 2015=100 |
| real_index_derived | DERIVED: Swiss National Bank data portal, cube plimoinchq (residential property prices) | plimoinchq EH.TP — single-family houses, Wüest Partner, transaction price ‖ deflator: eurostat_hicp | Q | 2005Q1 | 2026Q3 | 87 | 2015=100 |
| real_index_derived | DERIVED: Swiss National Bank data portal, cube plimoinchq (residential property prices) | plimoinchq EH.TP — single-family houses, Wüest Partner, transaction price ‖ deflator: oecd_natcpi | Q | 2000Q1 | 2004Q4 | 20 | 2015=100 |
| real_index_derived | DERIVED: Swiss National Bank data portal, cube plimoinchq (residential property prices) | plimoinchq EH.TP1 — single-family houses, Fahrländer Partner (FPRE), transaction price ‖ deflator: eurostat_hicp | Q | 2005Q1 | 2026Q3 | 87 | 2015=100 |
| real_index_derived | DERIVED: Swiss National Bank data portal, cube plimoinchq (residential property prices) | plimoinchq EH.TP1 — single-family houses, Fahrländer Partner (FPRE), transaction price ‖ deflator: oecd_natcpi | Q | 2000Q1 | 2004Q4 | 20 | 2015=100 |
| real_index_derived | DERIVED: Swiss National Bank data portal, cube plimoinchq (residential property prices) | plimoinchq EH.TP2 — single-family houses, IAZI, transaction price ‖ deflator: eurostat_hicp | Q | 2005Q1 | 2026Q3 | 87 | 2015=100 |
| real_index_derived | DERIVED: Swiss National Bank data portal, cube plimoinchq (residential property prices) | plimoinchq EH.TP2 — single-family houses, IAZI, transaction price ‖ deflator: oecd_natcpi | Q | 1996Q4 | 2004Q4 | 33 | 2015=100 |
| real_index_derived | DERIVED: Swiss National Bank data portal, cube plimoinchq (residential property prices) | plimoinchq EW.AP — privately owned apartments, Wüest Partner, asking price ‖ deflator: eurostat_hicp | Q | 2005Q1 | 2026Q3 | 87 | 2015=100 |
| real_index_derived | DERIVED: Swiss National Bank data portal, cube plimoinchq (residential property prices) | plimoinchq EW.AP — privately owned apartments, Wüest Partner, asking price ‖ deflator: oecd_natcpi | Q | 1970Q1 | 2004Q4 | 140 | 2015=100 |
| real_index_derived | DERIVED: Swiss National Bank data portal, cube plimoinchq (residential property prices) | plimoinchq EW.TP — privately owned apartments, Wüest Partner, transaction price ‖ deflator: eurostat_hicp | Q | 2005Q1 | 2026Q3 | 87 | 2015=100 |
| real_index_derived | DERIVED: Swiss National Bank data portal, cube plimoinchq (residential property prices) | plimoinchq EW.TP — privately owned apartments, Wüest Partner, transaction price ‖ deflator: oecd_natcpi | Q | 2000Q1 | 2004Q4 | 20 | 2015=100 |
| real_index_derived | DERIVED: Swiss National Bank data portal, cube plimoinchq (residential property prices) | plimoinchq EW.TP1 — privately owned apartments, Fahrländer Partner (FPRE), transaction price ‖ deflator: eurostat_hicp | Q | 2005Q1 | 2026Q3 | 87 | 2015=100 |
| real_index_derived | DERIVED: Swiss National Bank data portal, cube plimoinchq (residential property prices) | plimoinchq EW.TP1 — privately owned apartments, Fahrländer Partner (FPRE), transaction price ‖ deflator: oecd_natcpi | Q | 2000Q1 | 2004Q4 | 20 | 2015=100 |
| real_index_derived | DERIVED: Swiss National Bank data portal, cube plimoinchq (residential property prices) | plimoinchq EW.TP2 — privately owned apartments, IAZI, transaction price ‖ deflator: eurostat_hicp | Q | 2005Q1 | 2026Q3 | 87 | 2015=100 |
| real_index_derived | DERIVED: Swiss National Bank data portal, cube plimoinchq (residential property prices) | plimoinchq EW.TP2 — privately owned apartments, IAZI, transaction price ‖ deflator: oecd_natcpi | Q | 1996Q4 | 2004Q4 | 33 | 2015=100 |
| deflator | Eurostat HICP monthly index (prc_hicp_minr, ECOICOP ver.2; earlier months from prc_hicp_midx) | prc_hicp_minr M.I15.TOTAL.CH [eurostat_hicp] | M | 2004M12 | 2026M10 | 263 | 2015=100 |
| deflator | OECD Prices database (DSD_PRICES), national CPI | OECD.SDD.TPS:DSD_PRICES@DF_PRICES_ALL CHE.M.N.CPI.IX._T.N._Z [oecd_natcpi] | M | 1955M01 | 2025M12 | 852 | 2015=100 |

### NO — Norway (`NO_Norway.csv`)
- **House-price sources:**
  - BIS detailed: Norges Bank HMFS composite HPI, **annual 1819–2025**, 1912=100.
  - OECD analytical (HPI and RHP) from 1970.
  - BIS SPP from 1970.
  - Statistics Norway SSB table 07221 (existing dwellings: total, detached, row houses, multi-dwelling), 1992Q1–2026Q3.
  - OECD RHPI, Eurostat HPI.
- **Official real:** OECD RHP and BIS real, both from 1970.
- **Derived real:** Eurostat HICP (from 1996). Earlier periods use Statistics Norway CPI monthly (table 14710, from 1920M03), Statistics Norway CPI historical annual (table 14711, 1865–2025) and Norges Bank HMFS CPI annual (1516–2017).
- **Caveats:**
  - The Norges Bank HMFS composite links several historical sources, and BIS describes it as break-adjusted around 1997.
  - The annual HMFS series can be deflated only with annual CPI series.

#### NO — Norway: series list

| series_type | source | series id | freq | first | last | n | base |
|---|---|---|---|---|---|---|---|
| nominal_index | BIS Detailed residential property prices (WS_DPP) | WS_DPP A.NO.0.1.0.0.0.0 — Norway, whole country, annual, nominal, source: Norges Bank HMFS composite HPI (break-adjusted 1997) | A | 1819 | 2025 | 207 | 1912=100 |
| nominal_index | BIS Selected residential property prices (WS_SPP) | WS_SPP Q.NO.N.628 — nominal | Q | 1970Q1 | 2026Q2 | 226 | 2010=100 |
| nominal_index | Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_EXST.I15_A_AVG.NO — existing dwellings | A | 2010 | 2025 | 16 | 2015=100 (annual average) |
| nominal_index | Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_NEW.I15_A_AVG.NO — new dwellings | A | 2010 | 2025 | 16 | 2015=100 (annual average) |
| nominal_index | Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.TOTAL.I15_A_AVG.NO — all dwellings (new + existing) | A | 2005 | 2025 | 21 | 2015=100 (annual average) |
| nominal_index | Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_EXST.I15_Q.NO — existing dwellings | Q | 2010Q1 | 2026Q2 | 66 | 2015=100 |
| nominal_index | Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_NEW.I15_Q.NO — new dwellings | Q | 2010Q1 | 2026Q2 | 66 | 2015=100 |
| nominal_index | Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.TOTAL.I15_Q.NO — all dwellings (new + existing) | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| nominal_index | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN NOR.A.HPI.IX — Nominal house price index | A | 1970 | 2025 | 56 | 2015=100 |
| nominal_index | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN NOR.Q.HPI.IX — Nominal house price index | Q | 1970Q1 | 2026Q3 | 227 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.A.RHPI.IX.N._Z.EXISTING.MULTI_F — RPPI nominal; vintage=existing; dwellings=multi-family | A | 1992 | 2025 | 34 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.A.RHPI.IX.N._Z.EXISTING.SINGLE_F — RPPI nominal; vintage=existing; dwellings=single-family | A | 1992 | 2025 | 34 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.A.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all | A | 1992 | 2025 | 34 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.A.RHPI.IX.N._Z.NEW.MULTI_F — RPPI nominal; vintage=new; dwellings=multi-family | A | 2011 | 2025 | 15 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.A.RHPI.IX.N._Z.NEW.SINGLE_F — RPPI nominal; vintage=new; dwellings=single-family | A | 1989 | 2025 | 37 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.A.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all | A | 2011 | 2025 | 15 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.A.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all | A | 2005 | 2025 | 21 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.Q.RHPI.IX.N._Z.EXISTING.MULTI_F — RPPI nominal; vintage=existing; dwellings=multi-family | Q | 1992Q1 | 2026Q3 | 139 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.Q.RHPI.IX.N._Z.EXISTING.SINGLE_F — RPPI nominal; vintage=existing; dwellings=single-family | Q | 1992Q1 | 2026Q3 | 139 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.Q.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all | Q | 1992Q1 | 2026Q3 | 139 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.Q.RHPI.IX.N._Z.NEW.MULTI_F — RPPI nominal; vintage=new; dwellings=multi-family | Q | 2011Q1 | 2026Q3 | 63 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.Q.RHPI.IX.N._Z.NEW.SINGLE_F — RPPI nominal; vintage=new; dwellings=single-family | Q | 1989Q1 | 2026Q3 | 151 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.Q.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all | Q | 2011Q1 | 2026Q3 | 63 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.Q.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| nominal_index | Statistics Norway (SSB) Statbank table 07221 | 07221 Region=TOTAL, Boligtype=00 (Total), ContentsCode=Boligindeks — price index for existing dwellings, not seasonally adjusted | Q | 1992Q1 | 2026Q3 | 139 | 2015=100 |
| nominal_index | Statistics Norway (SSB) Statbank table 07221 | 07221 Region=TOTAL, Boligtype=01 (Detached houses), ContentsCode=Boligindeks — price index for existing dwellings, not seasonally adjusted | Q | 1992Q1 | 2026Q3 | 139 | 2015=100 |
| nominal_index | Statistics Norway (SSB) Statbank table 07221 | 07221 Region=TOTAL, Boligtype=02 (Row houses), ContentsCode=Boligindeks — price index for existing dwellings, not seasonally adjusted | Q | 1992Q1 | 2026Q3 | 139 | 2015=100 |
| nominal_index | Statistics Norway (SSB) Statbank table 07221 | 07221 Region=TOTAL, Boligtype=03 (Multi-dwelling), ContentsCode=Boligindeks — price index for existing dwellings, not seasonally adjusted | Q | 1992Q1 | 2026Q3 | 139 | 2015=100 |
| real_index_official | BIS Selected residential property prices (WS_SPP) | WS_SPP Q.NO.R.628 — real (CPI-deflated by BIS) | Q | 1970Q1 | 2026Q2 | 226 | 2010=100 |
| real_index_official | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN NOR.A.RHP.IX — RHP, OECD real (private consumption deflator) | A | 1970 | 2025 | 56 | 2015=100 |
| real_index_official | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN NOR.Q.RHP.IX — RHP, OECD real (private consumption deflator) | Q | 1970Q1 | 2026Q3 | 227 | 2015=100 |
| real_index_derived | DERIVED: BIS Detailed residential property prices (WS_DPP) | WS_DPP A.NO.0.1.0.0.0.0 — Norway, whole country, annual, nominal, source: Norges Bank HMFS composite HPI (break-adjusted 1997) ‖ deflator: eurostat_hicp | A | 1996 | 2025 | 30 | 2015=100 |
| real_index_derived | DERIVED: BIS Detailed residential property prices (WS_DPP) | WS_DPP A.NO.0.1.0.0.0.0 — Norway, whole country, annual, nominal, source: Norges Bank HMFS composite HPI (break-adjusted 1997) ‖ deflator: nb_cpi_annual | A | 1819 | 1995 | 177 | 2015=100 |
| real_index_derived | DERIVED: BIS Detailed residential property prices (WS_DPP) | WS_DPP A.NO.0.1.0.0.0.0 — Norway, whole country, annual, nominal, source: Norges Bank HMFS composite HPI (break-adjusted 1997) ‖ deflator: ssb_cpi_hist_annual | A | 1865 | 1995 | 131 | 2015=100 |
| real_index_derived | DERIVED: BIS Detailed residential property prices (WS_DPP) | WS_DPP A.NO.0.1.0.0.0.0 — Norway, whole country, annual, nominal, source: Norges Bank HMFS composite HPI (break-adjusted 1997) ‖ deflator: ssb_cpi_monthly | A | 1921 | 1995 | 75 | 2015=100 |
| real_index_derived | DERIVED: BIS Selected residential property prices (WS_SPP) | WS_SPP Q.NO.N.628 — nominal ‖ deflator: eurostat_hicp | Q | 1996Q1 | 2026Q2 | 122 | 2015=100 |
| real_index_derived | DERIVED: BIS Selected residential property prices (WS_SPP) | WS_SPP Q.NO.N.628 — nominal ‖ deflator: ssb_cpi_monthly | Q | 1970Q1 | 1995Q4 | 104 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_EXST.I15_A_AVG.NO — existing dwellings ‖ deflator: eurostat_hicp | A | 2010 | 2025 | 16 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_NEW.I15_A_AVG.NO — new dwellings ‖ deflator: eurostat_hicp | A | 2010 | 2025 | 16 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.TOTAL.I15_A_AVG.NO — all dwellings (new + existing) ‖ deflator: eurostat_hicp | A | 2005 | 2025 | 21 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_EXST.I15_Q.NO — existing dwellings ‖ deflator: eurostat_hicp | Q | 2010Q1 | 2026Q2 | 66 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_NEW.I15_Q.NO — new dwellings ‖ deflator: eurostat_hicp | Q | 2010Q1 | 2026Q2 | 66 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.TOTAL.I15_Q.NO — all dwellings (new + existing) ‖ deflator: eurostat_hicp | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN NOR.A.HPI.IX — Nominal house price index ‖ deflator: eurostat_hicp | A | 1996 | 2025 | 30 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN NOR.A.HPI.IX — Nominal house price index ‖ deflator: nb_cpi_annual | A | 1970 | 1995 | 26 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN NOR.A.HPI.IX — Nominal house price index ‖ deflator: ssb_cpi_hist_annual | A | 1970 | 1995 | 26 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN NOR.A.HPI.IX — Nominal house price index ‖ deflator: ssb_cpi_monthly | A | 1970 | 1995 | 26 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN NOR.Q.HPI.IX — Nominal house price index ‖ deflator: eurostat_hicp | Q | 1996Q1 | 2026Q3 | 123 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN NOR.Q.HPI.IX — Nominal house price index ‖ deflator: ssb_cpi_monthly | Q | 1970Q1 | 1995Q4 | 104 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.A.RHPI.IX.N._Z.EXISTING.MULTI_F — RPPI nominal; vintage=existing; dwellings=multi-family ‖ deflator: eurostat_hicp | A | 1996 | 2025 | 30 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.A.RHPI.IX.N._Z.EXISTING.MULTI_F — RPPI nominal; vintage=existing; dwellings=multi-family ‖ deflator: nb_cpi_annual | A | 1992 | 1995 | 4 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.A.RHPI.IX.N._Z.EXISTING.MULTI_F — RPPI nominal; vintage=existing; dwellings=multi-family ‖ deflator: ssb_cpi_hist_annual | A | 1992 | 1995 | 4 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.A.RHPI.IX.N._Z.EXISTING.MULTI_F — RPPI nominal; vintage=existing; dwellings=multi-family ‖ deflator: ssb_cpi_monthly | A | 1992 | 1995 | 4 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.A.RHPI.IX.N._Z.EXISTING.SINGLE_F — RPPI nominal; vintage=existing; dwellings=single-family ‖ deflator: eurostat_hicp | A | 1996 | 2025 | 30 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.A.RHPI.IX.N._Z.EXISTING.SINGLE_F — RPPI nominal; vintage=existing; dwellings=single-family ‖ deflator: nb_cpi_annual | A | 1992 | 1995 | 4 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.A.RHPI.IX.N._Z.EXISTING.SINGLE_F — RPPI nominal; vintage=existing; dwellings=single-family ‖ deflator: ssb_cpi_hist_annual | A | 1992 | 1995 | 4 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.A.RHPI.IX.N._Z.EXISTING.SINGLE_F — RPPI nominal; vintage=existing; dwellings=single-family ‖ deflator: ssb_cpi_monthly | A | 1992 | 1995 | 4 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.A.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all ‖ deflator: eurostat_hicp | A | 1996 | 2025 | 30 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.A.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all ‖ deflator: nb_cpi_annual | A | 1992 | 1995 | 4 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.A.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all ‖ deflator: ssb_cpi_hist_annual | A | 1992 | 1995 | 4 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.A.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all ‖ deflator: ssb_cpi_monthly | A | 1992 | 1995 | 4 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.A.RHPI.IX.N._Z.NEW.MULTI_F — RPPI nominal; vintage=new; dwellings=multi-family ‖ deflator: eurostat_hicp | A | 2011 | 2025 | 15 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.A.RHPI.IX.N._Z.NEW.SINGLE_F — RPPI nominal; vintage=new; dwellings=single-family ‖ deflator: eurostat_hicp | A | 1996 | 2025 | 30 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.A.RHPI.IX.N._Z.NEW.SINGLE_F — RPPI nominal; vintage=new; dwellings=single-family ‖ deflator: nb_cpi_annual | A | 1989 | 1995 | 7 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.A.RHPI.IX.N._Z.NEW.SINGLE_F — RPPI nominal; vintage=new; dwellings=single-family ‖ deflator: ssb_cpi_hist_annual | A | 1989 | 1995 | 7 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.A.RHPI.IX.N._Z.NEW.SINGLE_F — RPPI nominal; vintage=new; dwellings=single-family ‖ deflator: ssb_cpi_monthly | A | 1989 | 1995 | 7 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.A.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all ‖ deflator: eurostat_hicp | A | 2011 | 2025 | 15 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.A.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all ‖ deflator: eurostat_hicp | A | 2005 | 2025 | 21 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.Q.RHPI.IX.N._Z.EXISTING.MULTI_F — RPPI nominal; vintage=existing; dwellings=multi-family ‖ deflator: eurostat_hicp | Q | 1996Q1 | 2026Q3 | 123 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.Q.RHPI.IX.N._Z.EXISTING.MULTI_F — RPPI nominal; vintage=existing; dwellings=multi-family ‖ deflator: ssb_cpi_monthly | Q | 1992Q1 | 1995Q4 | 16 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.Q.RHPI.IX.N._Z.EXISTING.SINGLE_F — RPPI nominal; vintage=existing; dwellings=single-family ‖ deflator: eurostat_hicp | Q | 1996Q1 | 2026Q3 | 123 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.Q.RHPI.IX.N._Z.EXISTING.SINGLE_F — RPPI nominal; vintage=existing; dwellings=single-family ‖ deflator: ssb_cpi_monthly | Q | 1992Q1 | 1995Q4 | 16 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.Q.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all ‖ deflator: eurostat_hicp | Q | 1996Q1 | 2026Q3 | 123 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.Q.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all ‖ deflator: ssb_cpi_monthly | Q | 1992Q1 | 1995Q4 | 16 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.Q.RHPI.IX.N._Z.NEW.MULTI_F — RPPI nominal; vintage=new; dwellings=multi-family ‖ deflator: eurostat_hicp | Q | 2011Q1 | 2026Q3 | 63 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.Q.RHPI.IX.N._Z.NEW.SINGLE_F — RPPI nominal; vintage=new; dwellings=single-family ‖ deflator: eurostat_hicp | Q | 1996Q1 | 2026Q3 | 123 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.Q.RHPI.IX.N._Z.NEW.SINGLE_F — RPPI nominal; vintage=new; dwellings=single-family ‖ deflator: ssb_cpi_monthly | Q | 1989Q1 | 1995Q4 | 28 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.Q.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all ‖ deflator: eurostat_hicp | Q | 2011Q1 | 2026Q3 | 63 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI NOR.Q.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all ‖ deflator: eurostat_hicp | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| real_index_derived | DERIVED: Statistics Norway (SSB) Statbank table 07221 | 07221 Region=TOTAL, Boligtype=00 (Total), ContentsCode=Boligindeks — price index for existing dwellings, not seasonally adjusted ‖ deflator: eurostat_hicp | Q | 1996Q1 | 2026Q3 | 123 | 2015=100 |
| real_index_derived | DERIVED: Statistics Norway (SSB) Statbank table 07221 | 07221 Region=TOTAL, Boligtype=00 (Total), ContentsCode=Boligindeks — price index for existing dwellings, not seasonally adjusted ‖ deflator: ssb_cpi_monthly | Q | 1992Q1 | 1995Q4 | 16 | 2015=100 |
| real_index_derived | DERIVED: Statistics Norway (SSB) Statbank table 07221 | 07221 Region=TOTAL, Boligtype=01 (Detached houses), ContentsCode=Boligindeks — price index for existing dwellings, not seasonally adjusted ‖ deflator: eurostat_hicp | Q | 1996Q1 | 2026Q3 | 123 | 2015=100 |
| real_index_derived | DERIVED: Statistics Norway (SSB) Statbank table 07221 | 07221 Region=TOTAL, Boligtype=01 (Detached houses), ContentsCode=Boligindeks — price index for existing dwellings, not seasonally adjusted ‖ deflator: ssb_cpi_monthly | Q | 1992Q1 | 1995Q4 | 16 | 2015=100 |
| real_index_derived | DERIVED: Statistics Norway (SSB) Statbank table 07221 | 07221 Region=TOTAL, Boligtype=02 (Row houses), ContentsCode=Boligindeks — price index for existing dwellings, not seasonally adjusted ‖ deflator: eurostat_hicp | Q | 1996Q1 | 2026Q3 | 123 | 2015=100 |
| real_index_derived | DERIVED: Statistics Norway (SSB) Statbank table 07221 | 07221 Region=TOTAL, Boligtype=02 (Row houses), ContentsCode=Boligindeks — price index for existing dwellings, not seasonally adjusted ‖ deflator: ssb_cpi_monthly | Q | 1992Q1 | 1995Q4 | 16 | 2015=100 |
| real_index_derived | DERIVED: Statistics Norway (SSB) Statbank table 07221 | 07221 Region=TOTAL, Boligtype=03 (Multi-dwelling), ContentsCode=Boligindeks — price index for existing dwellings, not seasonally adjusted ‖ deflator: eurostat_hicp | Q | 1996Q1 | 2026Q3 | 123 | 2015=100 |
| real_index_derived | DERIVED: Statistics Norway (SSB) Statbank table 07221 | 07221 Region=TOTAL, Boligtype=03 (Multi-dwelling), ContentsCode=Boligindeks — price index for existing dwellings, not seasonally adjusted ‖ deflator: ssb_cpi_monthly | Q | 1992Q1 | 1995Q4 | 16 | 2015=100 |
| deflator | Eurostat HICP monthly index (prc_hicp_minr, ECOICOP ver.2; earlier months from prc_hicp_midx) | prc_hicp_minr M.I15.TOTAL.NO + prc_hicp_midx M.I15.CP00.NO [eurostat_hicp] | M | 1996M01 | 2026M10 | 370 | 2015=100 |
| deflator | Norges Bank Historical Monetary and Financial Statistics (HMFS), CPI annual | HMFS CPI workbook p1_c3_table_14, CPI column (2015=100) [nb_cpi_annual] | A | 1516 | 2017 | 502 | 2015=100 |
| deflator | Statistics Norway table 14710, CPI monthly | 14710 KpiIndMnd (2025=100), rebased 2015=100 [ssb_cpi_monthly] | M | 1920M03 | 2026M10 | 1280 | 2015=100 |
| deflator | Statistics Norway table 14711, CPI historical series (annual) | 14711 KpiAar (2025=100), rebased 2015=100 [ssb_cpi_hist_annual] | A | 1865 | 2025 | 161 | 2015=100 |

### IS — Iceland (`IS_Iceland.csv`)
- **House-price sources:**
  - BIS SPP (nominal and real) from 1981.
  - Statistics Iceland VIS01106, monthly from 2000M03: whole country, capital-area multi-flat and capital-area single-flat (March 2000=100).
  - BIS detailed (Statistics Iceland).
  - OECD analytical and OECD RHPI (from 2000).
  - Eurostat HPI.
- **Official real:** OECD RHP and BIS real, both from 1981.
- **Derived real:** Eurostat HICP. OECD national CPI is used for 1981–1995.
- **Caveats:**
  - Two of the VIS01106 series cover only the capital area.
  - No derived real index is produced for Eurostat's Iceland existing-dwellings index, which starts in 2016 and has no 2015 observations.

#### IS — Iceland: series list

| series_type | source | series id | freq | first | last | n | base |
|---|---|---|---|---|---|---|---|
| nominal_index | BIS Detailed residential property prices (WS_DPP) | WS_DPP M.IS.0.1.0.1.1.0 — Iceland, whole country, monthly, nominal, source: Statistics Iceland (per square metre index) | M | 2000M03 | 2026M10 | 320 | March 2000=100 |
| nominal_index | BIS Selected residential property prices (WS_SPP) | WS_SPP Q.IS.N.628 — nominal | Q | 1981Q1 | 2026Q2 | 182 | 2010=100 |
| nominal_index | Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_EXST.I15_A_AVG.IS — existing dwellings | A | 2016 | 2025 | 10 | 2015=100 (annual average) |
| nominal_index | Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.TOTAL.I15_A_AVG.IS — all dwellings (new + existing) | A | 2005 | 2025 | 21 | 2015=100 (annual average) |
| nominal_index | Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_EXST.I15_Q.IS — existing dwellings | Q | 2016Q1 | 2025Q4 | 40 | 2015=100 |
| nominal_index | Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.TOTAL.I15_Q.IS — all dwellings (new + existing) | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| nominal_index | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN ISL.A.HPI.IX — Nominal house price index | A | 2001 | 2025 | 25 | 2015=100 |
| nominal_index | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN ISL.Q.HPI.IX — Nominal house price index | Q | 2000Q2 | 2026Q3 | 106 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI ISL.A.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all | A | 2010 | 2020 | 11 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI ISL.A.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all | A | 2001 | 2025 | 25 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI ISL.M.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all | M | 2000M03 | 2026M11 | 321 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI ISL.Q.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all | Q | 2010Q1 | 2020Q4 | 44 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI ISL.Q.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all | Q | 2000Q2 | 2026Q3 | 106 | 2015=100 |
| nominal_index | Statistics Iceland table VIS01106 (Residential property market price index) | VIS01106 — capital area, multi-flat houses | M | 2000M03 | 2026M11 | 321 | March 2000=100 |
| nominal_index | Statistics Iceland table VIS01106 (Residential property market price index) | VIS01106 — capital area, single-flat houses | M | 2000M03 | 2026M11 | 321 | March 2000=100 |
| nominal_index | Statistics Iceland table VIS01106 (Residential property market price index) | VIS01106 — whole country | M | 2000M03 | 2026M11 | 321 | March 2000=100 |
| real_index_official | BIS Selected residential property prices (WS_SPP) | WS_SPP Q.IS.R.628 — real (CPI-deflated by BIS) | Q | 1981Q1 | 2026Q2 | 182 | 2010=100 |
| real_index_official | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN ISL.A.RHP.IX — RHP, OECD real (private consumption deflator) | A | 2001 | 2025 | 25 | 2015=100 |
| real_index_official | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN ISL.Q.RHP.IX — RHP, OECD real (private consumption deflator) | Q | 2000Q2 | 2026Q3 | 106 | 2015=100 |
| real_index_derived | DERIVED: BIS Detailed residential property prices (WS_DPP) | WS_DPP M.IS.0.1.0.1.1.0 — Iceland, whole country, monthly, nominal, source: Statistics Iceland (per square metre index) ‖ deflator: eurostat_hicp | M | 2000M03 | 2026M10 | 320 | 2015=100 |
| real_index_derived | DERIVED: BIS Selected residential property prices (WS_SPP) | WS_SPP Q.IS.N.628 — nominal ‖ deflator: eurostat_hicp | Q | 1996Q1 | 2026Q2 | 122 | 2015=100 |
| real_index_derived | DERIVED: BIS Selected residential property prices (WS_SPP) | WS_SPP Q.IS.N.628 — nominal ‖ deflator: oecd_natcpi | Q | 1981Q1 | 1995Q4 | 60 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.TOTAL.I15_A_AVG.IS — all dwellings (new + existing) ‖ deflator: eurostat_hicp | A | 2005 | 2025 | 21 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.TOTAL.I15_Q.IS — all dwellings (new + existing) ‖ deflator: eurostat_hicp | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN ISL.A.HPI.IX — Nominal house price index ‖ deflator: eurostat_hicp | A | 2001 | 2025 | 25 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN ISL.Q.HPI.IX — Nominal house price index ‖ deflator: eurostat_hicp | Q | 2000Q2 | 2026Q3 | 106 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI ISL.A.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all ‖ deflator: eurostat_hicp | A | 2010 | 2020 | 11 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI ISL.A.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all ‖ deflator: eurostat_hicp | A | 2001 | 2025 | 25 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI ISL.M.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all ‖ deflator: eurostat_hicp | M | 2000M03 | 2026M10 | 320 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI ISL.Q.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all ‖ deflator: eurostat_hicp | Q | 2010Q1 | 2020Q4 | 44 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI ISL.Q.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all ‖ deflator: eurostat_hicp | Q | 2000Q2 | 2026Q3 | 106 | 2015=100 |
| real_index_derived | DERIVED: Statistics Iceland table VIS01106 (Residential property market price index) | VIS01106 — capital area, multi-flat houses ‖ deflator: eurostat_hicp | M | 2000M03 | 2026M10 | 320 | 2015=100 |
| real_index_derived | DERIVED: Statistics Iceland table VIS01106 (Residential property market price index) | VIS01106 — capital area, single-flat houses ‖ deflator: eurostat_hicp | M | 2000M03 | 2026M10 | 320 | 2015=100 |
| real_index_derived | DERIVED: Statistics Iceland table VIS01106 (Residential property market price index) | VIS01106 — whole country ‖ deflator: eurostat_hicp | M | 2000M03 | 2026M10 | 320 | 2015=100 |
| deflator | Eurostat HICP monthly index (prc_hicp_minr, ECOICOP ver.2; earlier months from prc_hicp_midx) | prc_hicp_minr M.I15.TOTAL.IS + prc_hicp_midx M.I15.CP00.IS [eurostat_hicp] | M | 1996M01 | 2026M10 | 370 | 2015=100 |
| deflator | OECD Prices database (DSD_PRICES), national CPI | OECD.SDD.TPS:DSD_PRICES@DF_PRICES_ALL ISL.M.N.CPI.IX._T.N._Z [oecd_natcpi] | M | 1955M01 | 2025M12 | 852 | 2015=100 |

### TR — Türkiye (`TR_Turkiye.csv`)
- **House-price sources:**
  - BIS detailed, monthly 2010M01–2026M10: CBRT Residential Property Price Index (KFE), 2023=100.
  - OECD RHPI (monthly, quarterly and annual; total, new, existing).
  - Eurostat HPI.
  - OECD analytical (HPI and RHP) and BIS SPP, quarterly.
- **Official real:** OECD RHP and BIS real.
- **Derived real:** Eurostat HICP.
- **Caveats:**
  - The CBRT EVDS API needs a registered API key, so the CBRT index was taken via BIS instead.
  - With very high inflation, the real index is sensitive to the choice of deflator.
  - All series start in 2010.

#### TR — Türkiye: series list

| series_type | source | series id | freq | first | last | n | base |
|---|---|---|---|---|---|---|---|
| nominal_index | BIS Detailed residential property prices (WS_DPP) | WS_DPP M.TR.0.1.0.0.6.0 — Türkiye, whole country, all dwellings, monthly, nominal, source: CBRT Residential Property Price Index (KFE) | M | 2010M01 | 2026M10 | 202 | 2023=100 |
| nominal_index | BIS Selected residential property prices (WS_SPP) | WS_SPP Q.TR.N.628 — nominal | Q | 2010Q1 | 2026Q2 | 66 | 2010=100 |
| nominal_index | Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_EXST.I15_A_AVG.TR — existing dwellings | A | 2010 | 2024 | 15 | 2015=100 (annual average) |
| nominal_index | Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_NEW.I15_A_AVG.TR — new dwellings | A | 2010 | 2024 | 15 | 2015=100 (annual average) |
| nominal_index | Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.TOTAL.I15_A_AVG.TR — all dwellings (new + existing) | A | 2010 | 2024 | 15 | 2015=100 (annual average) |
| nominal_index | Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_EXST.I15_Q.TR — existing dwellings | Q | 2010Q1 | 2024Q4 | 60 | 2015=100 |
| nominal_index | Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_NEW.I15_Q.TR — new dwellings | Q | 2010Q1 | 2024Q4 | 60 | 2015=100 |
| nominal_index | Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.TOTAL.I15_Q.TR — all dwellings (new + existing) | Q | 2010Q1 | 2024Q4 | 60 | 2015=100 |
| nominal_index | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN TUR.A.HPI.IX — Nominal house price index | A | 2010 | 2025 | 16 | 2015=100 |
| nominal_index | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN TUR.Q.HPI.IX — Nominal house price index | Q | 2010Q1 | 2026Q2 | 66 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI TUR.A.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all | A | 2010 | 2025 | 16 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI TUR.A.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all | A | 2010 | 2025 | 16 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI TUR.A.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all | A | 2010 | 2025 | 16 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI TUR.M.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all | M | 2010M01 | 2026M06 | 198 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI TUR.M.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all | M | 2010M01 | 2026M06 | 198 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI TUR.M.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all | M | 2010M01 | 2026M06 | 198 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI TUR.Q.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all | Q | 2010Q1 | 2026Q2 | 66 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI TUR.Q.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all | Q | 2010Q1 | 2026Q2 | 66 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI TUR.Q.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all | Q | 2010Q1 | 2026Q2 | 66 | 2015=100 |
| real_index_official | BIS Selected residential property prices (WS_SPP) | WS_SPP Q.TR.R.628 — real (CPI-deflated by BIS) | Q | 2010Q1 | 2026Q2 | 66 | 2010=100 |
| real_index_official | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN TUR.A.RHP.IX — RHP, OECD real (private consumption deflator) | A | 2010 | 2025 | 16 | 2015=100 |
| real_index_official | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN TUR.Q.RHP.IX — RHP, OECD real (private consumption deflator) | Q | 2010Q1 | 2026Q2 | 66 | 2015=100 |
| real_index_derived | DERIVED: BIS Detailed residential property prices (WS_DPP) | WS_DPP M.TR.0.1.0.0.6.0 — Türkiye, whole country, all dwellings, monthly, nominal, source: CBRT Residential Property Price Index (KFE) ‖ deflator: eurostat_hicp | M | 2010M01 | 2026M10 | 202 | 2015=100 |
| real_index_derived | DERIVED: BIS Selected residential property prices (WS_SPP) | WS_SPP Q.TR.N.628 — nominal ‖ deflator: eurostat_hicp | Q | 2010Q1 | 2026Q2 | 66 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_EXST.I15_A_AVG.TR — existing dwellings ‖ deflator: eurostat_hicp | A | 2010 | 2024 | 15 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.DW_NEW.I15_A_AVG.TR — new dwellings ‖ deflator: eurostat_hicp | A | 2010 | 2024 | 15 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_a (House Price Index) | prc_hpi_a: A.TOTAL.I15_A_AVG.TR — all dwellings (new + existing) ‖ deflator: eurostat_hicp | A | 2010 | 2024 | 15 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_EXST.I15_Q.TR — existing dwellings ‖ deflator: eurostat_hicp | Q | 2010Q1 | 2024Q4 | 60 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.DW_NEW.I15_Q.TR — new dwellings ‖ deflator: eurostat_hicp | Q | 2010Q1 | 2024Q4 | 60 | 2015=100 |
| real_index_derived | DERIVED: Eurostat prc_hpi_q (House Price Index) | prc_hpi_q: Q.TOTAL.I15_Q.TR — all dwellings (new + existing) ‖ deflator: eurostat_hicp | Q | 2010Q1 | 2024Q4 | 60 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN TUR.A.HPI.IX — Nominal house price index ‖ deflator: eurostat_hicp | A | 2010 | 2025 | 16 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN TUR.Q.HPI.IX — Nominal house price index ‖ deflator: eurostat_hicp | Q | 2010Q1 | 2026Q2 | 66 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI TUR.A.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all ‖ deflator: eurostat_hicp | A | 2010 | 2025 | 16 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI TUR.A.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all ‖ deflator: eurostat_hicp | A | 2010 | 2025 | 16 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI TUR.A.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all ‖ deflator: eurostat_hicp | A | 2010 | 2025 | 16 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI TUR.M.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all ‖ deflator: eurostat_hicp | M | 2010M01 | 2026M06 | 198 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI TUR.M.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all ‖ deflator: eurostat_hicp | M | 2010M01 | 2026M06 | 198 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI TUR.M.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all ‖ deflator: eurostat_hicp | M | 2010M01 | 2026M06 | 198 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI TUR.Q.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all ‖ deflator: eurostat_hicp | Q | 2010Q1 | 2026Q2 | 66 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI TUR.Q.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all ‖ deflator: eurostat_hicp | Q | 2010Q1 | 2026Q2 | 66 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI TUR.Q.RHPI.IX.N._Z._T._T — RPPI nominal; vintage=all; dwellings=all ‖ deflator: eurostat_hicp | Q | 2010Q1 | 2026Q2 | 66 | 2015=100 |
| deflator | Eurostat HICP monthly index (prc_hicp_minr, ECOICOP ver.2; earlier months from prc_hicp_midx) | prc_hicp_minr M.I15.TOTAL.TR [eurostat_hicp] | M | 1996M01 | 2026M10 | 370 | 2015=100 |

### RS — Serbia (`RS_Serbia.csv`)
- **House-price sources:** BIS SPP only (nominal and real), quarterly 2000Q1–2026Q2.
- **Derived real:** Eurostat HICP (from 2006Q1).
- **Caveats:** Eurostat HPI does not cover Serbia. The IMF CPI starts in 2007, which is later than the Eurostat HICP, so it adds nothing.

#### RS — Serbia: series list

| series_type | source | series id | freq | first | last | n | base |
|---|---|---|---|---|---|---|---|
| nominal_index | BIS Selected residential property prices (WS_SPP) | WS_SPP Q.RS.N.628 — nominal | Q | 2000Q1 | 2026Q2 | 106 | 2010=100 |
| real_index_official | BIS Selected residential property prices (WS_SPP) | WS_SPP Q.RS.R.628 — real (CPI-deflated by BIS) | Q | 2000Q1 | 2026Q2 | 106 | 2010=100 |
| real_index_derived | DERIVED: BIS Selected residential property prices (WS_SPP) | WS_SPP Q.RS.N.628 — nominal ‖ deflator: eurostat_hicp | Q | 2006Q1 | 2026Q2 | 82 | 2015=100 |
| deflator | Eurostat HICP monthly index (prc_hicp_minr, ECOICOP ver.2; earlier months from prc_hicp_midx) | prc_hicp_minr M.I15.TOTAL.RS [eurostat_hicp] | M | 2005M12 | 2026M10 | 251 | 2015=100 |

### MK — North Macedonia (`MK_North_Macedonia.csv`)
- **House-price sources:** BIS SPP only (nominal and real), quarterly 2000Q1–2026Q2.
- **Derived real:** Eurostat HICP (from 2005Q1). IMF CPI is used for 2002Q1–2004Q4.
- **Caveats:** no national index was found. The derived series starts in 2002Q1.

#### MK — North Macedonia: series list

| series_type | source | series id | freq | first | last | n | base |
|---|---|---|---|---|---|---|---|
| nominal_index | BIS Selected residential property prices (WS_SPP) | WS_SPP Q.MK.N.628 — nominal | Q | 2000Q1 | 2026Q2 | 106 | 2010=100 |
| real_index_official | BIS Selected residential property prices (WS_SPP) | WS_SPP Q.MK.R.628 — real (CPI-deflated by BIS) | Q | 2000Q1 | 2026Q2 | 106 | 2010=100 |
| real_index_derived | DERIVED: BIS Selected residential property prices (WS_SPP) | WS_SPP Q.MK.N.628 — nominal ‖ deflator: eurostat_hicp | Q | 2005Q1 | 2026Q2 | 86 | 2015=100 |
| real_index_derived | DERIVED: BIS Selected residential property prices (WS_SPP) | WS_SPP Q.MK.N.628 — nominal ‖ deflator: imf_cpi | Q | 2002Q1 | 2004Q4 | 12 | 2015=100 |
| deflator | Eurostat HICP monthly index (prc_hicp_minr, ECOICOP ver.2; earlier months from prc_hicp_midx) | prc_hicp_minr M.I15.TOTAL.MK [eurostat_hicp] | M | 2004M12 | 2026M10 | 263 | 2015=100 |
| deflator | IMF Consumer Price Index (CPI) dataset | IMF.STA:CPI MKD.CPI._T.IX.M [imf_cpi] | M | 2002M01 | 2026M08 | 296 | 2015=100 |

### RU — Russia (`RU_Russia.csv`)
- **House-price sources:** OECD analytical (HPI and RHP, from 2001), OECD RHPI (existing dwellings), BIS SPP (nominal and real).
- **Official real:** OECD RHP and BIS real.
- **Derived real:** IMF CPI (monthly, quarterly and annual).
- **Caveats:**
  - For RU, the BIS SPP nominal index and the OECD analytical nominal index diverge strongly after about 2015. Rebased to 2015=100, in 2025Q1 BIS is about 220 and OECD about 379. The BIS real series matches our derived real series from the BIS nominal index (IMF CPI). The gap therefore comes from different underlying nominal series, not from the deflator. Check which nominal series you want before comparing.
  - Data for RU may be incomplete or revised after 2022.

#### RU — Russia: series list

| series_type | source | series id | freq | first | last | n | base |
|---|---|---|---|---|---|---|---|
| nominal_index | BIS Selected residential property prices (WS_SPP) | WS_SPP Q.RU.N.628 — nominal | Q | 2001Q1 | 2026Q2 | 102 | 2010=100 |
| nominal_index | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN RUS.A.HPI.IX — Nominal house price index | A | 2001 | 2025 | 25 | 2015=100 |
| nominal_index | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN RUS.Q.HPI.IX — Nominal house price index | Q | 2001Q1 | 2026Q1 | 101 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI RUS.A.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all | A | 2001 | 2025 | 25 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI RUS.A.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all | A | 2001 | 2025 | 25 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI RUS.Q.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all | Q | 2001Q1 | 2026Q1 | 101 | 2015=100 |
| nominal_index | OECD Housing prices database (DSD_RHPI) | OECD-RHPI RUS.Q.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all | Q | 2001Q1 | 2026Q1 | 101 | 2015=100 |
| real_index_official | BIS Selected residential property prices (WS_SPP) | WS_SPP Q.RU.R.628 — real (CPI-deflated by BIS) | Q | 2001Q1 | 2026Q2 | 102 | 2010=100 |
| real_index_official | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN RUS.A.RHP.IX — RHP, OECD real (private consumption deflator) | A | 2001 | 2025 | 25 | 2015=100 |
| real_index_official | OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN RUS.Q.RHP.IX — RHP, OECD real (private consumption deflator) | Q | 2001Q1 | 2026Q1 | 101 | 2015=100 |
| real_index_derived | DERIVED: BIS Selected residential property prices (WS_SPP) | WS_SPP Q.RU.N.628 — nominal ‖ deflator: imf_cpi | Q | 2001Q1 | 2026Q2 | 102 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN RUS.A.HPI.IX — Nominal house price index ‖ deflator: imf_cpi | A | 2001 | 2025 | 25 | 2015=100 |
| real_index_derived | DERIVED: OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES) | OECD-AN RUS.Q.HPI.IX — Nominal house price index ‖ deflator: imf_cpi | Q | 2001Q1 | 2026Q1 | 101 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI RUS.A.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all ‖ deflator: imf_cpi | A | 2001 | 2025 | 25 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI RUS.A.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all ‖ deflator: imf_cpi | A | 2001 | 2025 | 25 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI RUS.Q.RHPI.IX.N._Z.EXISTING._T — RPPI nominal; vintage=existing; dwellings=all ‖ deflator: imf_cpi | Q | 2001Q1 | 2026Q1 | 101 | 2015=100 |
| real_index_derived | DERIVED: OECD Housing prices database (DSD_RHPI) | OECD-RHPI RUS.Q.RHPI.IX.N._Z.NEW._T — RPPI nominal; vintage=new; dwellings=all ‖ deflator: imf_cpi | Q | 2001Q1 | 2026Q1 | 101 | 2015=100 |
| deflator | IMF Consumer Price Index (CPI) dataset | IMF.STA:CPI RUS.CPI._T.IX.A [imf_cpi] | A | 1992 | 2025 | 34 | 2015=100 |
| deflator | IMF Consumer Price Index (CPI) dataset | IMF.STA:CPI RUS.CPI._T.IX.M [imf_cpi] | M | 1992M01 | 2026M09 | 417 | 2015=100 |
| deflator | IMF Consumer Price Index (CPI) dataset | IMF.STA:CPI RUS.CPI._T.IX.Q [imf_cpi] | Q | 1992Q1 | 2026Q3 | 139 | 2015=100 |

## Countries without data

- **AL, ME, BA, MD, UA, GE:** no residential house-price index was found in Eurostat HPI, OECD, BIS SPP or BIS DPP. These countries have CPI data only (IMF), so no country file was created.
- **Bulgaria:** joined the euro in 2026 and is covered by the eurozone agent.

## Sources that failed or were not used

- Romania INS TEMPO: HTTP 500.
- Halifax house price index: no public downloadable file found (the CaCHE mirror returned HTTP 500).
- Türkiye CBRT EVDS: requires an API key. The CBRT KFE index was obtained through BIS DPP instead.
- Valueguard HOX (Sweden): not openly downloadable. The SCB index was used instead.
- Wüest Partner / FPRE (Switzerland): obtained through the SNB data portal cube `plimoinchq`.


## Raw downloads

`raw/`:
- Eurostat: `eurostat_prc_hpi_q.csv`, `eurostat_prc_hpi_a.csv`, `eurostat_prc_hpi_hsnq.csv`, `eurostat_prc_hicp_midx_non_euro.csv` (old HICP), `eurostat_prc_hicp_minr_non_euro.csv` (new HICP).
- OECD: `oecd_house_prices_all.csv` (analytical house prices), `oecd_rhpi_all.csv` (housing prices database), `oecd_cpi_non_euro.csv`, `oecd_dsd_house_prices.xml`.
- BIS: `bis_spp.zip`, `WS_SPP_csv_flat.csv`, `WS_DPP_csv_flat.csv`.
- IMF: `imf_cpi_non_euro.csv`.

`raw/national/`:
- UK: `uk_hpi_full_file_2026-09.csv`, `nationwide_monthly.xlsx`, `nationwide_quarterly.xlsx`, `nationwide_uk_house_price_since_1952.xlsx`, `nationwide_uk_house_prices_adjusted_for_inflation.xlsx`, `ons_D7BT.csv`, `ons_L522.csv`, `ons_CDKO_long_run_price_index.csv`.
- Norway: `norges_bank_hmfs_houseprice_1819_2023.xlsx`, `norges_bank_hmfs_cpi.xlsx`, `ssb_07221.json`, `ssb_14710_cpi_monthly.json`, `ssb_14711_cpi_historical_annual.json`.
- Hungary: `mnb_house_price_index_2026Q3.xlsx`.
- Switzerland: `snb_plimoinchq.csv`.
- Sweden: `scb_FastpiPSRegKv_sweden.json`.
- Denmark: `dst_EJ56_price_index.csv`.
- Iceland: `statistics_iceland_VIS01106_residential_property_price_index.csv`.
- Czechia: `czso_CEN0401_house_price_indices.csv`.
- Poland: `nbp_ceny_mieszkan.xlsx`.

`scripts/`: `common.py`, `build_house_prices.py`, `deflators.py`, `derived.py`, `assemble.py`.
