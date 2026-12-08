"""Build deflator (consumer price) series, all expressed as index with 2015 annual average = 100 where 2015 exists."""
import json, sys
import pandas as pd
import openpyxl
sys.path.insert(0, "/workspace/european-home-prices/non_eurozone/scripts")
from common import COUNTRIES, ISO3_TO_ISO2, norm_period, to_number, make_rows

RAW = "/workspace/european-home-prices/non_eurozone/raw"
NAT = RAW + "/national"
OUT = "/workspace/european-home-prices/non_eurozone"
EU2ISO2 = {"UK": "GB"}
defl = {}   # (cc, key) -> dict(freq -> pd.Series indexed by period label, meta)

def rebase(s):
    """s: Series indexed by period label. Rebase so that mean of 2015 observations = 100."""
    y15 = [p for p in s.index if str(p).startswith("2015")]
    if not y15:
        return None
    b = s.loc[y15].mean()
    return s / b * 100

def add_defl(cc, key, freq, s, source, sid, url, unit_note):
    s = s.dropna()
    s = rebase(s)
    if s is None or len(s) == 0:
        print("skip (no 2015)", cc, key, freq); return
    defl[(cc, key, freq)] = dict(series=s, source=source, sid=sid, url=url, unit_note=unit_note)

# ---- Eurostat HICP: new ECOICOP-2 dataset (minr) + old (midx) back-extension ----
new = pd.read_csv(f"{RAW}/eurostat_prc_hicp_minr_non_euro.csv", dtype=str)
old = pd.read_csv(f"{RAW}/eurostat_prc_hicp_midx_non_euro.csv", dtype=str)
for g in sorted(set(new.geo) | set(old.geo)):
    cc = EU2ISO2.get(g, g)
    if cc not in COUNTRIES: continue
    n = new[(new.geo == g) & new.OBS_VALUE.notna()].groupby("TIME_PERIOD").OBS_VALUE.first().astype(float)
    o = old[(old.geo == g) & old.OBS_VALUE.notna()].groupby("TIME_PERIOD").OBS_VALUE.first().astype(float)
    comb = n.copy()
    if len(n):
        pre = o[o.index < n.index.min()]
    else:
        pre = o
    comb = pd.concat([pre, comb]).sort_index()
    note = "HICP all-items, 2015=100" + ("; months before " + n.index.min() + " from Eurostat prc_hicp_midx (ECOICOP v1)" if len(pre) else "")
    add_defl(cc, "eurostat_hicp", "M", comb, "Eurostat HICP monthly index (prc_hicp_minr, ECOICOP ver.2; earlier months from prc_hicp_midx)",
             f"prc_hicp_minr M.I15.TOTAL.{g}" + (f" + prc_hicp_midx M.I15.CP00.{g}" if len(pre) else ""),
             "https://ec.europa.eu/eurostat/databrowser/view/prc_hicp_minr/default/table", note)

# ---- OECD prices: HICP and national CPI (monthly + annual) ----
oc = pd.read_csv(f"{RAW}/oecd_cpi_non_euro.csv", dtype=str, low_memory=False)
oc = oc[(oc.MEASURE == "CPI") & (oc.UNIT_MEASURE == "IX") & oc.OBS_VALUE.notna()]
for (c, f, meth), g in oc.groupby(["REF_AREA", "FREQ", "METHODOLOGY"]):
    cc = ISO3_TO_ISO2.get(c)
    if cc is None: continue
    s = g.groupby("TIME_PERIOD").OBS_VALUE.first().astype(float)
    if meth == "HICP":
        if cc == "GB":
            add_defl(cc, "oecd_hicp", f, s, "OECD Prices database (DSD_PRICES), HICP methodology",
                     f"OECD.SDD.TPS:DSD_PRICES@DF_PRICES_ALL {c}.{f}.HICP.CPI.IX._T.N._Z",
                     "https://data-explorer.oecd.org/vis?df[ds]=dsDisseminateFinalDMZ&df[id]=DSD_PRICES%40DF_PRICES_ALL",
                     "HICP all-items (UK: = ONS CPI), 2015=100")
        continue
    add_defl(cc, "oecd_natcpi", f, s, "OECD Prices database (DSD_PRICES), national CPI",
             f"OECD.SDD.TPS:DSD_PRICES@DF_PRICES_ALL {c}.{f}.N.CPI.IX._T.N._Z",
             "https://data-explorer.oecd.org/vis?df[ds]=dsDisseminateFinalDMZ&df[id]=DSD_PRICES%40DF_PRICES_ALL",
             "National CPI all-items, 2015=100")

# ---- UK: ONS long-run price index (RPI/composite) ----
MON = {m: i + 1 for i, m in enumerate(["JAN","FEB","MAR","APR","MAY","JUN","JUL","AUG","SEP","OCT","NOV","DEC"])}
def ons(f):
    d = pd.read_csv(f, dtype=str, skiprows=8, names=["t", "v"])
    m = d[d.t.str.match(r"^\d{4} [A-Z]{3}$")].copy()
    m["p"] = m.t.str[:4] + "-" + m.t.str[5:].map(MON).astype(str).str.zfill(2)
    a = d[d.t.str.match(r"^\d{4}$")].copy(); a["p"] = a.t
    return m.set_index("p").v.astype(float), a.set_index("p").v.astype(float)
m, a = ons(f"{NAT}/ons_CDKO_long_run_price_index.csv")
add_defl("GB", "ons_rpi_long", "M", m, "ONS Retail Prices Index: long run series 1800- (CDKO)", "ONS CDKO (MM23), monthly",
         "https://www.ons.gov.uk/economy/inflationandpriceindices/timeseries/cdko/mm23", "RPI / composite price index, rebased 2015=100")
add_defl("GB", "ons_rpi_long", "A", a, "ONS Retail Prices Index: long run series 1800- (CDKO)", "ONS CDKO (MM23), annual",
         "https://www.ons.gov.uk/economy/inflationandpriceindices/timeseries/cdko/mm23", "RPI / composite price index, rebased 2015=100")

# ---- Norway: Norges Bank HMFS CPI annual (1516-2017) + SSB historical CPI annual (1865-2025) ----
wb = openpyxl.load_workbook(f"{NAT}/norges_bank_hmfs_cpi.xlsx", read_only=True, data_only=True)
rw = list(wb["p1_c3_table_14"].iter_rows(values_only=True))
nb = pd.Series({str(r[0]).strip(): to_number(r[1]) for r in rw if r and r[0] is not None and str(r[0]).strip().isdigit()}, dtype=float).dropna()
add_defl("NO", "nb_cpi_annual", "A", nb, "Norges Bank Historical Monetary and Financial Statistics (HMFS), CPI annual", "HMFS CPI workbook p1_c3_table_14, CPI column (2015=100)",
         "https://www.norges-bank.no/en/topics/statistics/Historical-monetary-statistics/", "CPI annual average, 2015=100")
j = json.load(open(f"{NAT}/ssb_14711_cpi_historical_annual.json"))
tk = list(j["dimension"]["Tid"]["category"]["index"].keys())
ssb = pd.Series([to_number(v) for v in j["value"]], index=tk, dtype=float).dropna()
add_defl("NO", "ssb_cpi_hist_annual", "A", ssb, "Statistics Norway table 14711, CPI historical series (annual)", "14711 KpiAar (2025=100), rebased 2015=100",
         "https://www.ssb.no/en/statbank/table/14711", "CPI annual, rebased 2015=100")
j = json.load(open(f"{NAT}/ssb_14710_cpi_monthly.json"))
tk = list(j["dimension"]["Tid"]["category"]["index"].keys())
ssbm = pd.Series([to_number(v) for v in j["value"]], index=tk, dtype=float).dropna()
add_defl("NO", "ssb_cpi_monthly", "M", ssbm, "Statistics Norway table 14710, CPI monthly", "14710 KpiIndMnd (2025=100), rebased 2015=100",
         "https://www.ssb.no/en/statbank/table/14710", "CPI monthly, rebased 2015=100")

# ---- IMF CPI (for Russia, Serbia, North Macedonia) ----
imf = pd.read_csv(f"{RAW}/imf_cpi_non_euro.csv", dtype=str, low_memory=False)
imf = imf[imf.OBS_VALUE.notna()]
for (c, f), g in imf.groupby(["COUNTRY", "FREQUENCY"]):
    cc = ISO3_TO_ISO2.get(c)
    if cc not in ("RU", "RS", "MK"): continue
    s = g.groupby("TIME_PERIOD").OBS_VALUE.first().astype(float)
    s.index = [i.replace("-M", "-") for i in s.index]
    add_defl(cc, "imf_cpi", f, s, "IMF Consumer Price Index (CPI) dataset", f"IMF.STA:CPI {c}.CPI._T.IX.{f}",
             "https://data.imf.org/en/datasets/IMF.STA:CPI", "CPI all-items, rebased 2015=100")

pd.to_pickle(defl, f"{OUT}/scripts/_deflators.pkl")
for k, v in sorted(defl.items()):
    s = v["series"]
    print(k, s.index[0], s.index[-1], len(s), round(s.iloc[-1], 2))
