import csv, json, time, urllib.parse, urllib.request
out = []
rows = list(csv.reader(open('landmarks.tsv'), delimiter='\t'))
for i, r in enumerate(rows):
    if len(r) < 5: print('BADROW', r); continue
    name, q, country, tier, clue = r[0], r[1], r[2], int(r[3]), r[4]
    url = 'https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode(
        {'q': q, 'format': 'json', 'limit': 1, 'accept-language': 'en'})
    req = urllib.request.Request(url, headers={'User-Agent': 'daily-geo-game/1.0'})
    try:
        d = json.load(urllib.request.urlopen(req, timeout=30))
    except Exception as e:
        print('ERR', name, e); d = []
    if not d:
        print('NOHIT', name, '|', q); out.append({'name': name, 'country': country, 'tier': tier, 'clue': clue, 'ok': False})
    else:
        h = d[0]
        dn = h['display_name']
        ok = country.lower().split()[-1] in dn.lower()
        out.append({'name': name, 'country': country, 'tier': tier, 'clue': clue,
                    'lat': round(float(h['lat']), 4), 'lon': round(float(h['lon']), 4),
                    'match': h.get('name', ''), 'dn': dn, 'ok': ok})
        if not ok: print('CHECK', name, '->', dn)
    time.sleep(1.15)
json.dump(out, open('landmarks.json', 'w'), indent=0)
print('done', len(out), 'ok:', sum(1 for x in out if x.get('ok')))
