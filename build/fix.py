import json, time, urllib.parse, urllib.request
fixes = {
 'Hermitage Museum': 'State Hermitage Museum, Saint Petersburg, Russia',
 'Varanasi Ghats': 'Dashashwamedh Ghat, Varanasi, India',
 'Cappadocia': 'Goreme, Nevsehir, Turkey',
 'Marrakech Jemaa el-Fnaa': 'Jemaa el-Fnaa, Marrakesh, Morocco',
 'Pyramids of Gizeh Sphinx': 'Sphinx, Giza, Egypt',
}
data = json.load(open('landmarks.json'))
for row in data:
    q = fixes.get(row['name'])
    if not q: continue
    url = 'https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode({'q': q, 'format': 'json', 'limit': 1, 'accept-language': 'en'})
    d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'daily-geo-game/1.0'}), timeout=30))
    if d:
        row.update(lat=round(float(d[0]['lat']),4), lon=round(float(d[0]['lon']),4), dn=d[0]['display_name'], ok=True)
        print(row['name'], '->', d[0]['display_name'][:90], row['lat'], row['lon'])
    else:
        print('STILL NOHIT', row['name'])
    time.sleep(1.2)
json.dump(data, open('landmarks.json','w'), indent=0)
for row in data:
    if row['name'] in ('Victoria Falls','Antarctic Peninsula Port Lockroy','Rapa Nui Ahu Tongariki','Moai of Easter Island','Socotra','Leptis Magna','Nuuk'):
        print('  ', row['name'], row.get('lat'), row.get('lon'), '|', row.get('dn','')[:80])
