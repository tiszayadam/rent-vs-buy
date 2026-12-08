"""Build per-country CSVs of nominal / real house price indices for non-eurozone European countries."""
import json, re, sys
import pandas as pd
import openpyxl
sys.path.insert(0, "/workspace/european-home-prices/non_eurozone/scripts")
from common import COLS, COUNTRIES, ISO3_TO_ISO2, norm_period, to_number, make_rows

RAW = "/workspace/european-home-prices/non_eurozone/raw"
NAT = RAW + "/national"
OUT = "/workspace/european-home-prices/non_eurozone"
rows = []
def add(r): rows.extend(r)

EUROSTAT_HPI_URL = "https://ec.europa.eu/eurostat/databrowser/view/{ds}/default/table"
OECD_AN_URL = "https://data-explorer.oecd.org/vis?df[ds]=dsDisseminateFinalDMZ&df[id]=DSD_AN_HOUSE_PRICES%40DF_HOUSE_PRICES"
OECD_RHPI_URL = "https://data-explorer.oecd.org/vis?df[ds]=dsDisseminateFinalDMZ&df[id]=DSD_RHPI%40DF_RHPI_ALL"
BIS_SPP_URL = "https://data.bis.org/topics/RPP/data (bulk: https://data.bis.org/static/bulk/WS_SPP_csv_flat.zip)"
BIS_DPP_URL = "https://data.bis.org/topics/RPP/data (bulk: https://data.bis.org/static/bulk/WS_DPP_csv_flat.zip)"

# ---------------- Eurostat HPI ----------------
PURCH = {"TOTAL":"all dwellings (new + existing)","DW_NEW":"new dwellings","DW_EXST":"existing dwellings"}
for ds, unit_ok, freq in [("prc_hpi_q", {"I15_Q":"2015=100","I25_Q":"2025=100"}, "Q"),
                          ("prc_hpi_a", {"I15_A_AVG":"2015=100 (annual average)","I25_A_AVG":"2025=100 (annual average)"}, "A")]:
    h = pd.read_csv(f"{RAW}/eurostat_{ds}.csv", dtype=str)
    h = h[h.OBS_VALUE.notna() & h.unit.isin(unit_ok)]
    # keep 2025-base units only for countries without a 2015-base index (Switzerland)
    has15 = set(h[h.unit.str.startswith("I15")].geo)
    h = h[h.unit.str.startswith("I15") | ~h.geo.isin(has15)]
    for (geo, pur, unit), g in h.groupby(["geo","purchase","unit"]):
        cc = "GB" if geo == "UK" else geo
        if cc not in COUNTRIES: continue
        base = unit_ok[unit]
        add(make_rows(cc, g.TIME_PERIOD, g.OBS_VALUE, freq,
                      f"Eurostat {ds} (House Price Index)", "nominal_index", base, "Index, " + base,
                      f"{ds}: {freq}.{pur}.{unit}.{geo} — {PURCH.get(pur,pur)}", EUROSTAT_HPI_URL.format(ds=ds)))

# ---------------- OECD analytical house prices ----------------
o = pd.read_csv(f"{RAW}/oecd_house_prices_all.csv", dtype=str)
o = o[o.OBS_VALUE.notna() & o.MEASURE.isin(["HPI","RHP"]) & o.REF_AREA.isin(ISO3_TO_ISO2)]
MNAME = {"HPI": ("nominal_index","Nominal house price index"), "RHP": ("real_index_official","Real house price index (OECD, deflated by private consumption deflator)")}
for (c, m, f), g in o.groupby(["REF_AREA","MEASURE","FREQ"]):
    st, desc = MNAME[m]
    add(make_rows(ISO3_TO_ISO2[c], g.TIME_PERIOD, g.OBS_VALUE, f,
                  "OECD Analytical house prices indicators (DSD_AN_HOUSE_PRICES)", st, "2015=100", "Index, 2015=100",
                  f"OECD.ECO.MPD:DSD_AN_HOUSE_PRICES@DF_HOUSE_PRICES: {c}.{f}.{m}.IX — {desc}", OECD_AN_URL))

# ---------------- OECD housing prices database (RHPI) ----------------
r = pd.read_csv(f"{RAW}/oecd_rhpi_all.csv", dtype=str, low_memory=False)
r = r[r.OBS_VALUE.notna() & (r.REF_AREA_TYPE=="COU") & r.REF_AREA.isin(ISO3_TO_ISO2) & (r.UNIT_MEASURE=="IX")
      & (r.TRANSFORMATION=="_Z") & (r.ADJUSTMENT=="N") & r.MEASURE.isin(["RHPI","OHPI"])]
VINT = {"_T":"all","NEW":"new","EXISTING":"existing"}
DW = {"_T":"all","SINGLE_F":"single-family","MULTI_F":"multi-family"}
for (c, m, f, v, d), g in r.groupby(["REF_AREA","MEASURE","FREQ","VINTAGE","DWELLINGS"]):
    cc = ISO3_TO_ISO2[c]
    if m == "RHPI":
        src = "OECD Housing prices database (DSD_RHPI)"
        desc = f"Residential property price index, nominal; vintage={VINT[v]}; dwellings={DW[d]}"
    else:  # OHPI = long-run owner-occupied housing price index compiled by OECD
        if not ((cc=="HU") or (cc=="SE")): continue
        src = "OECD Housing prices database (DSD_RHPI), OHPI long-run series"
        desc = "Long-run nominal housing price index (owner-occupied)"
    if m == "RHPI" and f != "M" and v == "_T" and d == "_T":
        # quarterly/annual headline duplicates OECD analytical HPI / Eurostat; still keep (it can extend/differ)
        pass
    add(make_rows(cc, g.TIME_PERIOD, g.OBS_VALUE, f, src, "nominal_index", "2015=100", "Index, 2015=100",
                  f"OECD.SDD.TPS:DSD_RHPI@DF_RHPI_ALL: {c}.{f}.{m}.IX.N._Z.{v}.{d} — {desc}", OECD_RHPI_URL))

# ---------------- BIS selected residential property prices ----------------
s = pd.read_csv(f"{RAW}/WS_SPP_csv_flat.csv", dtype=str, low_memory=False)
s = s[s["OBS_VALUE:Observation Value"].notna() & s["UNIT_MEASURE:Unit of measure"].str.startswith("628")]
for (ra, val), g in s.groupby(["REF_AREA:Reference area","VALUE:Value"]):
    cc = ra.split(":")[0]
    if cc not in COUNTRIES: continue
    st = "nominal_index" if val.startswith("N") else "real_index_official"
    add(make_rows(cc, g["TIME_PERIOD:Time period or range"], g["OBS_VALUE:Observation Value"], "Q",
                  "BIS Selected residential property prices (WS_SPP)", st, "2010=100", "Index, 2010=100",
                  f"WS_SPP Q.{cc}.{'N' if val.startswith('N') else 'R'}.628 — {'nominal' if st=='nominal_index' else 'real (CPI-deflated by BIS)'}",
                  BIS_SPP_URL))

# ---------------- BIS detailed residential property prices (selected long series) ----------------
d = pd.read_csv(f"{RAW}/WS_DPP_csv_flat.csv", dtype=str, low_memory=False)
d = d[d["OBS_VALUE:Observation Value"].notna()]
def dpp(cc, freq, area, retype, vintage, org, priced, label, unit):
    m = (d["REF_AREA:Reference area"].str.startswith(cc+":") & d["FREQ:Frequency"].str.startswith(freq)
         & d["COVERED_AREA:Covered area"].str.startswith(area+":") & d["RE_TYPE:Real estate type"].str.startswith(retype+":")
         & d["RE_VINTAGE:Real estate vintage"].str.startswith(vintage+":") & d["COMPILING_ORG:Compiling agency"].str.startswith(org+":")
         & d["PRICED_UNIT:Priced unit"].str.startswith(priced+":"))
    g = d[m]
    fr = {"Q":"Q","A":"A","M":"M","H":"S"}[freq]
    sid = f"WS_DPP {freq}.{cc}.{area}.{retype}.{vintage}.{org}.{priced}.0"
    add(make_rows(cc, g["TIME_PERIOD:Time period or range"], g["OBS_VALUE:Observation Value"], fr,
                  "BIS Detailed residential property prices (WS_DPP)", "nominal_index", unit.split(",")[-1].strip() if "," in unit else unit,
                  unit, sid + " — " + label, BIS_DPP_URL))
    return len(g)
n = dpp("NO","A","0","1","0","0","0","Norway, whole country, annual, nominal, source: Norges Bank HMFS composite HPI (break-adjusted 1997)","Index, 1912=100")
print("NO annual BIS DPP", n)
n = dpp("HU","Q","0","1","0","0","6","Hungary, whole country, nominal, source: Magyar Nemzeti Bank (MNB) house price index","Index")
print("HU BIS DPP MNB", n)
n = dpp("DK","Q","0","2","0","1","6","Denmark, whole country, single-family houses, nominal, source: Statistics Denmark","Index, 2022=100")
print("DK BIS DPP houses", n)
n = dpp("DK","Q","0","8","0","1","6","Denmark, whole country, flats, nominal, source: Statistics Denmark","Index, 2022=100")
print("DK BIS DPP flats", n)
n = dpp("SE","Q","0","2","0","1","0","Sweden, whole country, one- and two-dwelling buildings, nominal, source: Statistics Sweden","Index, 1981=100")
print("SE BIS DPP", n)
n = dpp("TR","M","0","1","0","0","6","Türkiye, whole country, all dwellings, monthly, nominal, source: CBRT Residential Property Price Index (KFE)","Index")
print("TR BIS DPP", n)
n = dpp("IS","M","0","1","0","1","1","Iceland, whole country, monthly, nominal, source: Statistics Iceland (per square metre index)","Index")
print("IS BIS DPP", n)
n = dpp("CH","Q","0","0","0","1","6","Switzerland, whole country, quarterly, nominal, source: Swiss Federal Statistical Office IMPI","Index")
print("CH BIS DPP FSO", n)

# ---------------- National: UK ----------------
u = pd.read_csv(f"{NAT}/uk_hpi_full_file_2026-09.csv", dtype=str)
u = u[u.RegionName=="United Kingdom"]
dt = pd.to_datetime(u.Date, dayfirst=True)
per = dt.dt.year.astype(str) + "-" + dt.dt.month.astype(str).str.zfill(2)
add(make_rows("GB", per, u.Index, "M", "UK House Price Index (HM Land Registry / ONS)", "nominal_index", "January 2023=100",
              "Index, January 2023=100", "UK HPI full file: United Kingdom, Index (not seasonally adjusted)",
              "https://www.gov.uk/government/statistical-data-sets/uk-house-price-index-data-downloads-september-2026"))

# Nationwide since 1952 (quarterly)
wb = openpyxl.load_workbook(f"{NAT}/nationwide_uk_house_price_since_1952.xlsx", read_only=True, data_only=True)
rw = list(wb["UK HP Since 1952"].iter_rows(values_only=True))
recs = [r for r in rw if r and isinstance(r[0], str) and re.match(r"^Q[1-4] \d{4}$", r[0])]
add(make_rows("GB", [r[0] for r in recs], [r[1] for r in recs], "Q", "Nationwide House Price Index (UK house prices since 1952)",
              "nominal_index", "1952Q4=100", "Index, 1952Q4=100", "UK house prices since 1952: All Houses (UK), Index (not seasonally adjusted)",
              "https://www.nationwide.co.uk/media/hpi/download/uk-house-price-since-1952"))
# Nationwide monthly (1991+)
wb = openpyxl.load_workbook(f"{NAT}/nationwide_monthly.xlsx", read_only=True, data_only=True)
rw = [r for r in wb["Monthly"].iter_rows(values_only=True) if r and hasattr(r[0], "year")]
add(make_rows("GB", [f"{r[0].year}-{r[0].month:02d}" for r in rw], [r[2] for r in rw], "M", "Nationwide House Price Index (monthly)",
              "nominal_index", "1993Q1=100", "Index, 1993Q1=100", "Monthly: UK, INDEX Q1 1993=100 (not seasonally adjusted)",
              "https://www.nationwide.co.uk/media/hpi/download/monthly"))
# Nationwide real (RPI-adjusted), quarterly
wb = openpyxl.load_workbook(f"{NAT}/nationwide_uk_house_prices_adjusted_for_inflation.xlsx", read_only=True, data_only=True)
rw = [r for r in wb["RealHP"].iter_rows(values_only=True) if r and isinstance(r[0], str) and re.match(r"^\d{4} Q[1-4]$", r[0])]
add(make_rows("GB", [r[0] for r in rw], [r[2] for r in rw], "Q", "Nationwide House Price Index (UK house prices adjusted for inflation)",
              "real_index_official", "latest quarter of file (2026Q3) prices; see README", "GBP per dwelling, expressed in 2026Q3 prices (deflated by ONS RPI)",
              "RealHP: 'Real' House Price (See Note B) — Nationwide nominal house price adjusted for retail prices (ONS RPI), expressed in current prices",
              "https://www.nationwide.co.uk/media/hpi/download/uk-house-prices-adjusted-for-inflation"))

# ---------------- National: Hungary MNB ----------------
wb = openpyxl.load_workbook(f"{NAT}/mnb_house_price_index_2026Q3.xlsx", read_only=True, data_only=True)
def mnb(sheet):
    out = []; year = None
    for r in wb[sheet].iter_rows(values_only=True):
        lab = r[1]
        if not isinstance(lab, str): continue
        m = re.match(r"^(\d{4}) Q([1-4])$", lab.strip())
        if m:
            year = int(m.group(1)); q = int(m.group(2))
        elif re.match(r"^Q[1-4]$", lab.strip()) and year is not None:
            q = int(lab.strip()[1]); 
        else:
            continue
        out.append((f"{year}Q{q}", to_number(r[2])))
    return out
for sheet, st, desc in [("1.1","nominal_index","Aggregated nominal MNB House Price Index"),
                        ("1.2","real_index_official","Aggregated real MNB House Price Index (deflated by consumer price index)")]:
    recs = mnb(sheet)
    add(make_rows("HU", [a for a,_ in recs], [b for _,b in recs], "Q", "MNB (Magyar Nemzeti Bank) House Price Index", st,
                  "2001Q1=100", "Index, 2001Q1=100", f"MNB_house_price_index_2026Q3.xlsx sheet {sheet} — {desc}",
                  "https://statisztika.mnb.hu/timeseries/MNB_house_price_index_2026Q3.xlsx"))

# ---------------- National: Switzerland SNB ----------------
snb = pd.read_csv(f"{NAT}/snb_plimoinchq.csv", sep=";", skiprows=3, dtype=str, quotechar='"')
snb = snb[snb.Value.notna()]
SNB_PROV = {"TP3":"Swiss Federal Statistical Office, transaction price","TP1":"Fahrländer Partner (FPRE), transaction price",
            "TP2":"IAZI, transaction price","TP":"Wüest Partner, transaction price","AP":"Wüest Partner, asking price"}
SNB_TYPE = {"EW":"privately owned apartments","EH":"single-family houses"}
for (t, p), g in snb.groupby(["D0","D1"]):
    if t not in SNB_TYPE or p not in SNB_PROV: continue
    add(make_rows("CH", g.Date, g.Value, "Q", "Swiss National Bank data portal, cube plimoinchq (residential property prices)",
                  "nominal_index", "as published by SNB (see README)", "Index",
                  f"plimoinchq {t}.{p} — {SNB_TYPE[t]}, {SNB_PROV[p]}", "https://data.snb.ch/en/topics/snb/cube/plimoinchq"))

# ---------------- National: Norway SSB 07221 ----------------
j = json.load(open(f"{NAT}/ssb_07221.json"))
dims = j["id"]; import numpy as np
vals = np.array([np.nan if v is None else v for v in j["value"]], dtype=float).reshape(j["size"])
idx = {dd: j["dimension"][dd]["category"]["index"] for dd in dims}
for bt, bname in [("00","Total"),("01","Detached houses"),("02","Row houses"),("03","Multi-dwelling")]:
    want = {"Region":"TOTAL","Boligtype":bt,"ContentsCode":"Boligindeks"}
    out_p, out_v = [], []
    tkeys = list(j["dimension"]["Tid"]["category"]["index"].keys())
    sizes = j["size"]
    strides = [1]*len(dims)
    for i in range(len(dims)-2, -1, -1):
        strides[i] = strides[i+1]*sizes[i+1]
    base = 0
    for i, dd in enumerate(dims):
        if dd in want:
            base += idx[dd][want[dd]] * strides[i]
    tstride = strides[dims.index("Tid")]
    for t in tkeys:
        out_p.append(t); out_v.append(j["value"][base + idx["Tid"][t]*tstride])
    add(make_rows("NO", out_p, out_v, "Q", "Statistics Norway (SSB) Statbank table 07221", "nominal_index", "2015=100",
                  "Index, 2015=100", f"07221 Region=TOTAL, Boligtype={bt} ({bname}), ContentsCode=Boligindeks — price index for existing dwellings, not seasonally adjusted",
                  "https://www.ssb.no/en/statbank/table/07221"))

# ---------------- National: Sweden SCB ----------------
j = json.load(open(f"{NAT}/scb_FastpiPSRegKv_sweden.json"))
tkeys = list(j["dimension"]["Tid"]["category"]["index"].keys())
add(make_rows("SE", tkeys, j["value"], "Q", "Statistics Sweden (SCB) table FastpiPSRegKv", "nominal_index", "1981=100", "Index, 1981=100",
              "FastpiPSRegKv Region=00 (Sweden), ContentsCode=BO0501K2 — real estate price index for one- and two-dwelling buildings for permanent living",
              "https://www.statistikdatabasen.scb.se/pxweb/en/ssd/START__BO__BO0501__BO0501A/FastpiPSRegKv/"))

# ---------------- National: Denmark DST EJ56 ----------------
dk = pd.read_csv(f"{NAT}/dst_EJ56_price_index.csv", sep=";", dtype=str)
for cat, g in dk.groupby("EJENDOMSKATE"):
    if cat == "Weekend cottages": continue
    add(make_rows("DK", g.TID, g.INDHOLD, "Q", "Statistics Denmark StatBank table EJ56", "nominal_index", "2022=100", "Index, 2022=100",
                  f"EJ56 OMRÅDE=All Denmark, TAL=Index, EJENDOMSKATE={cat}", "https://www.statbank.dk/EJ56"))

# ---------------- National: Iceland ----------------
ic = pd.read_csv(f"{NAT}/statistics_iceland_VIS01106_residential_property_price_index.csv", dtype=str)
for col, lab in [("Whole country, total","whole country"),("Capital area, multi-flat houses","capital area, multi-flat houses"),
                 ("Capital area, single-flat houses","capital area, single-flat houses")]:
    add(make_rows("IS", ic.Month, ic[col], "M", "Statistics Iceland table VIS01106 (Residential property market price index)", "nominal_index",
                  "March 2000=100", "Index, March 2000=100", f"VIS01106 — {lab}",
                  "https://px.hagstofa.is/pxen/pxweb/en/Efnahagur/visitolur/1_vnv/3_greiningarvisitolur/VIS01106.px/"))

# ---------------- National: Czechia CZSO ----------------
cz = pd.read_csv(f"{NAT}/czso_CEN0401_house_price_indices.csv", dtype=str)
cz = cz[(cz["Území-Stát"]=="Česko") & cz["Území-Kraj"].isna() & (cz["Typ údaje"]=="Bazický index (2015 = 100)")]
for typ, g in cz.groupby("Druh nemovitosti"):
    per = [q if isinstance(q, str) and q else y for y, q in zip(g["CASRQ2.CAS_R"], g["CASRQ2.CAS_Q"])]
    fr = ["Q" if "Q" in p else "A" for p in per]
    for f in ["Q","A"]:
        sel = [i for i, x in enumerate(fr) if x == f]
        tname = {"Byty":"flats (apartments)","Rodinné domy":"family houses"}[typ]
        add(make_rows("CZ", [per[i] for i in sel], [g["Hodnota"].iloc[i] for i in sel], f,
                      "Czech Statistical Office (CZSO) open data CEN0401", "nominal_index", "2015=100", "Index, 2015=100",
                      f"CEN0401 Česko, {typ} ({tname}), Bazický index (2015 = 100)", "https://data.csu.gov.cz/opendata/sady/CEN0401/distribuce/csv"))

# ---------------- National: Poland NBP ----------------
wb = openpyxl.load_workbook(f"{NAT}/nbp_ceny_mieszkan.xlsx", read_only=True, data_only=True)
rw = list(wb["Rynek wtórny"].iter_rows(values_only=True))
ROM = {"I":1,"II":2,"III":3,"IV":4}
recs = []
for r in rw[7:]:
    if isinstance(r[46], str) and re.match(r"^(I|II|III|IV) \d{4}$", r[46].strip()):
        a, y = r[46].strip().split()
        recs.append((f"{y}Q{ROM[a]}", r[66]))
add(make_rows("PL", [a for a,_ in recs], [b for _,b in recs], "Q", "Narodowy Bank Polski (NBP) BaRN database", "nominal_index", "2006Q3=100",
              "Index, 2006Q3=100", "ceny_mieszkan.xlsx, sheet 'Rynek wtórny', 'Zharmonizowany indeks (III kw. 2006 = 100)' — harmonized hedonic index, existing flats, 7 big cities",
              "https://static.nbp.pl/dane/rynek-nieruchomosci/ceny_mieszkan.xlsx"))

df = pd.DataFrame(rows)
df.to_pickle(f"{OUT}/scripts/_house_rows.pkl")
print(df.groupby(["country_code","source","series_type"]).size().to_string())
print(len(df))
