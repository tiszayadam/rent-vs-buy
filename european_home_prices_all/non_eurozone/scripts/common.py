import re
import pandas as pd

COLS = ["country_code","country","period","date","frequency","source","series_type","value",
        "base_period","unit","deflator","source_series_id","source_url"]

COUNTRIES = {
 "CZ":"Czechia","DK":"Denmark","HU":"Hungary","PL":"Poland","RO":"Romania","SE":"Sweden",
 "GB":"United Kingdom","CH":"Switzerland","NO":"Norway","IS":"Iceland","TR":"Türkiye",
 "RS":"Serbia","MK":"North Macedonia","RU":"Russia",
}
ISO3_TO_ISO2 = {"CZE":"CZ","DNK":"DK","HUN":"HU","POL":"PL","ROU":"RO","SWE":"SE","GBR":"GB",
                "CHE":"CH","NOR":"NO","ISL":"IS","TUR":"TR","SRB":"RS","MKD":"MK","RUS":"RU"}

def norm_period(p, freq):
    """Return (period_label, date_start) for a raw period string."""
    p = str(p).strip()
    if freq == "A":
        y = int(p[:4]); return f"{y}", f"{y}-01-01"
    if freq == "Q":
        m = re.match(r"^(\d{4})\s*-?\s*[KQ]([1-4])$", p)
        if not m:  # nationwide style 'Q1 1991'
            m2 = re.match(r"^Q([1-4])\s+(\d{4})$", p)
            y, q = int(m2.group(2)), int(m2.group(1))
        else:
            y, q = int(m.group(1)), int(m.group(2))
        return f"{y}Q{q}", f"{y}-{(q-1)*3+1:02d}-01"
    if freq == "M":
        m = re.match(r"^(\d{4})\s*-?\s*M?(\d{2})$", p)
        y, mo = int(m.group(1)), int(m.group(2))
        return f"{y}M{mo:02d}", f"{y}-{mo:02d}-01"
    if freq == "S":
        m = re.match(r"^(\d{4})-S([12])$", p)
        y, s = int(m.group(1)), int(m.group(2))
        return f"{y}S{s}", f"{y}-{(s-1)*6+1:02d}-01"
    raise ValueError(freq)

def to_number(x):
    if x is None: return None
    if isinstance(x, (int, float)):
        return None if pd.isna(x) else float(x)
    s = str(x).strip().replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None

def make_rows(cc, periods, values, freq, source, series_type, base_period, unit,
              series_id, url, deflator=""):
    out = []
    for p, v in zip(periods, values):
        v = to_number(v)
        if v is None:
            continue
        per, d = norm_period(p, freq)
        out.append(dict(country_code=cc, country=COUNTRIES[cc], period=per, date=d, frequency=freq,
                        source=source, series_type=series_type, value=v, base_period=base_period,
                        unit=unit, deflator=deflator, source_series_id=series_id, source_url=url))
    return out
