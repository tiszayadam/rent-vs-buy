"""Build long-run historical house price CSVs for European countries.

Only downloaded values are used. Derived series are ratios of downloaded
nominal and CPI values (no interpolation, no filling of gaps).
"""
import os, re
import numpy as np
import pandas as pd

BASE = '/workspace/european-home-prices/historical'
RAW = os.path.join(BASE, 'raw')
COLS = ['country_code', 'country', 'geography', 'period', 'date', 'frequency', 'source',
        'series_type', 'value', 'base_period', 'unit', 'deflator', 'source_series_id', 'source_url']

ISO = {  # iso2: name
    'AT': 'Austria', 'BE': 'Belgium', 'BG': 'Bulgaria', 'HR': 'Croatia', 'CY': 'Cyprus',
    'CZ': 'Czechia', 'DK': 'Denmark', 'EE': 'Estonia', 'FI': 'Finland', 'FR': 'France',
    'DE': 'Germany', 'GR': 'Greece', 'HU': 'Hungary', 'IE': 'Ireland', 'IT': 'Italy',
    'LV': 'Latvia', 'LT': 'Lithuania', 'LU': 'Luxembourg', 'MT': 'Malta', 'NL': 'Netherlands',
    'PL': 'Poland', 'PT': 'Portugal', 'RO': 'Romania', 'SK': 'Slovakia', 'SI': 'Slovenia',
    'ES': 'Spain', 'SE': 'Sweden', 'GB': 'United Kingdom', 'NO': 'Norway', 'CH': 'Switzerland',
    'IS': 'Iceland',
}
EUROZONE = {'AT', 'BE', 'HR', 'CY', 'EE', 'FI', 'FR', 'DE', 'GR', 'IE', 'IT', 'LV', 'LT', 'LU', 'MT', 'NL', 'PT', 'SK', 'SI', 'ES', 'BG'}
JST_ISO = {'BEL': 'BE', 'CHE': 'CH', 'DEU': 'DE', 'DNK': 'DK', 'ESP': 'ES', 'FIN': 'FI', 'FRA': 'FR',
           'GBR': 'GB', 'IRL': 'IE', 'ITA': 'IT', 'NLD': 'NL', 'NOR': 'NO', 'PRT': 'PT', 'SWE': 'SE'}

URL = {
    'jst': 'https://www.macrohistory.net/app/download/9834512569/JSTdatasetR6.xlsx',
    'boe': 'https://www.bankofengland.co.uk/-/media/boe/files/statistics/research-datasets/a-millennium-of-macroeconomic-data-for-the-uk.xlsx',
    'nb_hpi': 'https://www.norges-bank.no/globalassets/upload/hms/data/hmfs-houseprice-indices-norway_1819-2023.xlsx',
    'nb_cpi': 'https://www.norges-bank.no/globalassets/upload/hms/data/cpi.xlsx',
    'friggit_fr': 'https://www.igedd.developpement-durable.gouv.fr/IMG/xls/valeur-immobilier-depuis-1800_cle0a1c56.xls',
    'friggit_paris1200': 'https://www.igedd.developpement-durable.gouv.fr/IMG/xls/prix-immo-paris-1200-2012_cle2f2d1a.xls',
    'ams': 'https://drive.google.com/file/d/1d5nOAuyFcD7KhGrgRj3jhlvAgvEfCXt0/view',
    'rfs': 'https://drive.google.com/file/d/1u-cYs7TiB6-rEhcDqCiGkfXsHdP9mWx1/view',
    'abildgren': 'https://drive.google.com/file/d/1dJVn_FvHVDYbLFha4fuCa0c71fqa5PSK/view',
    'bvc': 'https://bvc.dk/media/scfgcxa2/bvc-boligprisindeks.xlsx',
    'riks_sthlm3': 'https://www.riksbank.se/globalassets/media/forskning/monetar-statistik/volym-3/volumeiiich8realestate.xlsx',
    'riks_sthlm2': 'https://www.riksbank.se/globalassets/media/forskning/monetar-statistik/volym2/volumeiich3realestatepricesstockholm.xls',
    'riks_gbg': 'https://www.riksbank.se/globalassets/media/forskning/monetar-statistik/volym2/volumeiich2realestatepricesgothenburg.xls',
    'riks_cpi': 'https://www.riksbank.se/globalassets/media/forskning/monetar-statistik/volym1/volumeich8consumerpriceindex.xls',
    'bis_spp': 'https://data.bis.org/static/bulk/WS_SPP_csv_flat.zip',
    'bis_dpp': 'https://data.bis.org/static/bulk/WS_DPP_csv_flat.zip',
    'knoll': 'https://www.moritzschularick.com/app/download/12556519299/NoPriceLikeHome.zip.zip',
}

frames = []  # list of (file_key, DataFrame)


def add(file_key, cc, geography, period, date, freq, source, stype, value, base, unit, deflator, sid, url):
    df = pd.DataFrame({
        'country_code': cc, 'country': ISO[cc], 'geography': geography, 'period': period, 'date': date,
        'frequency': freq, 'source': source, 'series_type': stype, 'value': value, 'base_period': base,
        'unit': unit, 'deflator': deflator, 'source_series_id': sid, 'source_url': url})
    df = df[pd.to_numeric(df['value'], errors='coerce').notna()]
    frames.append((file_key, df))


def annual(file_key, cc, geography, years, source, stype, values, base, unit, deflator, sid, url):
    years = pd.Series(years).astype(int).values
    add(file_key, cc, geography, [str(y) for y in years], [f'{y}-01-01' for y in years], 'annual',
        source, stype, pd.to_numeric(pd.Series(values), errors='coerce').values, base, unit, deflator, sid, url)


def rebase(values, years, base_year):
    values = pd.Series(pd.to_numeric(pd.Series(values), errors='coerce').values, index=pd.Series(years).astype(int).values)
    if base_year in values.index and pd.notna(values.loc[base_year]):
        return values.values / float(values.loc[base_year]) * 100.0
    return values.values


# ---------------------------------------------------------------- JST R6
jst = pd.read_excel(os.path.join(RAW, 'JSTdatasetR6.xlsx'))
SRC_JST = 'Jorda-Schularick-Taylor Macrohistory Database R6 (2022)'
for iso3, cc in JST_ISO.items():
    g = jst[jst.iso == iso3].sort_values('year')
    yrs = g.year.astype(int)
    annual(cc, cc, 'national', yrs, SRC_JST, 'nominal_index', g.hpnom, '1990=100', 'index', '', 'hpnom', URL['jst'])
    annual(cc, cc, 'national', yrs, SRC_JST, 'deflator', g.cpi, '1990=100', 'index', '', 'cpi', URL['jst'])
    both = g.hpnom.notna() & g.cpi.notna()
    real = (g.hpnom / g.cpi) * 100.0  # both 1990=100 -> real 1990=100
    annual(cc, cc, 'national', yrs[both], SRC_JST, 'real_index_derived', real[both], '1990=100',
           'index', 'JST cpi (consumer prices, 1990=100)', 'hpnom/cpi', URL['jst'])

# ---------------------------------------------------------------- Knoll, Schularick & Steger (AER 2017) replication data
kn = pd.read_stata(os.path.join(RAW, 'knoll', '20150501_data', 'KSS_NPLH_FiguresTables', 'data', 'NPLH.dta'))
SRC_KNOLL = 'Knoll, Schularick & Steger (2017, AER) No Price Like Home, AER replication package'
KN_ISO = {'BEL': 'BE', 'CHE': 'CH', 'DEU': 'DE', 'DNK': 'DK', 'FIN': 'FI', 'FRA': 'FR',
          'GBR': 'GB', 'NLD': 'NL', 'NOR': 'NO', 'SWE': 'SE'}
for iso3, cc in KN_ISO.items():
    g = kn[kn.iso == iso3].sort_values('year')
    yrs = g.year.astype(int)
    annual(cc, cc, 'national', yrs, SRC_KNOLL, 'nominal_index', g.hpnom, '1990=100', 'index', '', 'NPLH.dta hpnom', URL['knoll'])
    annual(cc, cc, 'national', yrs, SRC_KNOLL, 'deflator', g.cpi, '1990=100', 'index', '', 'NPLH.dta cpi', URL['knoll'])
    both = g.hpnom.notna() & g.cpi.notna()
    real = (g.hpnom / g.cpi) * 100.0  # both 1990=100 -> real 1990=100
    annual(cc, cc, 'national', yrs[both], SRC_KNOLL, 'real_index_derived', real[both], '1990=100',
           'index', 'NPLH cpi (consumer prices, 1990=100)', 'NPLH.dta hpnom/cpi', URL['knoll'])

# ---------------------------------------------------------------- BoE millennium (UK)
boe = pd.read_excel(os.path.join(RAW, 'boe_millennium.xlsx'), sheet_name='A32. Property prices & rent', header=None)
y = pd.to_numeric(boe[0], errors='coerce')
boe = boe[y.notna()].copy(); boe['year'] = y[y.notna()].astype(int)
SRC_BOE = "Bank of England, A Millennium of Macroeconomic Data for the UK v3.1"
a1 = pd.read_excel(os.path.join(RAW, 'boe_millennium.xlsx'), sheet_name='A1. Headline series', header=None)
y1 = pd.to_numeric(a1[0], errors='coerce')
a1 = a1[y1.notna()].copy(); a1['year'] = y1[y1.notna()].astype(int)
from openpyxl.utils import column_index_from_string as ci
cpi_uk = pd.to_numeric(a1[ci('AO') - 1], errors='coerce')
cpi_map = pd.Series(cpi_uk.values, index=a1['year'].values)

boe_cols = [
    (12, 'national', 'A32 col M: composite house price index (Jan 2015=100); building-cost proxy before 1895', 'Jan 2015=100'),
    (3, 'national', 'A32 col D: house price index, Knoll et al. (2017)', '1990=100'),
    (7, 'national', 'A32 col H: index of house prices, Holmans', '1970=100'),
    (1, 'city: London', 'A32 col B: London house price index, Samy (2015) hedonic Fisher', '1895=100'),
    (2, 'city: London', 'A32 col C: London house price index, Samy (2015) hedonic Fisher', '1920=100'),
]
for col, geo, sid, base in boe_cols:
    v = pd.to_numeric(boe[col], errors='coerce')
    key = 'GB_London' if geo.startswith('city') else 'GB'
    annual(key, 'GB', geo, boe.year, SRC_BOE, 'nominal_index', v, base, 'index', '', sid, URL['boe'])
    c = boe.year.map(cpi_map)
    m = v.notna() & c.notna()
    if m.any():
        r = v[m] / c[m]
        rr = rebase(r, boe.year[m], 1990)
        base_lbl = '1990=100' if 1990 in set(boe.year[m]) else 'not rebased'
        annual(key, 'GB', geo, boe.year[m], SRC_BOE, 'real_index_derived', rr, base_lbl, 'index',
               'BoE Millennium A1 col AO: consumer price index (2015=100)', sid + ' / CPI', URL['boe'])
# UK CPI itself
m = cpi_uk.notna()
annual('GB', 'GB', 'national', a1.year[m], SRC_BOE, 'deflator', cpi_uk[m], '2015=100', 'index', '',
       'A1 col AO / A47 col D: consumer price index (preferred measure)', URL['boe'])

# ---------------------------------------------------------------- Norges Bank (Norway)
nb = pd.read_excel(os.path.join(RAW, 'nb_houseprice_1819_2023.xlsx'), sheet_name='Composite HPIs', header=None)
y = pd.to_numeric(nb[0], errors='coerce'); nb = nb[y.notna()].copy(); nb['year'] = y[y.notna()].astype(int)
nbc = pd.read_excel(os.path.join(RAW, 'nb_cpi.xlsx'), sheet_name='p1_c3_table_14', header=None)
y = pd.to_numeric(nbc[0], errors='coerce'); nbc = nbc[y.notna()].copy(); nbc['year'] = y[y.notna()].astype(int)
cpi_no = pd.Series(pd.to_numeric(nbc[1], errors='coerce').values, index=nbc.year.values)
SRC_NB = 'Norges Bank Historical Monetary and Financial Statistics (HMFS)'
nb_cols = [(1, 'national', 'NO', 'Composite HPIs col B: Total (country average, break adjusted 1997)'),
           (2, 'city: Oslo', 'NO_Oslo', 'Composite HPIs col C: Oslo'),
           (3, 'city: Bergen', 'NO_Bergen', 'Composite HPIs col D: Bergen'),
           (4, 'city: Trondheim', 'NO_Trondheim', 'Composite HPIs col E: Trondheim'),
           (5, 'city: Kristiansand', 'NO_Kristiansand', 'Composite HPIs col F: Kristiansand')]
for col, geo, key, sid in nb_cols:
    v = pd.to_numeric(nb[col], errors='coerce')
    annual(key, 'NO', geo, nb.year, SRC_NB, 'nominal_index', v, '1912=100', 'index', '', sid, URL['nb_hpi'])
    c = nb.year.map(cpi_no)
    m = v.notna() & c.notna()
    r = v[m] / c[m]
    rr = rebase(r, nb.year[m], 1912)
    annual(key, 'NO', geo, nb.year[m], SRC_NB, 'real_index_derived', rr, '1912=100', 'index',
           'Norges Bank HMFS CPI annual (2015=100), Grytten/Klovland/SSB composite', sid + ' / CPI', URL['nb_hpi'])
m = pd.Series(cpi_no.values).notna().values
annual('NO', 'NO', 'national', nbc.year[m], SRC_NB, 'deflator', cpi_no.values[m], '2015=100', 'index', '',
       'cpi.xlsx sheet p1_c3_table_14: CPI annual average', URL['nb_cpi'])

# ---------------------------------------------------------------- Friggit / CGEDD-IGEDD (France, Paris)
fr = pd.read_excel(os.path.join(RAW, 'igedd_valeur-immobilier-depuis-1800_cle0a1c56.xls'), header=None)
yrs = pd.to_numeric(fr.iloc[15, 3:], errors='coerce')
def frow(i):
    return pd.Series(pd.to_numeric(fr.iloc[i, 3:], errors='coerce').values, index=yrs.values).dropna()
cpi_fr = frow(18); nom_fr = frow(35); nom_paris = frow(36)
SRC_FR = 'Friggit / CGEDD-IGEDD, long series of annual values since 1800'
for s, geo, key, sid in [(nom_fr, 'national', 'FR', 'Series row "Home price index, France (EUR, basis 2000)"'),
                         (nom_paris, 'city: Paris', 'FR_Paris', 'Series row "Home price index, Paris (EUR, basis 2000)"')]:
    annual(key, 'FR', geo, s.index, SRC_FR, 'nominal_index', s.values, '2000=1', 'index', '', sid, URL['friggit_fr'])
    c = cpi_fr.reindex(s.index)
    m = c.notna()
    r = s[m] / c[m]
    annual(key, 'FR', geo, s.index[m], SRC_FR, 'real_index_derived', r.values * 1.0, '2000=1', 'index',
           'Friggit CPI France (EUR, basis 2000)', sid + ' / CPI', URL['friggit_fr'])
annual('FR', 'FR', 'national', cpi_fr.index, SRC_FR, 'deflator', cpi_fr.values, '2000=1', 'index', '',
       'Series row "Consumer price index (EUR, basis 2000)"', URL['friggit_fr'])

p12 = pd.read_excel(os.path.join(RAW, 'igedd_prix-immo-paris-1200-2012_cle2f2d1a.xls'), sheet_name='Données - data', header=None)
p12 = p12.iloc[4:816].copy()
p12 = p12[pd.to_numeric(p12[0], errors='coerce').notna()]
p12['year'] = pd.to_numeric(p12[0]).astype(int)
SRC_P12 = 'Friggit / CGEDD-IGEDD, home prices in Paris since 1200 (constant currency)'
cpi_p = pd.to_numeric(p12[1], errors='coerce')
annual('FR_Paris', 'FR', 'city: Paris', p12.year, SRC_P12, 'deflator', cpi_p, '2000=1', 'index', '',
       'Consumer price index (spliced d\'Avenel/Villa/Chabert/Levy-Leboyer/INSEE)', URL['friggit_paris1200'])
for col, sid in [(2, "D'Avenel 1200-1789 (constant currency)"),
                 (3, 'Duon 1790-1840 centre of Paris, before adjustment for aging (constant currency)'),
                 (4, "1840-2012 before Duon's adjustment for aging (constant currency)"),
                 (5, "1840-2012 after Duon's adjustment for aging (constant currency)")]:
    v = pd.to_numeric(p12[col], errors='coerce')
    annual('FR_Paris', 'FR', 'city: Paris', p12.year, SRC_P12, 'real_index_official', v, '2000=1', 'index',
           'Friggit CPI (2000=1), as used by the author', sid, URL['friggit_paris1200'])
    m = v.notna() & cpi_p.notna()
    annual('FR_Paris', 'FR', 'city: Paris', p12.year[m], SRC_P12, 'nominal_index', v[m] * cpi_p[m],
           '2000=1 (constant-currency basis) x CPI(2000=1)', 'index', '', sid + ' x CPI', URL['friggit_paris1200'])

# ---------------------------------------------------------------- Amsterdam (Korevaar, Eichholtz & Francke)
am = pd.read_excel(os.path.join(RAW, 'amsterdam_index_1620_2019.xlsx'), sheet_name='Data')
SRC_AMS = 'Korevaar, Eichholtz & Francke (2021, ESB), Amsterdam house price index 1620-2019 (Herengracht-based)'
annual('NL_Amsterdam_Herengracht', 'NL', 'city: Amsterdam (Herengracht and city-wide sources)', am.Year, SRC_AMS,
       'nominal_index', am.HousePriceIndex, 'not stated in file (index level)', 'index', '', 'HousePriceIndex', URL['ams'])
annual('NL_Amsterdam_Herengracht', 'NL', 'city: Amsterdam (Herengracht and city-wide sources)', am.Year, SRC_AMS,
       'real_index_official', am.RealHousePriceIndex, 'not stated in file (index level)', 'index',
       'CPI column in same file', 'RealHousePriceIndex', URL['ams'])
annual('NL_Amsterdam_Herengracht', 'NL', 'city: Amsterdam (Herengracht and city-wide sources)', am.Year, SRC_AMS,
       'deflator', am.CPI, 'not stated in file', 'index', '', 'CPI', URL['ams'])

# ---------------------------------------------------------------- RFS 2021 headline (Paris 1809-1943, Amsterdam 1900-1979)
rfs = pd.read_excel(os.path.join(RAW, 'korevaar', '1u-cYs7TiB6-rEhcDqCiGkfXsHdP9mWx1'), sheet_name='Headline Series')
SRC_RFS = 'Eichholtz, Korevaar, Lindenthal & Tallec (2021, RFS), headline series'
for city, key in [('Paris', 'FR_Paris'), ('Amsterdam', 'NL_Amsterdam_Herengracht')]:
    g = rfs[rfs.City == city].sort_values('Year')
    geo = f'city: {city}'
    annual(key, 'FR' if city == 'Paris' else 'NL', geo, g.Year, SRC_RFS, 'nominal_index', g.HPI,
           'Paris 1809=100' if city == 'Paris' else 'not stated', 'index', '', f'{city} HPI', URL['rfs'])
    annual(key, 'FR' if city == 'Paris' else 'NL', geo, g.Year, SRC_RFS, 'deflator', g.CPI, 'not stated', 'index', '',
           f'{city} CPI', URL['rfs'])
    m = g.HPI.notna() & g.CPI.notna()
    r = g.HPI[m] / g.CPI[m]
    by = 1900 if (g.Year == 1900).any() else int(g.Year.min())
    annual(key, 'FR' if city == 'Paris' else 'NL', geo, g.Year[m], SRC_RFS, 'real_index_derived', rebase(r, g.Year[m], by),
           f'{by}=100', 'index', f'{city} CPI (same file)', f'{city} HPI / CPI', URL['rfs'])

# ---------------------------------------------------------------- Abildgren (Denmark)
ab = pd.read_excel(os.path.join(RAW, 'abildgren', 'Abildgren_Charts - Part 1.xls'), sheet_name='D020', header=None)
y = pd.to_numeric(ab[0], errors='coerce'); ab = ab[y.notna()].copy(); ab['year'] = y[y.notna()].astype(int)
SRC_AB = 'Abildgren (2017/2024), A Chart & Data Book on the Monetary and Financial History of Denmark'
annual('DK', 'DK', 'national', ab.year, SRC_AB, 'nominal_index', pd.to_numeric(ab[6]), '2006=100', 'index', '',
       'D020 S030A: House price index, nationwide (one-family houses)', URL['abildgren'])
annual('DK', 'DK', 'national', ab.year, SRC_AB, 'real_index_official', pd.to_numeric(ab[1]), 'not stated (chart col.)', 'index',
       'D020 S032A: consumer price index, total', 'D020 chart col. B: Inflation-adjusted real property prices, one-family houses', URL['abildgren'])
annual('DK', 'DK', 'national', ab.year, SRC_AB, 'deflator', pd.to_numeric(ab[9]), '1980=100', 'index', '',
       'D020 S032A: Consumer price index, total', URL['abildgren'])
ab90 = pd.read_excel(os.path.join(RAW, 'abildgren', 'Abildgren_Charts - Part 1.xls'), sheet_name='D090', header=None)
y = pd.to_numeric(ab90[0], errors='coerce'); ab90 = ab90[y.notna()].copy(); ab90['year'] = y[y.notna()].astype(int)
for col, geo, key, sid in [(7, 'city: Copenhagen City', 'DK_Copenhagen', 'D090 S165A: House price index, Copenhagen City'),
                           (8, 'city: Copenhagen Suburban', 'DK_Copenhagen', 'D090 S166A: House price index, Copenhagen Suburban')]:
    annual(key, 'DK', geo, ab90.year, SRC_AB, 'nominal_index', pd.to_numeric(ab90[col]), '2006=100', 'index', '', sid, URL['abildgren'])

# ---------------------------------------------------------------- BVC (Denmark) real long indices
bvc = pd.read_excel(os.path.join(RAW, 'bvc-boligprisindeks.xlsx'), sheet_name='Lange indeks', header=None)
for dc in (0, 5, 13):
    bvc[f'dt{dc}'] = pd.to_datetime(bvc[dc], errors='coerce')
SRC_BVC = 'Boligokonomisk Videncenter (BVC), historical Danish house price indices (Danske Boligprisindeks 1938-2017)'
def bvc_freq(dts):
    dts = pd.Series(dts).reset_index(drop=True)
    out = []
    for i, d in enumerate(dts):
        if d.month == 7 and d.day == 1 and i < len(dts) - 1 and dts[i + 1].year == d.year + 1 and dts[i + 1].month == 7:
            out.append('annual')
        elif d.month == 7 and d.day == 1 and i > 0 and dts[i - 1].year == d.year - 1 and dts[i - 1].month == 7:
            out.append('annual')
        elif d.month in (4, 10) and d.day == 1:
            out.append('semiannual')
        else:
            out.append('quarterly')
    return out
bvc_series = [(1, 0, 'national', 'DK', '1938', 'Lange indeks: real price index, single-family houses from 1938, whole country'),
              (2, 0, 'city: Copenhagen+Frederiksberg', 'DK_Copenhagen', '1938', 'Lange indeks: real price index, single-family houses from 1938, Copenhagen+Frederiksberg'),
              (6, 5, 'national', 'DK', '1950', 'Lange indeks: real price index, single-family houses from 1950, whole country'),
              (14, 13, 'national', 'DK', '1973', 'Lange indeks: real price index, owner-occupied flats from 1973, whole country')]
for col, dcol, geo, key, start, sid in bvc_series:
    blk = bvc[bvc[f'dt{dcol}'].notna() & pd.to_numeric(bvc[col], errors='coerce').notna()]
    dts = blk[f'dt{dcol}']
    freqs = bvc_freq(dts)
    v = pd.to_numeric(blk[col], errors='coerce')
    periods = []
    for d, f in zip(dts, freqs):
        if f == 'annual':
            periods.append(str(d.year))
        elif f == 'semiannual':
            periods.append(f'{d.year}-H{1 if d.month <= 6 else 2}')
        else:
            periods.append(f'{d.year}-Q{(d.month - 1) // 3 + 1}')
    add(key, 'DK', geo, periods, [d.strftime('%Y-%m-%d') for d in dts], freqs, SRC_BVC, 'real_index_official',
        v.values, f'{start}=100', 'index', 'Danish consumer price index (per BVC)', sid, URL['bvc'])

# ---------------------------------------------------------------- Riksbank (Sweden / Stockholm / Gothenburg)
st3 = pd.read_excel(os.path.join(RAW, 'riksbank', 'volumeiiich8realestate.xlsx'), sheet_name='Table III A8.1', header=None)
y = pd.to_numeric(st3[0], errors='coerce'); st3 = st3[y.notna()].copy(); st3['year'] = y[y.notna()].astype(int)
SRC_ST3 = 'Sveriges Riksbank, Historical Monetary and Financial Statistics for Sweden vol. III, ch. 8 (Stockholm house price index 1420-2021)'
annual('SE_Stockholm', 'SE', 'city: Stockholm', st3.year, SRC_ST3, 'nominal_index', pd.to_numeric(st3[6]), '1730=100', 'index', '',
       'Table III A8.1 col G: full nominal series 1420-2021', URL['riks_sthlm3'])
annual('SE_Stockholm', 'SE', 'city: Stockholm', st3.year, SRC_ST3, 'real_index_official', pd.to_numeric(st3[7]), 'not stated in sheet', 'index',
       'Swedish CPI (Edvinsson & Soderberg, Riksbank vol. I ch. 8)', 'Table III A8.1 col H: real prices 1420-2021', URL['riks_sthlm3'])
for col, lab in [(1, '1420-1600'), (2, '1600-1730'), (3, '1730-1875'), (4, '1875-1957'), (5, '1957-2021')]:
    annual('SE_Stockholm', 'SE', 'city: Stockholm', st3.year, SRC_ST3, 'nominal_index', pd.to_numeric(st3[col]), '1730=100', 'index', '',
           f'Table III A8.1 segment {lab} (component of full series)', URL['riks_sthlm3'])

st2 = pd.read_excel(os.path.join(RAW, 'riksbank', 'volumeiich3realestatepricesstockholm.xls'), sheet_name='Table II.A3.4', header=None)
y = pd.to_numeric(st2[0], errors='coerce'); st2 = st2[y.notna()].copy(); st2['year'] = y[y.notna()].astype(int)
SRC_ST2 = 'Sveriges Riksbank, Historical Monetary Statistics for Sweden vol. II, ch. 3 (Soderberg, Blondal, Edvinsson)'
annual('SE_Stockholm', 'SE', 'city: Stockholm', st2.year, SRC_ST2, 'nominal_index', pd.to_numeric(st2[2]), 'see sheet (Table II.A3.4)', 'index', '',
       'Table II.A3.4: nominal price index residential property', URL['riks_sthlm2'])
annual('SE_Stockholm', 'SE', 'city: Stockholm', st2.year, SRC_ST2, 'real_index_official', pd.to_numeric(st2[3]), 'see sheet (Table II.A3.4)', 'index',
       'CPI in same table', 'Table II.A3.4: real price index residential property', URL['riks_sthlm2'])

a35 = pd.read_excel(os.path.join(RAW, 'riksbank', 'volumeiich3realestatepricesstockholm.xls'), sheet_name='Table II.A3.5', header=None)
y = pd.to_numeric(a35[0], errors='coerce'); a35 = a35[y.notna()].copy(); a35['year'] = y[y.notna()].astype(int)
for col, geo, key, sid in [(5, 'national', 'SE', 'Table II.A3.5: Sweden, houses (1957=100)'),
                           (6, 'national', 'SE', 'Table II.A3.5: Sweden, apartment buildings (1957=100)'),
                           (1, 'city: Stockholm', 'SE_Stockholm', 'Table II.A3.5: Stockholm, houses (1957=100)'),
                           (2, 'city: Stockholm', 'SE_Stockholm', 'Table II.A3.5: Stockholm, apartment buildings (1957=100)'),
                           (3, 'city: Gothenburg', 'SE_Gothenburg', 'Table II.A3.5: Goteborg, houses (1957=100)'),
                           (4, 'city: Gothenburg', 'SE_Gothenburg', 'Table II.A3.5: Goteborg, apartment buildings (1957=100)')]:
    annual(key, 'SE', geo, a35.year, SRC_ST2, 'nominal_index', pd.to_numeric(a35[col]), '1957=100', 'index', '', sid, URL['riks_sthlm2'])

gb = pd.read_excel(os.path.join(RAW, 'riksbank', 'volumeiich2realestatepricesgothenburg.xls'), sheet_name='Table II.A2.2', header=None)
y = pd.to_numeric(gb[0], errors='coerce'); gb = gb[y.notna()].copy(); gb['year'] = y[y.notna()].astype(int)
SRC_GB = 'Sveriges Riksbank, Historical Monetary Statistics for Sweden vol. II, ch. 2 (Bohlin), Goteborg'
annual('SE_Gothenburg', 'SE', 'city: Gothenburg', gb.year, SRC_GB, 'nominal_index', pd.to_numeric(gb[7]), '1912=100', 'index', '',
       'Table II.A2.2: price index, residential properties (sales-price/appraisal-ratio based)', URL['riks_gbg'])
gb3 = pd.read_excel(os.path.join(RAW, 'riksbank', 'volumeiich2realestatepricesgothenburg.xls'), sheet_name='Table II.A2.3', header=None)
y = pd.to_numeric(gb3[0], errors='coerce'); gb3 = gb3[y.notna()].copy(); gb3['year'] = y[y.notna()].astype(int)
annual('SE_Gothenburg', 'SE', 'city: Gothenburg', gb3.year, SRC_GB, 'nominal_index', pd.to_numeric(gb3[1]), '1875=100', 'index', '',
       "Table II.A2.3: repeat-sales index, Bailey et al. method", URL['riks_gbg'])
annual('SE_Gothenburg', 'SE', 'city: Gothenburg', gb3.year, SRC_GB, 'nominal_index', pd.to_numeric(gb3[2]), '1875=100', 'index', '',
       "Table II.A2.3: repeat-sales index, Case & Shiller method", URL['riks_gbg'])

rc = pd.read_excel(os.path.join(RAW, 'riksbank', 'volumeich8consumerpriceindex.xls'), sheet_name='Table I.A8.1', header=None)
y = pd.to_numeric(rc[0], errors='coerce'); rc = rc[y.notna()].copy(); rc['year'] = y[y.notna()].astype(int)
SRC_RC = 'Sveriges Riksbank, Historical Monetary Statistics for Sweden vol. I, ch. 8 (CPI 1290-)'
cpi_se = pd.to_numeric(rc[2], errors='coerce')
annual('SE', 'SE', 'national', rc.year, SRC_RC, 'deflator', cpi_se, '1914=100', 'index (currency-unit adjusted by source)', '',
       'Table I.A8.1: inflation index 1914=100', URL['riks_cpi'])
cpi_se_map = pd.Series(cpi_se.values, index=rc.year.values)
# derive real for Gothenburg nominal price index (Bohlin) using Riksbank CPI
v = pd.to_numeric(gb[7], errors='coerce'); c = gb.year.map(cpi_se_map); m = v.notna() & c.notna()
annual('SE_Gothenburg', 'SE', 'city: Gothenburg', gb.year[m], SRC_GB + ' + Riksbank CPI', 'real_index_derived',
       rebase(v[m] / c[m], gb.year[m], 1912), '1912=100', 'index', 'Riksbank CPI vol. I ch. 8 (1914=100, re-based effect removed by rebasing)',
       'Table II.A2.2 price index / Riksbank CPI', URL['riks_gbg'])
# Sweden national 1957-2012 houses and apartments
for col, sid in [(5, 'Table II.A3.5: Sweden, houses (1957=100)'), (6, 'Table II.A3.5: Sweden, apartment buildings (1957=100)')]:
    v = pd.to_numeric(a35[col], errors='coerce'); c = a35.year.map(cpi_se_map); m = v.notna() & c.notna()
    annual('SE', 'SE', 'national', a35.year[m], SRC_ST2 + ' + Riksbank CPI', 'real_index_derived',
           rebase(v[m] / c[m], a35.year[m], 1957), '1957=100', 'index', 'Riksbank CPI vol. I ch. 8', sid + ' / CPI', URL['riks_sthlm2'])

# ---------------------------------------------------------------- BIS
def qdate(tp):
    tp = str(tp)
    m = re.match(r'^(\d{4})-Q([1-4])$', tp)
    if m:
        return f'{m.group(1)}-{(int(m.group(2)) - 1) * 3 + 1:02d}-01', 'quarterly'
    m = re.match(r'^(\d{4})-(\d{2})$', tp)
    if m:
        return f'{m.group(1)}-{m.group(2)}-01', 'monthly'
    m = re.match(r'^(\d{4})$', tp)
    if m:
        return f'{m.group(1)}-01-01', 'annual'
    return None, None

spp = pd.read_csv(os.path.join(RAW, 'bis', 'WS_SPP_csv_flat.csv'), dtype=str).fillna('')
spp['cc'] = spp['REF_AREA:Reference area'].str[:2]
spp = spp[spp.cc.isin(ISO) & spp['UNIT_MEASURE:Unit of measure'].str.startswith('628') & (spp['OBS_VALUE:Observation Value'] != '')]
SRC_BIS_SPP = 'BIS selected residential property prices (WS_SPP), incl. long back-cast series'
for cc, g in spp.groupby('cc'):
    for val, st in [('N: Nominal', 'nominal_index'), ('R: Real', 'real_index_official')]:
        gg = g[g['VALUE:Value'] == val]
        if gg.empty:
            continue
        dq = gg['TIME_PERIOD:Time period or range'].map(qdate)
        add(cc, cc, 'national', gg['TIME_PERIOD:Time period or range'].values, [d[0] for d in dq], 'quarterly',
            SRC_BIS_SPP, st, pd.to_numeric(gg['OBS_VALUE:Observation Value']).values, '2010=100', 'index',
            'BIS CPI deflation' if st == 'real_index_official' else '',
            f'Q.{cc}.{val[0]}.628', URL['bis_spp'])

dpp = pd.read_csv(os.path.join(RAW, 'bis', 'WS_DPP_csv_flat.csv'), dtype=str).fillna('')
dpp = dpp[(dpp['REF_AREA:Reference area'] == 'NO: Norway') & (dpp['PRICED_UNIT:Priced unit'] == '0: Per dwelling')
          & (dpp['FREQ:Frequency'] == 'A: Annual') & (dpp['TIME_PERIOD:Time period or range'] != '')
          & (dpp['OBS_VALUE:Observation Value'] != '')]
SRC_BIS_DPP = 'BIS detailed residential property prices (WS_DPP), Norway long annual series (Norges Bank/Eitrheim & Erlandsen)'
g = dpp[dpp['COVERED_AREA:Covered area'] == '0: Whole country']
annual('NO', 'NO', 'national', g['TIME_PERIOD:Time period or range'].astype(int), SRC_BIS_DPP, 'nominal_index',
       pd.to_numeric(g['OBS_VALUE:Observation Value']), '1912=100', 'index', '',
       'WS_DPP NO whole country per dwelling annual', URL['bis_dpp'])

# ---------------------------------------------------------------- write
out = {}
for key, df in frames:
    out.setdefault(key, []).append(df)
names = {cc: f'{cc}_{name.replace(" ", "_")}' for cc, name in ISO.items()}
names.update({
    'BE': 'BE_Belgium', 'CH': 'CH_Switzerland', 'DE': 'DE_Germany', 'DK': 'DK_Denmark', 'ES': 'ES_Spain',
    'FI': 'FI_Finland', 'FR': 'FR_France', 'GB': 'GB_United_Kingdom', 'IE': 'IE_Ireland', 'IT': 'IT_Italy',
    'NL': 'NL_Netherlands', 'NO': 'NO_Norway', 'PT': 'PT_Portugal', 'SE': 'SE_Sweden',
})
summary = []
for key, dfs in out.items():
    df = pd.concat(dfs, ignore_index=True)
    df['value'] = pd.to_numeric(df['value'])
    df = df.sort_values(['geography', 'source', 'source_series_id', 'series_type', 'date']).reset_index(drop=True)
    fname = names.get(key, key) + '.csv'
    df.to_csv(os.path.join(BASE, fname), index=False, columns=COLS)
    for (geo, src, sid, st), g in df.groupby(['geography', 'source', 'source_series_id', 'series_type']):
        summary.append({'file': fname, 'country_code': g.country_code.iloc[0], 'geography': geo, 'source': src,
                        'source_series_id': sid, 'series_type': st, 'frequency': '/'.join(sorted(g.frequency.unique())),
                        'start': g.period.iloc[0], 'end': g.period.iloc[-1], 'n_obs': len(g)})
summ = pd.DataFrame(summary)
summ.to_csv(os.path.join(BASE, 'coverage_summary.csv'), index=False)
pd.set_option('display.width', 250); pd.set_option('display.max_colwidth', 60); pd.set_option('display.max_rows', 500)
print(summ.to_string())
