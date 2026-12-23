import json, time, urllib.parse, urllib.request
data = json.load(open('landmarks.json'))
data = [r for r in data if r['name'] != 'Rapa Nui Ahu Tongariki']
def geo(q):
    url='https://nominatim.openstreetmap.org/search?'+urllib.parse.urlencode({'q':q,'format':'json','limit':1,'accept-language':'en'})
    d=json.load(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'daily-geo-game/1.0'}),timeout=30))
    time.sleep(1.2)
    return d[0] if d else None
for row in data:
    if row['name'] == 'Varanasi Ghats':
        h = geo('Varanasi, Uttar Pradesh, India'); row.update(name='Varanasi', lat=round(float(h['lat']),4), lon=round(float(h['lon']),4), dn=h['display_name'], ok=True,
            clue='A holy city of ghats and cremation fires on the Ganges.')
        print(row['name'], row['lat'], row['lon'], h['display_name'][:70])
    if row['name'] == 'Marrakech Jemaa el-Fnaa':
        h = geo('Marrakesh, Morocco'); row.update(name='Marrakesh', lat=round(float(h['lat']),4), lon=round(float(h['lon']),4), dn=h['display_name'], ok=True)
        print(row['name'], row['lat'], row['lon'], h['display_name'][:70])
    if row['name'] == 'Pyramids of Gizeh Sphinx': row['name'] = 'Great Sphinx of Giza'
    if row['name'] == 'Pyramids of Nuku Hiva': row.update(name='Nuku Hiva', clue='The main island of the Marquesas, a remote archipelago 1,400 km north-east of Tahiti.')
    if row['name'] == 'Victoria Falls': row['country'] = 'Zambia / Zimbabwe'
    if row['name'] == 'Antarctic Peninsula Port Lockroy': row['name'] = 'Port Lockroy'
    if row['name'] == 'Maldives atolls': row['name'] = 'Male'
    if row['name'] == 'Vatican St Peter\'s Basilica': row['name'] = "St Peter's Basilica"
    if row['name'] == 'Mecca Grand Mosque': row['name'] = 'Great Mosque of Mecca'
    if row['name'] == 'Pyramids of Meroe': row['name'] = 'Meroe pyramids'
json.dump(data, open('landmarks.json','w'), indent=0)
print(len(data), 'entries, missing coords:', [r['name'] for r in data if 'lat' not in r])
