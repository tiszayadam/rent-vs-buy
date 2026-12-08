"""Build eurozone real/nominal house price index CSVs from downloaded raw files."""
import re, os
import numpy as np
import pandas as pd

BASE = '/workspace/european-home-prices/eurozone'
RAW = f'{BASE}/raw'

COUNTRIES = [
    ('AT', 'Austria'), ('BE', 'Belgium'), ('BG', 'Bulgaria'), ('HR', 'Croatia'), ('CY', 'Cyprus'),
    ('EE', 'Estonia'), ('FI', 'Finland'), ('FR', 'France'), ('DE', 'Germany'), ('GR', 'Greece'),
    ('IE', 'Ireland'), ('IT', 'Italy'), ('LV', 'Latvia'), ('LT', 'Lithuania'), ('LU', 'Luxembourg'),
    ('MT', 'Malta'), ('NL', 'Netherlands'), ('PT', 'Portugal'), ('SK', 'Slovakia'), ('SI', 'Slovenia'),
    ('ES', 'Spain'), ('EA', 'Euro area'),
]
CNAME = dict(COUNTRIES)
ISO3 = {'EA':'EA','AUT':'AT','BEL':'BE','BGR':'BG','HRV':'HR','CYP':'CY','EST':'EE','FIN':'FI','FRA':'FR','DEU':'DE',
        'GRC':'GR','IRL':'IE','ITA':'IT','LVA':'LV','LTU':'LT','LUX':'LU','MLT':'MT','NLD':'NL','PRT':'PT',
        'SVK':'SK','SVN':'SI','ESP':'ES','EL':'GR','XM':'EA','U2':'EA'}

URL = {
    'prc_hpi_q': 'https://ec.europa.eu/eurostat/databrowser/view/prc_hpi_q/default/table',
    'prc_hpi_a': 'https://ec.europa.eu/eurostat/databrowser/view/prc_hpi_a/default/table',
    'tipsho10': 'https://ec.europa.eu/eurostat/databrowser/view/tipsho10/default/table',
    'tipsho20': 'https://ec.europa.eu/eurostat/databrowser/view/tipsho20/default/table',
    'tipsho30': 'https://ec.europa.eu/eurostat/databrowser/view/tipsho30/default/table',
    'prc_hicp_minr': 'https://ec.europa.eu/eurostat/databrowser/view/prc_hicp_minr/default/table',
    'oecd_an': 'https://data-explorer.oecd.org/vis?df[ds]=dsDisseminateFinalDMZ&df[id]=DSD_AN_HOUSE_PRICES%40DF_HOUSE_PRICES',
    'oecd_rhpi': 'https://data-explorer.oecd.org/vis?df[ds]=dsDisseminateFinalDMZ&df[id]=DSD_RHPI%40DF_RHPI_ALL',
    'oecd_prices': 'https://data-explorer.oecd.org/vis?df[ds]=dsDisseminateFinalDMZ&df[id]=DSD_PRICES%40DF_PRICES_ALL',
    'bis_spp': 'https://data.bis.org/topics/RPP/data (bulk: https://data.bis.org/static/bulk/WS_SPP_csv_flat.zip)',
    'bis_dpp': 'https://data.bis.org/topics/RPP/data (bulk: https://data.bis.org/static/bulk/WS_DPP_csv_flat.zip)',
    'ecb_resr': 'https://data.ecb.europa.eu/data/datasets/RESR',
}

COLS = ['country_code','country','period','date','frequency','source','series_type','value','base_period',
        'unit','deflator','source_series_id','source_url','series_description']

def parse_period(p):
    """Return (period_label, date, freq) from SDMX time strings."""
    p = str(p).strip()
    m = re.fullmatch(r'(\d{4})-Q([1-4])', p)
    if m:
        y, q = int(m.group(1)), int(m.group(2))
        return f'{y}Q{q}', f'{y}-{(q-1)*3+1:02d}-01', 'Q'
    m = re.fullmatch(r'(\d{4})-(\d{2})', p)
    if m:
        return f'{m.group(1)}-{m.group(2)}', f'{m.group(1)}-{m.group(2)}-01', 'M'
    m = re.fullmatch(r'(\d{4})-S([12])', p)
    if m:
        y, s = int(m.group(1)), int(m.group(2))
        return f'{y}S{s}', f'{y}-{(s-1)*6+1:02d}-01', 'S'
    m = re.fullmatch(r'(\d{4})', p)
    if m:
        return m.group(1), f'{m.group(1)}-01-01', 'A'
    return None, None, None

def mk(df, code_col, period_col, value_col, source, series_type, base, unit, series_id, url, desc, deflator=''):
    out = pd.DataFrame({
        'country_code': df[code_col].values,
        'period_raw': df[period_col].values,
        'value': pd.to_numeric(df[value_col], errors='coerce').values,
    })
    pp = out['period_raw'].map(parse_period)
    out['period'] = [x[0] for x in pp]
    out['date'] = [x[1] for x in pp]
    out['frequency'] = [x[2] for x in pp]
    out['country'] = out['country_code'].map(CNAME)
    out['source'] = source
    out['series_type'] = series_type
    out['base_period'] = base.values if isinstance(base, pd.Series) else base
    out['unit'] = unit.values if isinstance(unit, pd.Series) else unit
    out['deflator'] = deflator.values if isinstance(deflator, pd.Series) else deflator
    out['source_series_id'] = series_id.values if isinstance(series_id, pd.Series) else series_id
    out['source_url'] = url
    out['series_description'] = desc.values if isinstance(desc, pd.Series) else desc
    out = out[out.value.notna() & out.period.notna() & out.country_code.isin(CNAME)]
    return out.drop(columns='period_raw')

frames = []

# ---------------- Eurostat HPI quarterly / annual ----------------
PURCH = {'TOTAL': 'total (new + existing dwellings)', 'DW_NEW': 'new dwellings', 'DW_EXST': 'existing dwellings'}
for ds, base_map in [('prc_hpi_q', {'I15_Q': '2015=100', 'I25_Q': '2025=100'}),
                     ('prc_hpi_a', {'I15_A_AVG': '2015=100', 'I25_A_AVG': '2025=100'})]:
    d = pd.read_csv(f'{RAW}/eurostat_{ds}.csv', dtype=str)
    d = d[d.unit.isin(base_map) & d.OBS_VALUE.notna()].copy()
    d['c'] = d.geo.replace({'EL': 'GR'})
    d = d[d.c.isin(CNAME) | d.geo.isin(['EA21'])]
    d.loc[d.geo == 'EA21', 'c'] = 'EA'
    agg = np.where(d.geo == 'EA21', ' [Eurostat aggregate EA21 = euro area 21, fixed composition incl. Bulgaria]', '')
    d['base'] = d.unit.map(base_map)
    d['sid'] = 'ESTAT:' + ds.upper() + '.' + d.freq + '.' + d.purchase + '.' + d.unit + '.' + d.geo
    d['desc'] = 'House price index, ' + d.purchase.map(PURCH) + pd.Series(agg, index=d.index)
    frames.append(mk(d, 'c', 'TIME_PERIOD', 'OBS_VALUE', 'Eurostat', 'nominal_index', d.base, 'Index',
                     d.sid, URL[ds], d.desc))

# ---------------- Eurostat structural indicators tipsho ----------------
for ds, stype, label in [('tipsho20', 'nominal_index', 'House price index, nominal (Eurostat structural indicator)'),
                         ('tipsho10', 'real_index_official', 'House price index, deflated (Eurostat structural indicator; deflated with the national accounts household & NPISH final consumption expenditure deflator)'),
                         ('tipsho30', 'real_index_official', 'House price index, deflated, quarterly (Eurostat structural indicator; deflated with the national accounts household & NPISH final consumption expenditure deflator)')]:
    d = pd.read_csv(f'{RAW}/eurostat_{ds}.csv', dtype=str)
    base_map = {'I15_Q': '2015=100', 'I15_A_AVG': '2015=100', 'I25_Q': '2025=100', 'I25_A_AVG': '2025=100'}
    d = d[d.unit.isin(base_map) & d.OBS_VALUE.notna()].copy()
    d['c'] = d.geo.replace({'EL': 'GR'})
    d = d[d.c.isin(CNAME) | d.geo.isin(['EA21', 'EA20'])]
    d.loc[d.geo.isin(['EA21', 'EA20']), 'c'] = 'EA'
    agg = np.where(d.geo.isin(['EA21', 'EA20']), ' [Eurostat aggregate ' + d.geo + ']', '')
    d['base'] = d.unit.map(base_map)
    d['sid'] = 'ESTAT:' + ds.upper() + '.' + d.freq + '.' + d.unit + '.' + d.geo
    d['desc'] = label + pd.Series(agg, index=d.index)
    defl = 'National accounts private consumption deflator (Eurostat)' if stype == 'real_index_official' else ''
    frames.append(mk(d, 'c', 'TIME_PERIOD', 'OBS_VALUE', 'Eurostat', stype, d.base, 'Index', d.sid, URL[ds], d.desc, defl))

# ---------------- OECD analytical house prices ----------------
d = pd.read_csv(f'{RAW}/oecd_house_prices_analytical.csv', dtype=str)
d = d[d.OBS_VALUE.notna()].copy()
d['c'] = d.REF_AREA.map(ISO3)
d = d[d.c.isin(CNAME)]
meas = {
    'HPI': ('nominal_index', 'Nominal house price index (OECD analytical house prices)'),
    'RHP': ('real_index_official', 'Real house price index (OECD analytical house prices; nominal HPI deflated by the private consumption expenditure deflator)'),
    'HPI_YDH': ('price_to_income_ratio_index', 'Price-to-income ratio index (OECD analytical house prices)'),
    'HPI_RPI': ('price_to_rent_ratio_index', 'Price-to-rent ratio index (OECD analytical house prices)'),
}
for mcode, (stype, label) in meas.items():
    x = d[d.MEASURE == mcode].copy()
    x['base'] = x.BASE_PER.fillna('').map(lambda b: f'{b}=100' if b else '')
    x['sid'] = 'OECD:DSD_AN_HOUSE_PRICES@DF_HOUSE_PRICES.' + x.REF_AREA + '.' + x.FREQ + '.' + x.MEASURE + '.' + x.UNIT_MEASURE + '.' + x.ADJUSTMENT
    sa = np.where(x.ADJUSTMENT == 'S', 'seasonally adjusted', 'not seasonally adjusted')
    x['desc'] = label + ', ' + pd.Series(sa, index=x.index)
    defl = 'Private consumption expenditure deflator (OECD)' if stype == 'real_index_official' else ''
    frames.append(mk(x, 'c', 'TIME_PERIOD', 'OBS_VALUE', 'OECD', stype, x.base, 'Index', x.sid, URL['oecd_an'], x.desc, defl))

# ---------------- OECD national & regional HPI (RHPI) ----------------
d = pd.read_csv(f'{RAW}/oecd_rhpi_all.csv', dtype=str)
d = d[d.OBS_VALUE.notna() & (d.REF_AREA_TYPE == 'COU') & (d.UNIT_MEASURE == 'IX') & (d.TRANSFORMATION == '_Z')
      & d.MEASURE.isin(['RHPI', 'OHPI'])].copy()
d['c'] = d.REF_AREA.map(ISO3)
d = d[d.c.isin(CNAME)]
VIN = {'_T': 'new + existing', 'NEW': 'new', 'EXISTING': 'existing'}
DW = {'_T': 'all dwelling types', 'SINGLE_F': 'single-family', 'MULTI_F': 'multi-family'}
d['base'] = d.BASE_PER.fillna('').map(lambda b: f'{b}=100' if b else '')
d['sid'] = 'OECD:DSD_RHPI@DF_RHPI_ALL.' + d.REF_AREA_TYPE + '.' + d.REF_AREA + '.' + d.FREQ + '.' + d.MEASURE + '.' + d.UNIT_MEASURE + '.' + d.ADJUSTMENT + '.' + d.TRANSFORMATION + '.' + d.VINTAGE + '.' + d.DWELLINGS
d['desc'] = np.where(d.MEASURE == 'OHPI', 'Other house price index', 'House price index') + ' (OECD national HPIs), ' + \
    d.VINTAGE.map(VIN).fillna(d.VINTAGE) + ', ' + d.DWELLINGS.map(DW).fillna(d.DWELLINGS) + \
    np.where(d.ADJUSTMENT == 'S', ', seasonally adjusted', '')
frames.append(mk(d, 'c', 'TIME_PERIOD', 'OBS_VALUE', 'OECD', 'nominal_index', d.base, 'Index', d.sid, URL['oecd_rhpi'], d.desc))

# ---------------- BIS selected residential property prices ----------------
b = pd.read_csv(f'{RAW}/WS_SPP_csv_flat.csv', dtype=str)
b.columns = [c.split(':')[0] for c in b.columns]
b = b[b.OBS_VALUE.notna() & b.UNIT_MEASURE.str.startswith('628')].copy()
b['c'] = b.REF_AREA.str.split(':').str[0].map(lambda x: ISO3.get(x, x))
b = b[b.c.isin(CNAME)]
b['real'] = b.VALUE.str.startswith('R')
b['sid'] = 'BIS:WS_SPP.' + b.FREQ.str.split(':').str[0] + '.' + b.REF_AREA.str.split(':').str[0] + '.' + b.VALUE.str.split(':').str[0] + '.628'
for real, stype in [(False, 'nominal_index'), (True, 'real_index_official')]:
    x = b[b.real == real]
    desc = ('Real' if real else 'Nominal') + ' residential property price index, selected series (BIS WS_SPP)' + ('; deflated by national CPI' if real else '')
    frames.append(mk(x, 'c', 'TIME_PERIOD', 'OBS_VALUE', 'BIS', stype, '2010=100', 'Index', x.sid, URL['bis_spp'], desc,
                     'National CPI (BIS)' if real else ''))

# ---------------- BIS detailed residential property prices (whole country) ----------------
b = pd.read_csv(f'{RAW}/WS_DPP_csv_flat.csv', dtype=str)
b.columns = [c.split(':')[0] for c in b.columns]
key = ['REF_AREA', 'COVERED_AREA', 'RE_TYPE', 'RE_VINTAGE', 'COMPILING_ORG', 'PRICED_UNIT', 'ADJUST_CODED']
for c in ['UNIT_MEASURE', 'TITLE_GRP', 'FREQ']:
    b[c + '_m'] = b.groupby(key, dropna=False)[c].transform(lambda s: '; '.join(sorted(set(x for x in s.dropna()))))
b = b[b.OBS_VALUE.notna() & b.COVERED_AREA.str.startswith('0:')].copy()
b['c'] = b.REF_AREA.str.split(':').str[0].map(lambda x: ISO3.get(x, x))
b = b[b.c.isin(CNAME)]
# keep index series only (drop currency-denominated price levels, land, non-residential)
b = b[b.UNIT_MEASURE_m.str.contains('Index', na=False) & ~b.RE_TYPE.str.startswith(('L', 'N'))].copy()
def code(s):
    return s.fillna('').str.split(':').str[0]
b['sid'] = 'BIS:WS_DPP.' + code(b.FREQ_m) + '.' + code(b.REF_AREA) + '.' + code(b.COVERED_AREA) + '.' + code(b.RE_TYPE) + '.' + \
           code(b.RE_VINTAGE) + '.' + code(b.COMPILING_ORG) + '.' + code(b.PRICED_UNIT) + '.' + code(b.ADJUST_CODED)
def base_from_unit(u):
    m = re.search(r'Index[,\.]?\s*(.+?)\s*=\s*100', u or '')
    return (m.group(1).strip() + '=100') if m else ''
b['base'] = b.UNIT_MEASURE_m.map(base_from_unit)
b['desc'] = 'Detailed residential property price index (BIS WS_DPP): ' + b.TITLE_GRP_m.fillna('') + \
    ' [compiler: ' + b.COMPILING_ORG.fillna('') + ']'
frames.append(mk(b, 'c', 'TIME_PERIOD', 'OBS_VALUE', 'BIS', 'nominal_index', b.base, 'Index', b.sid, URL['bis_dpp'], b.desc))

# ---------------- ECB RESR (national-level, nominal index levels) ----------------
e = pd.read_csv(f'{RAW}/ecb_resr.csv', dtype=str, low_memory=False)
e = e[e.OBS_VALUE.notna() & (e.REGION == '_T') & (e.INDICATOR == 'TVAL') & (e.TRANSFORMATION == 'N') & e.FREQ.isin(['Q', 'A', 'M'])].copy()
e['c'] = e.REF_AREA.map(lambda x: ISO3.get(x, x))
e = e[e.c.isin(CNAME) | e.REF_AREA.isin(['I9'])]
e.loc[e.REF_AREA == 'I9', 'c'] = 'EA'
PT = {'_TR': 'all dwelling types, new and existing', 'XTR': 'all dwelling types, existing', 'NTR': 'all dwelling types, new',
      'RTF': 'flats, new and existing', 'RTH': 'houses, new and existing', 'XTF': 'flats, existing', 'XTH': 'houses, existing',
      'NTF': 'flats, new', 'NTH': 'houses, new'}
prov = e.TITLE_COMPL.fillna('').str.extract(r' - ([^-]+)$')[0].str.strip()
e['desc'] = 'Residential property price index (ECB RESR), ' + e.PROPERTY_TYPE.map(PT).fillna(e.PROPERTY_TYPE) + \
    ', whole country, provider: ' + prov + np.where(e.REF_AREA == 'I9', ' [ECB aggregate I9 = euro area 20, fixed composition]', '')
e['base'] = e.UNIT_INDEX_BASE.fillna('')
frames.append(mk(e, 'c', 'TIME_PERIOD', 'OBS_VALUE', 'ECB', 'nominal_index', e.base, 'Index', e.KEY, URL['ecb_resr'], e.desc))

data = pd.concat(frames, ignore_index=True)
data = data[COLS]
data.to_pickle('/tmp/ez_nominal_official.pkl')
print(data.groupby(['source', 'series_type']).size())
print(data.groupby('country_code').size().reindex(list(CNAME)))
