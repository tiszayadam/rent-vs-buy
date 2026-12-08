"""Compute derived real house price indices = nominal / deflator, both rebased to 2015 annual average = 100."""
import re, sys
import pandas as pd
sys.path.insert(0, "/workspace/european-home-prices/non_eurozone/scripts")
from common import COLS, COUNTRIES, norm_period

OUT = "/workspace/european-home-prices/non_eurozone"
hp = pd.read_pickle(f"{OUT}/scripts/_house_rows.pkl")
defl = pd.read_pickle(f"{OUT}/scripts/_deflators.pkl")

def parse(label, freq):
    if freq == "A": return (int(label),)
    if freq == "Q": return (int(label[:4]), int(label[5]))
    if freq == "M": return (int(label[:4]), int(label[5:]))

def monthly_to(series_m, target):
    """Aggregate a monthly deflator (index 'YYYY-MM') to Q ('YYYYQn') or A ('YYYY'); only complete periods."""
    rec = {}
    for p, v in series_m.items():
        y, m = int(p[:4]), int(p[-2:])
        k = f"{y}" if target == "A" else f"{y}Q{(m-1)//3+1}"
        rec.setdefault(k, []).append(v)
    need = 12 if target == "A" else 3
    return pd.Series({k: sum(v)/len(v) for k, v in rec.items() if len(v) == need}, dtype=float)

def quarterly_to_annual(series_q):
    rec = {}
    for p, v in series_q.items():
        rec.setdefault(p[:4], []).append(v)
    return pd.Series({k: sum(v)/4 for k, v in rec.items() if len(v) == 4}, dtype=float)

def norm_defl_index(s, freq):
    out = {}
    for p, v in s.items():
        lab, _ = norm_period(p, freq)
        out[lab] = v
    return pd.Series(out, dtype=float)

# cache deflators at each frequency, rebased to 2015 mean = 100
def rebase(s):
    y15 = [p for p in s.index if p.startswith("2015")]
    if not y15: return None
    return s / s.loc[y15].mean() * 100

DCACHE = {}
def get_defl(cc, key, freq):
    k = (cc, key, freq)
    if k in DCACHE: return DCACHE[k]
    res = None
    if (cc, key, freq) in defl:
        res = norm_defl_index(defl[(cc, key, freq)]["series"], freq)
    elif freq == "Q":
        if (cc, key, "M") in defl:
            res = monthly_to(norm_defl_index(defl[(cc, key, "M")]["series"], "M"), "Q")
    elif freq == "A":
        if (cc, key, "M") in defl:
            res = monthly_to(norm_defl_index(defl[(cc, key, "M")]["series"], "M"), "A")
        elif (cc, key, "Q") in defl:
            res = quarterly_to_annual(norm_defl_index(defl[(cc, key, "Q")]["series"], "Q"))
    if res is not None:
        res = rebase(res)
    DCACHE[k] = res
    return res

# deflator preference per country: list of (key, short label)
PREF = {
 "CZ":[("eurostat_hicp","Eurostat HICP")], "DK":[("eurostat_hicp","Eurostat HICP")], "HU":[("eurostat_hicp","Eurostat HICP")],
 "PL":[("eurostat_hicp","Eurostat HICP")], "RO":[("eurostat_hicp","Eurostat HICP")], "SE":[("eurostat_hicp","Eurostat HICP")],
 "CH":[("eurostat_hicp","Eurostat HICP")], "IS":[("eurostat_hicp","Eurostat HICP")], "TR":[("eurostat_hicp","Eurostat HICP")],
 "NO":[("eurostat_hicp","Eurostat HICP")], "RS":[("eurostat_hicp","Eurostat HICP")], "MK":[("eurostat_hicp","Eurostat HICP")],
 "GB":[("oecd_hicp","OECD HICP (=ONS CPI)")], "RU":[("imf_cpi","IMF CPI")],
}
LONG = {  # longer national CPI deflators, used only for the part before the primary deflator starts
 "CZ":[("oecd_natcpi","OECD national CPI")], "DK":[("oecd_natcpi","OECD national CPI")], "HU":[("oecd_natcpi","OECD national CPI")],
 "PL":[("oecd_natcpi","OECD national CPI")], "SE":[("oecd_natcpi","OECD national CPI")], "CH":[("oecd_natcpi","OECD national CPI")],
 "IS":[("oecd_natcpi","OECD national CPI")], "TR":[("oecd_natcpi","OECD national CPI")],
 "GB":[("oecd_natcpi","OECD national CPI (=ONS CPIH)"),("ons_rpi_long","ONS long-run RPI (CDKO)")],
 "MK":[("imf_cpi","IMF CPI")],
 "NO":[("ssb_cpi_monthly","Statistics Norway CPI (monthly, table 14710)"),("ssb_cpi_hist_annual","Statistics Norway CPI historical (annual, table 14711)"),
       ("nb_cpi_annual","Norges Bank HMFS CPI (annual)")],
}
def defl_meta(cc, key):
    for f in ("M","A","Q"):
        if (cc, key, f) in defl:
            d = defl[(cc, key, f)]
            return d["source"], d["url"]
    return "", ""

derived = []
nom = hp[hp.series_type == "nominal_index"]
for (cc, src, sid, freq), g in nom.groupby(["country_code","source","source_series_id","frequency"]):
    g = g.drop_duplicates("period")
    s = g.set_index("period").value.astype(float)
    s = rebase(s)
    if s is None:
        continue
    cands = []
    primary = PREF.get(cc, [])
    for key, lab in primary:
        dd = get_defl(cc, key, freq)
        if dd is not None and len(dd):
            cands.append((key, lab, dd, "primary"))
    pstart = min((min(parse(p, freq) for p in c[2].index) for c in cands), default=None)
    nstart = min(parse(p, freq) for p in s.index)
    if pstart is None or nstart < pstart:
        for key, lab in LONG.get(cc, []):
            dd = get_defl(cc, key, freq)
            if dd is None or not len(dd): continue
            # keep only periods before primary start
            if pstart is not None:
                dd = dd[[parse(p, freq) < pstart for p in dd.index]]
            if len(dd):
                cands.append((key, lab, dd, "long"))
    for key, lab, dd, kind in cands:
        common = [p for p in s.index if p in dd.index]
        if not common: continue
        dsrc, durl = defl_meta(cc, key)
        meta = g.iloc[0]
        for p in common:
            _, date = norm_period(p, freq)
            derived.append(dict(country_code=cc, country=COUNTRIES[cc], period=p, date=date, frequency=freq,
                source="DERIVED: " + src, series_type="real_index_derived",
                value=s[p] / dd[p] * 100, base_period="2015=100",
                unit="Index, 2015=100 (nominal index / deflator, each rebased to 2015 annual average = 100)",
                deflator=f"{lab} [{key}], rebased 2015=100" + ("; long-run extension before primary deflator starts" if kind=="long" else ""),
                source_series_id=sid + f"  || deflator: {key}", source_url=meta.source_url))

dv = pd.DataFrame(derived)
dv.to_pickle(f"{OUT}/scripts/_derived_rows.pkl")
print(len(dv))
print(dv.groupby(["country_code","deflator"]).agg(n=("period","count")).to_string())
