# Long-run historical house price series, European countries

Folder: `/workspace/european-home-prices/historical/`
Built with `scripts/build_historical.py` (Python venv: `/workspace/european-home-prices/.venv_hist`).
Raw downloads: `raw/`. `coverage_summary.csv` lists every series in every file with its start, end and number of observations.

Scope: long-run historical series (many start before 1970, some in the Middle Ages), as a complement to the modern official data in `../eurozone/` and `../non_eurozone/`. Those two folders were not touched.

## Rules followed

- Only downloaded values are included. We did not interpolate, extrapolate or fill gaps. Where a source has no value for a year (e.g. wartime), that year is simply missing.
- Derived series are only ratios of two downloaded series from the same source:
  - `real_index_derived` = nominal house price index / CPI, rebased to 100 in a stated base year where that year exists in both series.
  - In `FR_Paris.csv`, the Friggit "Paris since 1200" file publishes prices in constant currency (real). The rows with `source_series_id` ending in `x CPI` are nominal = real × CPI from the same file. They are labelled `nominal_index`. Checked against Friggit's separate nominal Paris index (1800 file, 1840–2012): they agree to within about 0.06%.
- Gaps left by the original authors are kept. Examples: Belgium 1914–1918; Germany 1923 and 1939–1961; UK 1939–1945 (Knoll series).

## Columns (all CSVs)

| column | meaning |
|---|---|
| country_code | ISO2 |
| country | country name |
| geography | `national` or `city: <name>` |
| period | `YYYY` (annual), `YYYY-Qn` (quarterly), `YYYY-Hn` (semiannual) |
| date | `YYYY-MM-DD`. Annual = Jan 1, except BVC annual values, which are dated July 1 in the source. Quarterly = first day of the quarter. BVC semiannual = April 1 (H1) / October 1 (H2) |
| frequency | annual / semiannual / quarterly |
| source | dataset name |
| series_type | `nominal_index`, `real_index_official` (real/constant-currency series as published by the source), `real_index_derived` (our ratio nominal/CPI of downloaded series), `deflator` (CPI) |
| value | index level as published (each series has its own base; see base_period) |
| base_period | index base as stated by the source |
| unit | index |
| deflator | for real series, which CPI was used |
| source_series_id | column/series identifier within the source |
| source_url | download URL |

**Indices from different sources (and often different series within one source) have different bases, geographic coverage and methods. Compare growth rates, not levels. Do not splice series across sources without checking overlaps.**

## Coverage

| File | Geography | Source | Nominal index | Real index (published) | Real index (derived: nominal/CPI) | Deflator (CPI) | Frequency |
|---|---|---|---|---|---|---|---|
| BE_Belgium.csv | national | BIS SPP | 1970-Q1 – 2026-Q2 | 1970-Q1 – 2026-Q2 | – | – | quarterly |
| BE_Belgium.csv | national | JST R6 | 1878 – 2020 | – | 1878 – 2020 | 1870 – 2020 | annual |
| BE_Belgium.csv | national | Knoll et al. 2017 (AER replication) | 1878 – 2012 | – | 1878 – 2012 | 1870 – 2013 | annual |
| CH_Switzerland.csv | national | BIS SPP | 1970-Q1 – 2026-Q2 | 1970-Q1 – 2026-Q2 | – | – | quarterly |
| CH_Switzerland.csv | national | JST R6 | 1901 – 2020 | – | 1901 – 2020 | 1870 – 2020 | annual |
| CH_Switzerland.csv | national | Knoll et al. 2017 (AER replication) | 1901 – 2012 | – | 1901 – 2012 | 1870 – 2013 | annual |
| DE_Germany.csv | national | BIS SPP | 1970-Q1 – 2026-Q2 | 1970-Q1 – 2026-Q2 | – | – | quarterly |
| DE_Germany.csv | national | JST R6 | 1870 – 2020 | – | 1870 – 2020 | 1870 – 2020 | annual |
| DE_Germany.csv | national | Knoll et al. 2017 (AER replication) | 1870 – 2012 | – | 1870 – 2012 | 1870 – 2013 | annual |
| DK_Denmark.csv | national | Abildgren chart book | 1860 – 2017 | 1860 – 2017 | – | 1860 – 2017 | annual |
| DK_Denmark.csv | national | BIS SPP | 1970-Q1 – 2026-Q2 | 1970-Q1 – 2026-Q2 | – | – | quarterly |
| DK_Denmark.csv | national | BVC | – | 1938 – 2025-Q4 | – | – | annual/quarterly/semiannual |
| DK_Denmark.csv | national | JST R6 | 1875 – 2020 | – | 1875 – 2020 | 1870 – 2020 | annual |
| DK_Denmark.csv | national | Knoll et al. 2017 (AER replication) | 1875 – 2012 | – | 1875 – 2012 | 1870 – 2013 | annual |
| ES_Spain.csv | national | BIS SPP | 1971-Q1 – 2026-Q2 | 1971-Q1 – 2026-Q2 | – | – | quarterly |
| ES_Spain.csv | national | JST R6 | 1971 – 2020 | – | 1971 – 2020 | 1870 – 2020 | annual |
| FI_Finland.csv | national | BIS SPP | 1970-Q1 – 2026-Q2 | 1970-Q1 – 2026-Q2 | – | – | quarterly |
| FI_Finland.csv | national | JST R6 | 1905 – 2020 | – | 1905 – 2020 | 1870 – 2020 | annual |
| FI_Finland.csv | national | Knoll et al. 2017 (AER replication) | 1905 – 2012 | – | 1905 – 2012 | 1870 – 2013 | annual |
| FR_France.csv | national | BIS SPP | 1970-Q1 – 2026-Q2 | 1970-Q1 – 2026-Q2 | – | – | quarterly |
| FR_France.csv | national | Friggit/IGEDD since 1800 | 1936 – 2025 | – | 1936 – 2025 | 1800 – 2025 | annual |
| FR_France.csv | national | JST R6 | 1870 – 2020 | – | 1870 – 2020 | 1870 – 2020 | annual |
| FR_France.csv | national | Knoll et al. 2017 (AER replication) | 1870 – 2012 | – | 1870 – 2012 | 1870 – 2013 | annual |
| GB_United_Kingdom.csv | national | BIS SPP | 1968-Q2 – 2026-Q2 | 1968-Q2 – 2026-Q2 | – | – | quarterly |
| GB_United_Kingdom.csv | national | BoE Millennium v3.1 | 1845 – 2016 | – | 1845 – 2016 | 1209 – 2016 | annual |
| GB_United_Kingdom.csv | national | JST R6 | 1899 – 2020 | – | 1899 – 2020 | 1870 – 2020 | annual |
| GB_United_Kingdom.csv | national | Knoll et al. 2017 (AER replication) | 1899 – 2012 | – | 1899 – 2012 | 1870 – 2013 | annual |
| IE_Ireland.csv | national | BIS SPP | 1970-Q1 – 2026-Q2 | 1970-Q1 – 2026-Q2 | – | – | quarterly |
| IE_Ireland.csv | national | JST R6 | 1945 – 2020 | – | 1945 – 2020 | 1922 – 2020 | annual |
| IT_Italy.csv | national | BIS SPP | 1927-Q1 – 2026-Q2 | 1947-Q1 – 2026-Q2 | – | – | quarterly |
| IT_Italy.csv | national | JST R6 | 1970 – 2020 | – | 1970 – 2020 | 1870 – 2020 | annual |
| NL_Netherlands.csv | national | BIS SPP | 1970-Q1 – 2026-Q2 | 1970-Q1 – 2026-Q2 | – | – | quarterly |
| NL_Netherlands.csv | national | JST R6 | 1870 – 2020 | – | 1870 – 2020 | 1870 – 2020 | annual |
| NL_Netherlands.csv | national | Knoll et al. 2017 (AER replication) | 1870 – 2012 | – | 1870 – 2012 | 1870 – 2013 | annual |
| NO_Norway.csv | national | BIS DPP | 1819 – 2025 | – | – | – | annual |
| NO_Norway.csv | national | BIS SPP | 1970-Q1 – 2026-Q2 | 1970-Q1 – 2026-Q2 | – | – | quarterly |
| NO_Norway.csv | national | JST R6 | 1870 – 2020 | – | 1870 – 2020 | 1870 – 2020 | annual |
| NO_Norway.csv | national | Knoll et al. 2017 (AER replication) | 1870 – 2012 | – | 1870 – 2012 | 1870 – 2013 | annual |
| NO_Norway.csv | national | Norges Bank HMFS | 1819 – 2023 | – | 1819 – 2017 | 1516 – 2017 | annual |
| PT_Portugal.csv | national | BIS SPP | 1988-Q1 – 2026-Q2 | 1988-Q1 – 2026-Q2 | – | – | quarterly |
| PT_Portugal.csv | national | JST R6 | 1988 – 2020 | – | 1988 – 2020 | 1870 – 2020 | annual |
| SE_Sweden.csv | national | BIS SPP | 1970-Q1 – 2026-Q2 | 1970-Q1 – 2026-Q2 | – | – | quarterly |
| SE_Sweden.csv | national | JST R6 | 1875 – 2020 | – | 1875 – 2020 | 1870 – 2020 | annual |
| SE_Sweden.csv | national | Knoll et al. 2017 (AER replication) | 1875 – 2012 | – | 1875 – 2012 | 1870 – 2013 | annual |
| SE_Sweden.csv | national | Riksbank HMFS vol. I ch. 8 | – | – | – | 1290 – 2014 | annual |
| SE_Sweden.csv | national | Riksbank HMFS vol. II ch. 3 | 1957 – 2012 | – | 1957 – 2012 | – | annual |
| GB_London.csv | city: London | BoE Millennium v3.1 | 1895 – 1939 | – | 1895 – 1939 | – | annual |
| NO_Oslo.csv | city: Oslo | Norges Bank HMFS | 1841 – 2023 | – | 1841 – 2017 | – | annual |
| NO_Bergen.csv | city: Bergen | Norges Bank HMFS | 1819 – 2023 | – | 1819 – 2017 | – | annual |
| NO_Trondheim.csv | city: Trondheim | Norges Bank HMFS | 1897 – 2023 | – | 1897 – 2017 | – | annual |
| NO_Kristiansand.csv | city: Kristiansand | Norges Bank HMFS | 1867 – 2023 | – | 1867 – 2017 | – | annual |
| FR_Paris.csv | city: Paris | Eichholtz et al. 2021 (RFS) | 1809 – 1943 | – | 1809 – 1943 | 1809 – 1943 | annual |
| FR_Paris.csv | city: Paris | Friggit/IGEDD Paris since 1200 | 1201 – 2012 | 1201 – 2012 | – | 1201 – 2012 | annual |
| FR_Paris.csv | city: Paris | Friggit/IGEDD since 1800 | 1840 – 2025 | – | 1840 – 2025 | – | annual |
| NL_Amsterdam_Herengracht.csv | city: Amsterdam | Eichholtz et al. 2021 (RFS) | 1900 – 1979 | – | 1900 – 1979 | 1900 – 1979 | annual |
| NL_Amsterdam_Herengracht.csv | city: Amsterdam (Herengracht and city-wide sources) | Korevaar, Eichholtz & Francke 2021 (ESB) | 1620 – 2019 | 1620 – 2019 | – | 1620 – 2019 | annual |
| DK_Copenhagen.csv | city: Copenhagen City | Abildgren chart book | 1938 – 2017 | – | – | – | annual |
| DK_Copenhagen.csv | city: Copenhagen Suburban | Abildgren chart book | 1938 – 2017 | – | – | – | annual |
| DK_Copenhagen.csv | city: Copenhagen+Frederiksberg | BVC | – | 1938 – 2025-Q4 | – | – | annual/quarterly/semiannual |
| SE_Stockholm.csv | city: Stockholm | Riksbank HMFS vol. II ch. 3 | 1875 – 2012 | 1875 – 1957 | – | – | annual |
| SE_Stockholm.csv | city: Stockholm | Riksbank HMFS vol. III ch. 8 | 1420 – 2021 | 1420 – 2021 | – | – | annual |
| SE_Gothenburg.csv | city: Gothenburg | Riksbank HMFS vol. II ch. 2 (Bohlin) | 1875 – 1957 | – | 1875 – 1957 | – | annual |
| SE_Gothenburg.csv | city: Gothenburg | Riksbank HMFS vol. II ch. 3 | 1957 – 2012 | – | – | – | annual |
| AT_Austria.csv | national | BIS SPP | 1986-Q3 – 2026-Q2 | 1986-Q3 – 2026-Q2 | – | – | quarterly |
| BG_Bulgaria.csv | national | BIS SPP | 1998-Q1 – 2026-Q2 | 1998-Q1 – 2026-Q2 | – | – | quarterly |
| CY_Cyprus.csv | national | BIS SPP | 2002-Q1 – 2026-Q2 | 2002-Q1 – 2026-Q2 | – | – | quarterly |
| CZ_Czechia.csv | national | BIS SPP | 2008-Q1 – 2026-Q2 | 2008-Q1 – 2026-Q2 | – | – | quarterly |
| EE_Estonia.csv | national | BIS SPP | 2005-Q1 – 2026-Q2 | 2005-Q1 – 2026-Q2 | – | – | quarterly |
| GR_Greece.csv | national | BIS SPP | 1997-Q1 – 2026-Q2 | 1997-Q1 – 2026-Q2 | – | – | quarterly |
| HR_Croatia.csv | national | BIS SPP | 1997-Q1 – 2026-Q2 | 1997-Q1 – 2026-Q2 | – | – | quarterly |
| HU_Hungary.csv | national | BIS SPP | 1990-Q1 – 2026-Q2 | 1992-Q1 – 2026-Q2 | – | – | quarterly |
| IS_Iceland.csv | national | BIS SPP | 1981-Q1 – 2026-Q2 | 1981-Q1 – 2026-Q2 | – | – | quarterly |
| LT_Lithuania.csv | national | BIS SPP | 1998-Q4 – 2026-Q2 | 1998-Q4 – 2026-Q2 | – | – | quarterly |
| LU_Luxembourg.csv | national | BIS SPP | 2007-Q1 – 2026-Q2 | 2007-Q1 – 2026-Q2 | – | – | quarterly |
| LV_Latvia.csv | national | BIS SPP | 2006-Q1 – 2026-Q2 | 2006-Q1 – 2026-Q2 | – | – | quarterly |
| MT_Malta.csv | national | BIS SPP | 2005-Q1 – 2026-Q2 | 2005-Q1 – 2026-Q2 | – | – | quarterly |
| PL_Poland.csv | national | BIS SPP | 2010-Q1 – 2026-Q2 | 2010-Q1 – 2026-Q2 | – | – | quarterly |
| RO_Romania.csv | national | BIS SPP | 2009-Q1 – 2026-Q2 | 2009-Q1 – 2026-Q2 | – | – | quarterly |
| SI_Slovenia.csv | national | BIS SPP | 2007-Q1 – 2026-Q2 | 2007-Q1 – 2026-Q2 | – | – | quarterly |
| SK_Slovakia.csv | national | BIS SPP | 2006-Q1 – 2026-Q2 | 2006-Q1 – 2026-Q2 | – | – | quarterly |

## Sources, what was taken, and caveats

### 1. Jordà–Schularick–Taylor Macrohistory Database R6 (2022)
- File: `raw/JSTdatasetR6.xlsx`; documentation `raw/JST_documentationR6.pdf`. URL: https://www.macrohistory.net/app/download/9834512569/JSTdatasetR6.xlsx
- Series used: `hpnom` (nominal house price index, 1990=100), `cpi` (1990=100, stored as `deflator`), and `hpnom/cpi*100` (`real_index_derived`, 1990=100).
- European countries: BE, CH, DE, DK, ES, FI, FR, GB, IE, IT, NL, NO, PT, SE.
- JST documentation: `hpnom` comes from Knoll et al. (2014) for 1870–2012 and is chain-linked to the OECD nominal house price index for 2013–2020.
- Licence: CC BY-NC-SA 4.0 (non-commercial). Cite Jordà, Schularick & Taylor (2017); for asset prices also Jordà, Knoll, Kuvshinov, Schularick & Taylor (2019, QJE).

### 2. Knoll, Schularick & Steger, "No Price Like Home" (AER 2017), replication package
- openICPSR project 113055 returned HTTP 403. The same replication package was downloaded from Moritz Schularick's datasets page: https://www.moritzschularick.com/app/download/12556519299/NoPriceLikeHome.zip.zip → `raw/knoll/`.
- Series used: `NPLH.dta` `hpnom`, `cpi`, and derived real, for the 10 European countries in it: BE, CH, DE, DK, FI, FR, GB, NL, NO, SE (1870–2012). Licence: CC BY 4.0 for data (see `raw/knoll/LICENSE.txt`).
- Comparison with JST R6: the nominal `hpnom` values are identical for all these countries except Germany (see below). So Knoll adds no new years beyond JST; it is included as a separate, citable copy of the original series.
- Caveats in the Knoll replication file:
  - **Germany:** `hpnom` before 1924 is stored with only one significant digit (e.g. 3e-12, 6e-12), because the values are expressed in post-hyperinflation units. Differences from JST reach about 20%. Use JST R6 for Germany.
  - **Belgium:** CPI is missing for 1919 and 1940–1944, so the Knoll derived real series has those extra gaps. JST has CPI for these years.
  - **CPI differences:** the Norway CPI (and, to a smaller extent, the CPI of a few other countries) differs between the Knoll file and JST R6. As a result, the derived real series differ between the two sources. The nominal series are the same.
- **Splicing by the original authors (from `raw/NPLH_documentation.pdf`):**
  - Netherlands: before 1970 the index is the Eichholtz (1997) Herengracht (Amsterdam) repeat-sales index, which is biennial; the authors linearly interpolated it to annual.
  - France: before 1936 the index is Paris (CGEDD/Friggit); 1945–1949 was filled by Friggit with linear interpolation.
  - Germany: city-based segments (Berlin, Hamburg, a 10-city index) for 1870–1938. The 1870–1938 and 1962–2012 parts were linked assuming a 300% rise in building-site prices, based on a 1959 survey.
  - Belgium: Brussels-based segments (De Bruyne 1956; Janssens & de Wael 2005) before the national index.
  - Switzerland: early segments are city-based (Zurich).
  - Many early segments cover only cities, so the "national" label is a simplification for pre-war years.

### 3. Bank of England, "A Millennium of Macroeconomic Data for the UK" v3.1
- File: `raw/boe_millennium.xlsx`, sheet "A32. Property prices & rent"; CPI from sheet "A1. Headline series" col AO (1209–2016).
- National (UK): col M composite house price index (Jan 2015=100), 1845–2016. BoE note: "Using building costs as a rough proxy for missing periods". The annual changes of col M equal those of the building-cost index (col S) exactly for 1846–1895, so **1845–1895 is a building-cost proxy, not transaction prices**.
- National: col D Knoll et al. (2017) 1899–2013 (identical to the Knoll replication values); col H Holmans 1934–2002.
- London (`GB_London.csv`): cols B/C Samy (2015) hedonic Fisher London indices, 1895–1922 and 1919–1939. The two segments are kept separate (different bases 1895=100 and 1920=100).
- Real: derived with the BoE CPI.

### 4. Norges Bank, Historical Monetary and Financial Statistics (HMFS)
- House prices: `raw/nb_houseprice_1819_2023.xlsx`, sheet "Composite HPIs" (1912=100). Total (country average, break-adjusted 1997) and Bergen 1819–2023; Oslo 1841–2023; Kristiansand 1867–2023; Trondheim 1897–2023.
- CPI: `raw/nb_cpi.xlsx`, sheet p1_c3_table_14, 1516–2017. The derived real series therefore end in 2017.
- Splicing (NB front sheet): repeat-sales indices (Eitrheim & Erlandsen 2004) before 1985; NEF/EFF/Econ Pöyry mix-adjusted and hedonic indices 1985–2005; Statistics Norway hedonic indices from 2005.
- The country "Total" is a weighted average of the four cities.

### 5. BIS residential property prices (bulk CSV)
- `raw/bis/WS_SPP_csv_flat.csv` (selected, nominal and real, quarterly, 2010=100) and `raw/bis/WS_DPP_csv_flat.csv` (detailed).
- SPP: all 31 European countries in the dataset, nominal and BIS real (CPI-deflated). The longest back-cast is **Italy nominal from 1927-Q1** (real from 1947-Q1), then UK 1968-Q2.
- DPP: Norway annual "whole country, per dwelling" nominal, 1819–2025 (Norges Bank / Eitrheim & Erlandsen). The DPP Norway "capital city" series was **not** used: for 1819–1840 it equals the national total, not a separate Oslo series.
- BIS-only countries (AT, BG, CY, CZ, EE, GR, HR, HU, IS, LT, LU, LV, MT, PL, RO, SI, SK) have no pre-1970 data in these sources.

### 6. Friggit / CGEDD–IGEDD (France, Paris)
- `raw/igedd_valeur-immobilier-depuis-1800_cle0a1c56.xls`: France national nominal home price index 1936–2025; Paris nominal 1840–2025; CPI 1800–2025 (EUR, basis 2000; "euro" = 6.55957 new francs). Red figures in the source are provisional or estimated.
- `raw/igedd_prix-immo-paris-1200-2012_cle2f2d1a.xls`: Paris in constant currency (real), 2000=1. Segments: D'Avenel 1200–1789 (data start 1201), Duon 1790–1840 (centre of Paris, before aging adjustment), 1840–2012 before and after Duon's aging adjustment. CPI spliced from d'Avenel/Villa/Chabert/Lévy-Leboyer/INSEE.
- **Before about 1500, the D'Avenel series and its CPI are multi-decade averages that the author repeats for each year** (e.g. one value for 1201–1225). Duon 1790–1840 is in decade blocks. Treat these as low-frequency.
- The cgedd.fr host failed with a TLS error; the IGEDD mirrors of the same files were used.

### 7. Amsterdam (Herengracht)
- `raw/amsterdam_index_1620_2019.xlsx`: Korevaar, Eichholtz & Francke (2021, ESB). Nominal `HousePriceIndex`, published `RealHousePriceIndex`, CPI, 1620–2019, no gaps. Underlying house-price sources: Eichholtz (1997) Herengracht index 1628–1973, plus later Amsterdam/NVM data. The published real series is proportional to nominal/CPI.
- Eichholtz, Korevaar, Lindenthal & Tallec (2021, RFS) headline series (`raw/korevaar/`): Amsterdam 1900–1979 and Paris 1809–1943, nominal HPI and CPI, plus derived real (1900=100).

### 8. Sweden: Sveriges Riksbank Historical Monetary (and Financial) Statistics
- Stockholm 1420–2021 (`raw/riksbank/volumeiiich8realestate.xlsx`, Table III A8.1): full nominal series (1730=100), the published real series (1730=100), and the five nominal segments by different authors (1420–1600 Franzén & Söderberg; 1600–1730 Aldman et al.; 1730–1875 Edvinsson et al.; 1875–1957 Söderberg, Blöndal & Edvinsson; 1957–2021).
  - **Before 1730 the nominal values are period averages (decades to 1520s, five-year periods to 1729) repeated for each year.** The published real column changes within those periods, because the CPI is annual.
  - Use the published real column (col H). Do not deflate the early nominal series with the Riksbank CPI yourself.
- Stockholm 1875–1957 nominal and real, and Stockholm/Gothenburg/Sweden houses and apartment buildings 1957–2012 (`volumeiich3realestatepricesstockholm.xls`).
- Gothenburg 1875–1957 (`volumeiich2realestatepricesgothenburg.xls`, Bohlin): price index (Table II.A2.2) and repeat-sales indices (Bailey; Case-Shiller, Table II.A2.3). Derived real = Table II.A2.2 / Riksbank CPI.
- CPI Sweden 1290–2014 (`volumeich8consumerpriceindex.xls`, "Inflation index 1914=100"). Its currency unit changes over time (mark, daler, riksdaler, krona), so it is stored as a deflator only.

### 9. Denmark
- Abildgren, "A Chart & Data Book on the Monetary and Financial History of Denmark" (`raw/abildgren/`, Google Drive): D020 nationwide one-family houses nominal (2006=100) 1860–2017, CPI (1980=100), and the published inflation-adjusted real series. D090 Copenhagen City and Copenhagen Suburban nominal 1938–2017.
- Boligøkonomisk Videncenter (`raw/bvc-boligprisindeks.xlsx`, sheet "Lange indeks"): **real (inflation-corrected)** indices per the BVC overview sheet. Single-family houses from 1938 (whole country and Copenhagen+Frederiksberg), single-family houses from 1950, owner-occupied flats from 1973, all to 2025-Q4.
  - Frequency changes: annual (dated July 1) to 1972; semiannual (April/October) from 1973. Quarterly starts in 1992-09 for the 1938 and 1973 series, and in 2006-09 for the 1950 series. The first quarterly-dated observation follows a 5-month step from the last semiannual one.
  - BVC working paper (`raw/bvc_wp.pdf`): dwelling-count weights for 1938–1950 were linearly interpolated between census years, and there is a gap in transaction counts for 1960–61 that was interpolated. These are interpolations by BVC in the weights, not in the price observations we copied.

## Gaps and not obtained

- **Knoll et al. separate file:** obtained from Schularick's site (see 2). openICPSR returned 403.
- **cgedd.fr:** TLS error; IGEDD mirrors used.
- **Switzerland:** no separate historical national series beyond JST/Knoll (from 1901). No Swiss city-level long series was downloaded.
- **Spain, Portugal, Italy, Ireland:** JST house prices start late (ES 1971, PT 1988, IT 1970, IE 1945). The only earlier series is BIS SPP Italy nominal from 1927-Q1.
- **Eastern/Southern Europe (BIS-only files):** no pre-1970 long-run series found in the sources listed in the task.
- No real series for Copenhagen City/Suburban (Abildgren nominal only) or for the Gothenburg 1957–2012 series.

## Rebuild
`/workspace/european-home-prices/.venv_hist/bin/python scripts/build_historical.py`
