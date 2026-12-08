import pandas as pd
BASE = '/workspace/european-home-prices/eurozone'
C = [('AT','Austria'),('BE','Belgium'),('BG','Bulgaria'),('HR','Croatia'),('CY','Cyprus'),('EE','Estonia'),('FI','Finland'),('FR','France'),('DE','Germany'),('GR','Greece'),('IE','Ireland'),('IT','Italy'),('LV','Latvia'),('LT','Lithuania'),('LU','Luxembourg'),('MT','Malta'),('NL','Netherlands'),('PT','Portugal'),('SK','Slovakia'),('SI','Slovenia'),('ES','Spain'),('EA','Euro area')]
d = pd.read_pickle('/tmp/ez_all.pkl').sort_values('date')
splice = pd.read_pickle('/tmp/ez_splice.pkl')

def rng(x):
    return f"{x.iloc[0].period} – {x.iloc[-1].period}" if len(x) else '–'

L = []
L.append('# Eurozone residential house price indices: nominal and real (inflation-adjusted)\n')
L.append('Collected 7 Dec 2026 (Budapest time). One long-format CSV per eurozone member (21 members incl. Bulgaria, euro member since 1 Jan 2026) plus the euro area aggregate. '
         'Only downloaded observations are included: nothing is interpolated or estimated. The only computed series are the **derived real indices** and the **deflator** used for them (both labelled).\n')
L.append('## Files\n')
L.append('- `<ISO2>_<Country>.csv` (e.g. `DE_Germany.csv`, `EA_Euro_area.csv`): all series for that country, long format.')
L.append('- `raw/`: original downloads (Eurostat SDMX-CSV, OECD SDMX-CSV, BIS bulk CSV, ECB CSV).')
L.append('- `scripts/`: Python used to build the CSVs (`build_eurozone.py` → `deflator_and_derived.py` → `write_outputs.py` → `make_readme.py`).\n')
L.append('## Columns\n')
L.append('| column | meaning |')
L.append('|---|---|')
for a, b in [
    ('country_code', 'ISO2 (GR = Greece, Eurostat code EL; EA = euro area)'),
    ('country', 'Country name'),
    ('period', 'e.g. `2005Q1`, `2005`, `2005-01`'),
    ('date', 'Start date of the period, YYYY-MM-DD'),
    ('frequency', 'Q / A / M'),
    ('source', 'Eurostat / OECD / BIS / ECB for downloaded series; `Derived` for derived real indices; `Eurostat/OECD` for deflators extended back with OECD national CPI'),
    ('series_type', '`nominal_index`, `real_index_official` (published real/deflated index, saved as-is), `real_index_derived` (our calculation), `deflator`, plus `price_to_income_ratio_index` and `price_to_rent_ratio_index` (OECD analytical extras)'),
    ('value', 'Index value as published (derived real: nominal / deflator rebased to 2015 = 100)'),
    ('base_period', 'Base of the index as published, e.g. 2015=100, 2010=100, 2025=100'),
    ('unit', 'Index'),
    ('deflator', 'For derived real indices: which deflator was used'),
    ('source_series_id', 'Source dataset + dimension key of the series (derived: `DERIVED_REAL[<nominal series id>]`)'),
    ('source_url', 'Dataset page / bulk file'),
    ('series_description', 'Extra column: human-readable description (dwelling type, new/existing, compiler/provider, aggregate composition)'),
]:
    L.append(f'| {a} | {b} |')
L.append('')
L.append('## Sources used\n')
L.append('| source | dataset | content used |')
L.append('|---|---|---|')
L.append('| Eurostat | prc_hpi_q / prc_hpi_a | House price index, quarterly/annual, total / new / existing dwellings; 2015=100 and 2025=100 bases |')
L.append('| Eurostat | tipsho20 (nominal, annual, from 2000), tipsho10 (deflated, annual, from 2000), tipsho30 (deflated, quarterly) | Structural indicators; the deflated ones are **official real** indices (deflator: national-accounts household consumption deflator). These are the only Eurostat HPI series that include **Greece** |')
L.append('| Eurostat | prc_hicp_minr (HICP, ECOICOP ver.2, monthly, 2015=100, to 2026-10) | Deflator |')
L.append('| OECD | DSD_AN_HOUSE_PRICES (analytical house prices) | HPI nominal, RHP real (official), price-to-income, price-to-rent; quarterly + annual, seasonally adjusted |')
L.append('| OECD | DSD_RHPI (national HPIs) | Nominal national house price indices incl. new/existing and single-/multi-family breakdowns |')
L.append('| OECD | DSD_PRICES (CPI, national methodology) | National CPI used to extend the deflator before HICP starts (1996) |')
L.append('| BIS | WS_SPP selected residential property prices | Nominal and **real** (official) quarterly indices, 2010=100 |')
L.append('| BIS | WS_DPP detailed residential property prices | Whole-country index series only (currency-denominated price levels, land and non-residential series excluded) |')
L.append('| ECB | RESR residential property prices | National-level (REGION=_T) nominal index levels, quarterly/annual, by data provider (Eurostat, ECB, national central banks/NSOs). Half-yearly and growth-rate series excluded |')
L.append('')
L.append('## Method for the derived real index\n')
L.append('1. Deflator (monthly): Eurostat HICP all-items, 2015=100 (`prc_hicp_minr`). Where the OECD national CPI starts earlier than HICP, the OECD national CPI is rescaled to equal HICP in the first overlapping month (usually 1996-01) and used before that month. The deflator rows say which source applies to each period.')
L.append('2. Quarterly deflator = average of the 3 monthly values (only if all 3 exist); annual deflator = average of the 12 monthly values. Exception: the Irish OECD CPI was published quarterly before 1976 (mid-quarter months Feb/May/Aug/Nov only); that mid-quarter observation is used as the quarterly deflator.')
L.append('3. Derived real = nominal index / deflator (same frequency), rebased so that the average of 2015 = 100. Done for every nominal index series except the 2025-base Eurostat copies (proportional to the 2015-base copies).')
L.append('4. Caveat: national CPI and HICP differ in coverage (e.g. owner-occupied housing, treatment of non-residents), so the pre-1996 part of the deflator is not fully consistent with the HICP part; see the per-country notes. Official real series (OECD RHP, BIS real, Eurostat deflated) use other deflators (private-consumption deflator / CPI) and will differ somewhat from the derived ones.\n')

# summary table
L.append('## Coverage summary\n')
L.append('| country | file | sources (house price data) | nominal: first – last | official real: first – last | derived real: first – last | deflator: first – last | official real? | rows |')
L.append('|---|---|---|---|---|---|---|---|---|')
summary = []
for c, n in C:
    g = d[d.country_code == c]
    srcs = sorted(set(g[~g.series_type.isin(['deflator', 'real_index_derived'])].source))
    nom = g[g.series_type == 'nominal_index']; off = g[g.series_type == 'real_index_official']
    der = g[g.series_type == 'real_index_derived']; dfl = g[g.series_type == 'deflator']
    fn = f"{c}_{n.replace(' ', '_')}.csv"
    L.append(f"| {n} ({c}) | {fn} | {', '.join(srcs)} | {rng(nom)} | {rng(off)} | {rng(der)} | {rng(dfl)} | {'yes' if len(off) else 'no'} | {len(g)} |")
L.append('')

notes = {
 'GR': 'Eurostat prc_hpi_q/prc_hpi_a do not contain Greece; Greek Eurostat HPI comes from tipsho10/tipsho20 (annual, 2000–) and ECB RESR (provider Eurostat, quarterly 2005–). Earliest nominal quarterly: ECB RESR 1993Q4 (flats, ECB-compiled).',
 'CY': 'Not covered by OECD house-price datasets. No OECD national CPI, so the deflator starts with HICP in 1996-01.',
 'MT': 'Not covered by OECD house-price datasets. No OECD national CPI, so the deflator starts with HICP in 1996-01.',
 'EA': 'Contains several euro-area compositions, distinguished in source_series_id/description: Eurostat `EA` (changing composition), `EA21` (euro area 21 fixed), `EA20`; ECB `U2` (changing composition) and `I9` (EA20 fixed); BIS `XM`; OECD `EA`. Deflator = Eurostat HICP euro area (changing composition), extended back to 1990-01 with OECD EA20 CPI. BIS official real euro area starts 1975Q1.',
 'IT': 'BIS selected series nominal starts 1927Q1, BIS real 1947Q1. Derived real starts 1955Q1 (start of the OECD national CPI deflator).',
 'IE': 'Irish OECD national CPI is quarterly (Feb/May/Aug/Nov) before 1976; mid-quarter observation used as quarterly deflator.',
 'LU': 'Earliest nominal: BIS detailed annual index from 1974 (STATEC).',
 'HR': 'HICP starts 1997-12; OECD national CPI does not go earlier, so derived real starts 1998.',
}
L.append('## Raw downloads (`raw/`)\n')
L.append('| file | source / dataset | used for |')
L.append('|---|---|---|')
for a,b,c in [
 ('eurostat_prc_hpi_q.csv','Eurostat prc_hpi_q','nominal HPI quarterly (total/new/existing; 2015 & 2025 bases)'),
 ('eurostat_prc_hpi_a.csv','Eurostat prc_hpi_a','nominal HPI annual'),
 ('eurostat_tipsho20.csv','Eurostat tipsho20','nominal HPI annual from 2000 (incl. Greece)'),
 ('eurostat_tipsho10.csv','Eurostat tipsho10','deflated (official real) HPI annual from 2000 (incl. Greece)'),
 ('eurostat_tipsho30.csv','Eurostat tipsho30','deflated (official real) HPI quarterly'),
 ('eurostat_tipsho40.csv','Eurostat tipsho40','nominal HPI quarterly structural indicator (duplicate of prc_hpi_q; kept as raw only)'),
 ('eurostat_prc_hicp_minr.csv','Eurostat prc_hicp_minr','HICP all-items monthly, 2015=100, to 2026-10 (deflator)'),
 ('eurostat_prc_hicp_ainr.csv','Eurostat prc_hicp_ainr','HICP annual (reference only)'),
 ('eurostat_prc_hicp_midx.csv, eurostat_prc_hicp_midx_allunits.csv','Eurostat prc_hicp_midx (older ECOICOP)','older HICP release to 2025-12 (reference only; superseded by prc_hicp_minr)'),
 ('eurostat_prc_hicp_aind.csv','Eurostat prc_hicp_aind','older HICP annual (reference only)'),
 ('oecd_house_prices_analytical.csv','OECD DSD_AN_HOUSE_PRICES@DF_HOUSE_PRICES','nominal HPI, real RHP, price-to-income, price-to-rent'),
 ('oecd_rhpi_all.csv','OECD DSD_RHPI@DF_RHPI_ALL','national nominal HPIs (national level only used)'),
 ('oecd_prices_all.csv','OECD DSD_PRICES@DF_PRICES_ALL','CPI, all countries (full download)'),
 ('oecd_prices_all_eurozone_subset.csv','subset of the above','eurozone rows only, used for the national-CPI deflator extension'),
 ('WS_SPP_csv_flat.csv','BIS WS_SPP (bulk zip https://data.bis.org/static/bulk/WS_SPP_csv_flat.zip, unzipped)','selected RPP, nominal & real'),
 ('WS_DPP_csv_flat.csv','BIS WS_DPP (bulk zip https://data.bis.org/static/bulk/WS_DPP_csv_flat.zip, unzipped)','detailed RPP'),
 ('ecb_resr.csv','ECB RESR','residential property price indices by provider'),
]:
    L.append(f'| {a} | {b} | {c} |')
L.append('')
L.append('## Per-country series\n')
for c, n in C:
    g = d[d.country_code == c]
    L.append(f"### {n} ({c}): `{c}_{n.replace(' ', '_')}.csv`\n")
    s = splice.get(c, {})
    if s.get('ext_first'):
        L.append(f"- Deflator: Eurostat HICP from {s['hicp_first']} to {s['hicp_last']}; before {s['hicp_first']} OECD national CPI spliced at {s['link']} (back to {s['ext_first']}).")
    else:
        L.append(f"- Deflator: Eurostat HICP from {s.get('hicp_first')} to {s.get('hicp_last')} (no earlier national CPI extension available).")
    if c in notes:
        L.append(f"- Note: {notes[c]}")
    inv = g.groupby(['series_type', 'source', 'source_series_id', 'base_period']).agg(
        first=('period', 'first'), last=('period', 'last'), n=('value', 'count'), freq=('frequency', 'first'),
        desc=('series_description', 'first')).reset_index()
    inv['desc'] = inv.desc.str.replace('DERIVED real index = nominal / deflator, rebased to 2015=100. Nominal input: ', 'derived from ', regex=False)
    inv['desc'] = inv.desc.str.replace('|', '/', regex=False).str.slice(0, 170)
    L.append('')
    L.append('| series_type | source | source_series_id | freq | base | first | last | obs | description |')
    L.append('|---|---|---|---|---|---|---|---|---|')
    for _, r in inv.iterrows():
        L.append(f"| {r.series_type} | {r.source} | `{r.source_series_id}` | {r.freq} | {r.base_period} | {r['first']} | {r['last']} | {r.n} | {r.desc} |")
    L.append('')

L.append('## Gaps and caveats\n')
L.append('- Greece is missing from Eurostat prc_hpi_q / prc_hpi_a (not published there); covered via Eurostat tipsho (annual), ECB RESR, OECD and BIS.')
L.append('- Cyprus and Malta are not in the OECD house-price datasets and have no OECD national CPI; their deflator starts 1996-01 (HICP).')
L.append('- Derived real indices cannot start before the deflator: euro area 1990Q1, Italy 1955Q1, Croatia 1998; the official BIS/OECD real series go further back (EA 1975Q1, IT 1947Q1, HR 1997Q1).')
L.append('- Base years differ by source (2015=100, 2010=100, 2025=100, others in BIS detailed); compare growth rates, not levels, across series, or rebase first.')
L.append('- OECD analytical series are seasonally adjusted; Eurostat HPI and BIS selected series are not.')
L.append('- Euro area aggregates differ by composition (changing vs fixed EA20/EA21); see the source_series_id and description.')
L.append('- Eurostat HPI latest quarter is 2026Q2 (published 1 Oct 2026); some OECD/BIS/ECB series reach 2026Q3; HICP deflator monthly to 2026-10 (2026Q3 complete).')
L.append('- No separate national statistical office downloads were made: where NSO series add earlier history they are already included through BIS detailed, ECB RESR (national providers) and Eurostat tipsho (annual from 2000).')
open(f'{BASE}/README.md', 'w').write('\n'.join(L) + '\n')
print('ok')
