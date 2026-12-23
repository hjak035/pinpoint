import json, csv, sys
wc = json.load(open('wc.json'))
by2 = {c['cca2']: c for c in wc}
rows = []
with open('geo/cities15000.txt', encoding='utf-8') as f:
    for r in csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE):
        if r[7] == 'PPLC':
            rows.append({'name': r[1], 'lat': float(r[4]), 'lon': float(r[5]), 'cc': r[8], 'pop': int(r[14])})
rows.sort(key=lambda x: -x['pop'])
out = []
for r in rows:
    c = by2.get(r['cc'])
    if not c: continue
    out.append({**r, 'country': c['name']['common'], 'region': c['subregion'] or c['region'],
                'landlocked': c.get('landlocked', False), 'cap': (c['capital'] or [None])[0]})
json.dump(out, open('capitals.json','w'), indent=0)
print(len(out))
for r in out[:15]: print(r['pop'], r['name'], '|', r['cap'], '|', r['country'], r['lat'], r['lon'])
