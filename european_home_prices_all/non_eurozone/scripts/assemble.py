"""Combine house-price rows, derived real rows and deflator rows; write one CSV per country."""
import sys
import pandas as pd
sys.path.insert(0, "/workspace/european-home-prices/non_eurozone/scripts")
from common import COLS, COUNTRIES, norm_period
from derived import get_defl, rebase, norm_defl_index   # noqa

OUT = "/workspace/european-home-prices/non_eurozone"
hp = pd.read_pickle(f"{OUT}/scripts/_house_rows.pkl")
dv = pd.read_pickle(f"{OUT}/scripts/_derived_rows.pkl")
defl = pd.read_pickle(f"{OUT}/scripts/_deflators.pkl")

# which deflator (key) rows to publish per country, with native frequencies
PUB = {
 "CZ":[("eurostat_hicp",["M"])], "DK":[("eurostat_hicp",["M"]),("oecd_natcpi",["M"])],
 "HU":[("eurostat_hicp",["M"]),("oecd_natcpi",["M"])], "PL":[("eurostat_hicp",["M"])],
 "RO":[("eurostat_hicp",["M"])], "SE":[("eurostat_hicp",["M"]),("oecd_natcpi",["M"])],
 "CH":[("eurostat_hicp",["M"]),("oecd_natcpi",["M"])], "IS":[("eurostat_hicp",["M"]),("oecd_natcpi",["M"])],
 "TR":[("eurostat_hicp",["M"])], "GB":[("oecd_hicp",["M"]),("oecd_natcpi",["M"]),("ons_rpi_long",["M","A"])],
 "NO":[("eurostat_hicp",["M"]),("ssb_cpi_monthly",["M"]),("ssb_cpi_hist_annual",["A"]),("nb_cpi_annual",["A"])],
 "RS":[("eurostat_hicp",["M"])], "MK":[("eurostat_hicp",["M"]),("imf_cpi",["M"])], "RU":[("imf_cpi",["M","Q","A"])],
}
drows = []
for cc, lst in PUB.items():
    for key, freqs in lst:
        for f in freqs:
            meta = defl[(cc, key, f)]
            s = rebase(norm_defl_index(meta["series"], f))
            for p, v in s.items():
                lab, d = norm_period(p, f)
                drows.append(dict(country_code=cc, country=COUNTRIES[cc], period=lab, date=d, frequency=f,
                    source=meta["source"], series_type="deflator", value=v, base_period="2015=100",
                    unit=f"Consumer price index, rebased to 2015{' annual average' if f!='A' else ''}=100",
                    deflator="", source_series_id=f"{meta['sid']} [{key}]", source_url=meta["url"]))
dd = pd.DataFrame(drows)

allr = pd.concat([hp[COLS], dv[COLS], dd[COLS]], ignore_index=True)
# Fix vague base labels using BIS DPP series metadata (UNIT_MEASURE on the series-level rows)
BASE_FIX = {
 "WS_DPP Q.HU.0.1.0.0.6.0": "2001Q1=100",
 "WS_DPP M.TR.0.1.0.0.6.0": "2023=100",
 "WS_DPP M.IS.0.1.0.1.1.0": "March 2000=100",
 "WS_DPP Q.CH.0.0.0.1.6.0": "2019Q4=100",
}
for k, b in BASE_FIX.items():
    m = allr.source_series_id.str.startswith(k) & (allr.series_type == "nominal_index")
    allr.loc[m, "base_period"] = b
    allr.loc[m, "unit"] = f"Index, {b}"
snb = allr.source_series_id.str.startswith("plimoinchq") & (allr.series_type == "nominal_index")
tp3 = snb & allr.source_series_id.str.contains("TP3")
allr.loc[snb & ~tp3, "base_period"] = "2000Q1=100"
allr.loc[tp3, "base_period"] = "2019Q4=100"
allr.loc[snb, "unit"] = "Index, " + allr.loc[snb, "base_period"]
allr["value"] = allr["value"].astype(float).round(6)
type_order = {"nominal_index":0,"real_index_official":1,"real_index_derived":2,"deflator":3}
allr["_t"] = allr.series_type.map(type_order)
allr = allr.sort_values(["country_code","_t","source","source_series_id","frequency","date"]).drop(columns="_t")
for cc, g in allr.groupby("country_code"):
    fn = f"{OUT}/{cc}_{COUNTRIES[cc].replace(' ','_').replace('ü','u')}.csv"
    g.to_csv(fn, index=False)
    print(fn, len(g), g.series_type.value_counts().to_dict())
allr.to_pickle(f"{OUT}/scripts/_all_rows.pkl")
