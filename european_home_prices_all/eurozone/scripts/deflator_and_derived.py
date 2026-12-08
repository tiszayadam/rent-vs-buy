"""Build deflator series (Eurostat HICP, extended back with OECD national CPI) and derived real indices."""
import re
import numpy as np
import pandas as pd

BASE = '/workspace/european-home-prices/eurozone'
RAW = f'{BASE}/raw'
exec(open(f'{BASE}/scripts/build_eurozone.py').read().split('# ---------------- Eurostat HPI quarterly')[0].split('frames = []')[0])

data = pd.read_pickle('/tmp/ez_nominal_official.pkl')

# ---------- monthly deflator ----------
h = pd.read_csv(f'{RAW}/eurostat_prc_hicp_minr.csv', dtype=str)
h = h[(h.unit == 'I15') & h.OBS_VALUE.notna()].copy()
h['c'] = h.geo.replace({'EL': 'GR'})
h = h[h.c.isin(CNAME)]
h['v'] = h.OBS_VALUE.astype(float)
hicp = {c: g.set_index('TIME_PERIOD').v.sort_index() for c, g in h.groupby('c')}

o = pd.read_csv(f'{RAW}/oecd_prices_all_eurozone_subset.csv', dtype=str)
o = o[(o.MEASURE == 'CPI') & (o.UNIT_MEASURE == 'IX') & (o.EXPENDITURE == '_T') & (o.TRANSFORMATION == '_Z')
      & (o.FREQ == 'M') & (o.ADJUSTMENT == 'N') & (o.METHODOLOGY == 'N') & o.OBS_VALUE.notna()].copy()
o['c'] = o.REF_AREA.map(lambda x: 'EA' if x == 'EA20' else ISO3.get(x))
o = o[o.c.isin(CNAME)]
o['v'] = o.OBS_VALUE.astype(float)
ncpi = {c: g.set_index('TIME_PERIOD').v.sort_index() for c, g in o.groupby('c')}

defl_rows = []
monthly_defl = {}   # c -> Series indexed by 'YYYY-MM'
monthly_src = {}
splice_info = {}
for c, name in COUNTRIES:
    hs = hicp.get(c, pd.Series(dtype=float))
    ns = ncpi.get(c, pd.Series(dtype=float))
    first_h = hs.index.min()
    combined = hs.copy()
    src = pd.Series('Eurostat HICP all-items, monthly (prc_hicp_minr, 2015=100)', index=hs.index)
    info = {'hicp_first': first_h, 'hicp_last': hs.index.max(), 'ext_first': None, 'link': None}
    if len(ns):
        overlap = sorted(set(hs.index) & set(ns.index))
        if overlap and ns.index.min() < first_h:
            link = overlap[0]
            factor = hs[link] / ns[link]
            back = ns[ns.index < first_h] * factor
            combined = pd.concat([back, hs]).sort_index()
            src = pd.concat([pd.Series('OECD national CPI all-items, monthly (DSD_PRICES, methodology=national), rescaled to link with Eurostat HICP at ' + link, index=back.index), src]).sort_index()
            info.update({'ext_first': back.index.min(), 'link': link, 'factor': factor})
    monthly_defl[c] = combined
    monthly_src[c] = src
    splice_info[c] = info

def q_of_month(m):
    y, mm = m.split('-')
    return f'{y}Q{(int(mm)-1)//3+1}'

quarterly_defl, annual_defl = {}, {}
for c, name in COUNTRIES:
    s = monthly_defl[c]
    dfm = pd.DataFrame({'v': s.values, 'src': monthly_src[c].values}, index=s.index)
    dfm['q'] = [q_of_month(m) for m in dfm.index]
    dfm['y'] = [m[:4] for m in dfm.index]
    qg = dfm.groupby('q').agg(v=('v', 'mean'), n=('v', 'count'), src=('src', lambda x: ' + '.join(sorted(set(x)))))
    # Ireland: OECD national CPI is quarterly (Feb/May/Aug/Nov observations) before 1976 -> use that single mid-quarter observation
    mid = {'02': 'Q1', '05': 'Q2', '08': 'Q3', '11': 'Q4'}
    dfm['midq'] = [ (m[:4] + mid[m[5:]]) if m[5:] in mid else None for m in dfm.index]
    extra = {}
    for qname, grp in dfm.groupby('q'):
        mq = grp[grp.midq == qname]
        if len(grp) < 3 and len(mq) == 1 and qname < '1976Q1' and qname not in qg[qg.n == 3].index:
            extra[qname] = {'v': mq.v.iloc[0], 'n': 1, 'src': mq.src.iloc[0] + ' [single mid-quarter observation of a quarterly-published CPI used as the quarterly value]'}
    qq = qg[qg.n == 3]
    if extra:
        qq = pd.concat([qq, pd.DataFrame(extra).T])
        qq['v'] = qq.v.astype(float)
    quarterly_defl[c] = qq.sort_index()
    ag = dfm.groupby('y').agg(v=('v', 'mean'), n=('v', 'count'), src=('src', lambda x: ' + '.join(sorted(set(x)))))
    annual_defl[c] = ag[ag.n == 12]

# deflator rows
def period_meta(p, freq):
    if freq == 'Q':
        y, q = p.split('Q'); return f'{y}-{(int(q)-1)*3+1:02d}-01'
    if freq == 'A':
        return f'{p}-01-01'
    return f'{p}-01'

for c, name in COUNTRIES:
    for freq, obj, idx in [('M', monthly_defl[c], None), ('Q', quarterly_defl[c], None), ('A', annual_defl[c], None)]:
        if freq == 'M':
            vals = obj; srcs = monthly_src[c]
        else:
            vals = obj.v; srcs = obj.src
        for p, v in vals.items():
            s = srcs[p]
            sid = 'ESTAT:PRC_HICP_MINR.M.I15.TOTAL.' + ('EL' if c == 'GR' else c)
            if s.startswith('OECD'):
                sid = 'OECD:DSD_PRICES@DF_PRICES_ALL (national CPI, spliced)'
            elif '+' in s:
                sid = 'ESTAT:PRC_HICP_MINR.M.I15.TOTAL + OECD national CPI (spliced)'
            defl_rows.append({
                'country_code': c, 'country': name, 'period': p, 'date': period_meta(p, freq), 'frequency': freq,
                'source': ('Eurostat/OECD' if 'OECD' in s else 'Eurostat'), 'series_type': 'deflator', 'value': v, 'base_period': '2015=100',
                'unit': 'Index', 'deflator': '',
                'source_series_id': sid + ('' if freq == 'M' else f' ({freq} average of monthly)'),
                'source_url': URL['prc_hicp_minr'] + (' ; ' + URL['oecd_prices'] if 'OECD' in s else ''),
                'series_description': 'Deflator: ' + s + ('' if freq == 'M' or 'single mid-quarter' in s else ('; quarterly value = average of the 3 monthly values' if freq == 'Q' else '; annual value = average of the 12 monthly values')),
            })
defl = pd.DataFrame(defl_rows)

# ---------- derived real ----------
def defl_for(c, freq):
    if freq == 'M':
        return monthly_defl[c]
    if freq == 'Q':
        return quarterly_defl[c].v
    if freq == 'A':
        return annual_defl[c].v
    return None

nom = data[data.series_type == 'nominal_index'].copy()
# avoid duplicate derived series for the 2025-base Eurostat copies (proportional to 2015-base copies)
nom = nom[~nom.source_series_id.str.contains(r'\.I25_', regex=True)]
derived = []
skipped = []
for (c, sid), g in nom.groupby(['country_code', 'source_series_id']):
    freq = g.frequency.iloc[0]
    dd = defl_for(c, freq)
    if dd is None or len(dd) == 0:
        continue
    g = g.copy()
    g['defl'] = g.period.map(dd)
    g = g[g.defl.notna()]
    if g.empty:
        continue
    g['ratio'] = g.value / g.defl
    base = g[g.period.str.startswith('2015')]
    need = {'Q': 4, 'A': 1, 'M': 12}[freq]
    if len(base) < need:
        skipped.append((c, sid, 'no full 2015 for rebasing'))
        continue
    b = base.ratio.mean()
    g['value_real'] = g.ratio / b * 100
    # deflator label
    srcs = set()
    for p in g.period:
        if freq == 'M':
            srcs.add(monthly_src[c][p])
        elif freq == 'Q':
            srcs.add(quarterly_defl[c].src[p])
        else:
            srcs.add(annual_defl[c].src[p])
    uses_oecd = any('OECD' in s for s in srcs)
    dlabel = 'Eurostat HICP all-items (prc_hicp_minr, 2015=100)' + (' extended backward with OECD national CPI (spliced at first overlap month)' if uses_oecd else '')
    if freq == 'Q':
        dlabel += ', quarterly average of monthly'
    elif freq == 'A':
        dlabel += ', annual average of monthly'
    out = g.drop(columns=['value', 'defl', 'ratio']).rename(columns={'value_real': 'value'})
    out['source'] = 'Derived'
    out['series_type'] = 'real_index_derived'
    out['base_period'] = '2015=100'
    out['deflator'] = dlabel
    out['source_series_id'] = 'DERIVED_REAL[' + sid + ']'
    out['series_description'] = 'DERIVED real index = nominal / deflator, rebased to 2015=100. Nominal input: ' + g.source.iloc[0] + ' ' + sid + ' — ' + g.series_description.iloc[0]
    derived.append(out[COLS])
derived = pd.concat(derived, ignore_index=True)

alldata = pd.concat([data, defl[COLS], derived], ignore_index=True)
alldata.to_pickle('/tmp/ez_all.pkl')
pd.to_pickle(splice_info, '/tmp/ez_splice.pkl')
print(alldata.groupby(['series_type']).size())
print('skipped', len(skipped), skipped[:10])
for c, i in splice_info.items():
    print(c, i)
