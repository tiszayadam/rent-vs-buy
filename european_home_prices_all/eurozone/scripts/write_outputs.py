import pandas as pd
BASE = '/workspace/european-home-prices/eurozone'
COUNTRIES = [
    ('AT', 'Austria'), ('BE', 'Belgium'), ('BG', 'Bulgaria'), ('HR', 'Croatia'), ('CY', 'Cyprus'),
    ('EE', 'Estonia'), ('FI', 'Finland'), ('FR', 'France'), ('DE', 'Germany'), ('GR', 'Greece'),
    ('IE', 'Ireland'), ('IT', 'Italy'), ('LV', 'Latvia'), ('LT', 'Lithuania'), ('LU', 'Luxembourg'),
    ('MT', 'Malta'), ('NL', 'Netherlands'), ('PT', 'Portugal'), ('SK', 'Slovakia'), ('SI', 'Slovenia'),
    ('ES', 'Spain'), ('EA', 'Euro area'),
]
d = pd.read_pickle('/tmp/ez_all.pkl')
order = {'nominal_index': 0, 'real_index_official': 1, 'real_index_derived': 2, 'deflator': 3,
         'price_to_income_ratio_index': 4, 'price_to_rent_ratio_index': 5}
d['_o'] = d.series_type.map(order)
d = d.sort_values(['country_code', '_o', 'source', 'source_series_id', 'date'])
for c, name in COUNTRIES:
    x = d[d.country_code == c].drop(columns='_o')
    fn = f"{BASE}/{c}_{name.replace(' ', '_')}.csv"
    x.to_csv(fn, index=False, float_format='%.10g')
    print(fn, len(x))
