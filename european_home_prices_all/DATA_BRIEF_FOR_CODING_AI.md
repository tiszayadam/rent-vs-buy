# European residential house prices: nominal and real (inflation-adjusted) indices

## What this is
A collection of house price indices for European countries (and some cities), downloaded 7 Dec 2026 from official and academic sources. It holds both **nominal** indices and **real** (inflation-adjusted) ones. Nothing is interpolated or estimated. The only computed values are the derived real indices and the deflators (CPI/HICP) used to make them, and both are clearly labelled.

## Folder layout
```
european-home-prices/
  eurozone/       22 CSVs: 21 euro members (incl. Bulgaria, euro since 1 Jan 2026) + EA_Euro_area. Roughly 1970s–2026Q3.
  non_eurozone/   14 CSVs: CZ, DK, HU, PL, RO, SE, GB, CH, NO, IS, TR, RS, MK, RU. Roughly 1950s–2026.
  historical/     31 country CSVs + 10 city CSVs: long-run annual data, mostly 1870–2020, some much earlier.
                  Cities: FR_Paris, SE_Stockholm, SE_Gothenburg, NL_Amsterdam_Herengracht, NO_Oslo, NO_Bergen,
                  NO_Trondheim, NO_Kristiansand, GB_London, DK_Copenhagen. Also includes coverage_summary.csv.
  */README.md     Per-folder documentation with per-country coverage tables and caveats (read these for details).
  */raw/          Original downloads (may not be present in the zipped copies).
  */scripts/      Python used to build the CSVs.
```
Files are named `<ISO2>_<Name>.csv`. Greece uses `GR` (Eurostat calls it `EL`), the euro area uses `EA`, and the UK uses `GB`.

## Format: long/tidy, one row per observation
A country file has **many series stacked together**: several sources, several dwelling types, nominal and real. **Always filter before plotting or computing.** Identify one series by `source_series_id`, or by (`source`, `series_type`, `frequency`, `base_period`) plus `series_description` where present.

Columns (shared by all three folders unless noted):

| column | meaning |
|---|---|
| country_code | ISO2 code |
| country | Country name |
| geography | **historical only**: `national` or a city name |
| period | Period label, e.g. `2005Q1`/`2005-Q1`, `2005`, `2005-01` (formats vary by folder, so use `date` instead) |
| date | Start date of the period, YYYY-MM-DD. **Use this for time indexing.** |
| frequency | eurozone and non_eurozone: `Q` / `A` / `M`. historical: `quarterly` / `annual` / `semiannual`. **Normalise these when combining folders.** |
| source | Data provider. In the eurozone folder it's a short name (`Eurostat`, `OECD`, `BIS`, `ECB`, `Derived`, `Eurostat/OECD`). The other folders use long names, and derived rows start with `DERIVED: <source of the nominal series>`. |
| series_type | `nominal_index`, `real_index_official`, `real_index_derived`, `deflator`. The eurozone folder also has `price_to_income_ratio_index` and `price_to_rent_ratio_index` (from OECD). |
| value | Index value (float) |
| base_period | Index base as published, e.g. `2015=100`, `2010=100`, `2025=100`, or another year for historical series. **Series with different bases are not directly comparable. Rebase them first.** |
| unit | Usually `Index` |
| deflator | For derived real rows, which price index was used to deflate |
| source_series_id | Dataset and dimension key of the original series. Derived rows reference the nominal series they came from (e.g. `DERIVED_REAL[...]`). |
| source_url | Dataset page or bulk file |
| series_description | **eurozone only**: plain-language description (new/existing dwellings, provider, etc.) |

## The series types
- **nominal_index**: house price index as published (not adjusted for inflation).
- **real_index_official**: a real index published by the source itself, kept as-is. Sources include OECD RHP (real house prices), BIS real residential property prices, Eurostat tipsho10/tipsho30 (deflated with the household consumption deflator), and long-run academic real series. These use the source's own deflator (CPI or private-consumption deflator).
- **real_index_derived**: computed here as `nominal / deflator` at the same frequency, then **rebased so that the 2015 average = 100**. For long historical series without 2015 data, the rebasing base is given in `base_period`. Not computed for Eurostat 2025-base copies, which are proportional to the 2015-base ones.
- **deflator**: the consumer price index used for the derived real rows, stored as its own series so the calculation can be checked.

Official and derived real indices for the same country will differ somewhat because they use different deflators. Neither one is "wrong".

## How the deflator was built
- Modern data (eurozone and non_eurozone): Eurostat HICP all-items, monthly, 2015=100 (`prc_hicp_minr`, with older months from `prc_hicp_midx`). Before HICP starts (around 1996), or for countries without HICP, it uses OECD national CPI (DSD_PRICES), national statistics (e.g. Statistics Norway, ONS long-run RPI for the UK) or IMF CPI. Spliced pieces are rescaled to match at the first overlapping month.
- Quarterly deflator = mean of 3 monthly values (only when all 3 exist). Annual = mean of 12. One exception: the Irish CPI before 1976 was quarterly, so that value is used directly.
- Historical folder: each long-run source's own CPI is used (JST, Knoll et al., Norges Bank, Riksbank, Bank of England Millennium dataset, etc.).
- National CPI and HICP differ in coverage, so splices before 1996 are not perfectly consistent.

## Sources
- **Eurostat**: prc_hpi_q/prc_hpi_a (HPI, total/new/existing dwellings), tipsho20/10/30 (annual/quarterly, nominal and deflated; the only Eurostat HPI that includes Greece), HICP.
- **OECD**: DSD_AN_HOUSE_PRICES (analytical: nominal HPI, real RHP, price-to-income, price-to-rent; seasonally adjusted), DSD_RHPI (national HPIs with breakdowns), DSD_PRICES (CPI).
- **BIS**: WS_SPP selected residential property prices (nominal and real, quarterly, 2010=100), WS_DPP detailed (whole-country indices only).
- **ECB**: RESR residential property prices (national level, several providers).
- **National**: MNB (Hungary), Nationwide and UK HPI (HM Land Registry/ONS), Swiss National Bank, Statistics Iceland, Statistics Norway, and others. See the folder READMEs.
- **Long-run academic** (historical folder): Jordà-Schularick-Taylor Macrohistory R6 (JST), Knoll-Schularick-Steger 2017 (AER), Norges Bank HMFS (Norway from 1819), Bank of England Millennium dataset v3.1 (UK from 1845), Sveriges Riksbank historical statistics (Stockholm 1420–2021, Gothenburg, Sweden CPI), Friggit/CGEDD-IGEDD (Paris since 1200 / France since 1800), Korevaar-Eichholtz-Francke (Amsterdam 1620–2019), Eichholtz et al. 2021 (RFS), BVC and Abildgren (Denmark).

## Caveats
- Overlapping series: one country can have the same concept from several sources (e.g. Eurostat, OECD, BIS and ECB all give a national HPI). They are kept separately and not merged. Pick one series per country, or splice them yourself and document how.
- The historical folder repeats some modern BIS series that also appear in eurozone/non_eurozone, so expect duplicates when combining folders.
- UK data before 1896 (BoE Millennium) is based on building costs, not sale prices.
- Some early "national" series are really one city (France is roughly Paris, the Netherlands roughly Amsterdam).
- The oldest city data (Paris, Stockholm, Amsterdam) repeats period averages over several years, so it looks flat in stretches.
- Russia: the BIS and OECD series diverge strongly after 2015.
- No HPI was found for Albania, Montenegro, Bosnia-Herzegovina, Moldova, Ukraine or Georgia.
- Coverage end dates vary: modern data usually ends 2026Q2/Q3, academic datasets usually 2012–2023.
- Some OECD series are seasonally adjusted and some aren't. Check `source_series_id`.

## Suggested loading pattern (pandas)
```python
import pandas as pd, glob
frames = []
for f in glob.glob("european-home-prices/*/*.csv"):
    if f.endswith("coverage_summary.csv"):
        continue
    d = pd.read_csv(f, dtype=str)
    d["folder"] = f.split("/")[-2]
    frames.append(d)
df = pd.concat(frames, ignore_index=True)
df["value"] = pd.to_numeric(df["value"], errors="coerce")
df["date"] = pd.to_datetime(df["date"])
df["frequency"] = df["frequency"].replace({"annual": "A", "quarterly": "Q", "semiannual": "S", "monthly": "M"})
if "geography" in df:
    df["geography"] = df["geography"].fillna("national")

# Example: one real series for Germany
de = df[(df.country_code == "DE") & (df.series_type == "real_index_official") & (df.frequency == "Q")]
print(de.groupby(["folder", "source", "source_series_id"]).date.agg(["min", "max", "count"]))
```
