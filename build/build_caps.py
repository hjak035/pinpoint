import json
wc = json.load(open('wc.json'))
by3 = {c['cca3']: c['name']['common'] for c in wc}
by2 = {c['cca2']: c for c in wc}
caps = json.load(open('capitals.json'))
FAMOUS = set("""London Paris Rome Berlin Madrid Lisbon Amsterdam Brussels Vienna Prague Budapest Warsaw Dublin Oslo Stockholm
Copenhagen Helsinki Athens Moscow Kyiv Bern Reykjavík Washington, D.C. Ottawa Mexico City Havana Brasília Buenos Aires Santiago
Lima Bogotá Caracas Cairo Nairobi Pretoria Rabat Tunis Algiers Addis Ababa Accra Lagos Abuja Beijing Tokyo Seoul Bangkok
Hanoi Jakarta Manila Singapore New Delhi Islamabad Kabul Tehran Baghdad Riyadh Jerusalem Ankara Canberra Wellington Doha
Abu Dhabi Kuwait City Damascus Beirut Amman Dhaka Kathmandu Ulaanbaatar Pyongyang Phnom Penh Nicosia Monaco Vatican City""".split('\n'))
FAMOUS = set(w.strip() for line in FAMOUS for w in [line] if w.strip())
FAMOUS = set("""London|Paris|Rome|Berlin|Madrid|Lisbon|Amsterdam|Brussels|Vienna|Prague|Budapest|Warsaw|Dublin|Oslo|Stockholm|Copenhagen|Helsinki|Athens|Moscow|Kyiv|Bern|Reykjavík|Washington|Ottawa|Mexico City|Havana|Brasília|Buenos Aires|Santiago|Lima|Bogotá|Caracas|Cairo|Nairobi|Pretoria|Rabat|Tunis|Algiers|Addis Ababa|Accra|Abuja|Beijing|Tokyo|Seoul|Bangkok|Hanoi|Jakarta|Manila|Singapore|New Delhi|Islamabad|Kabul|Tehran|Baghdad|Riyadh|Jerusalem|Ankara|Canberra|Wellington|Doha|Abu Dhabi|Kuwait City|Damascus|Beirut|Amman|Dhaka|Kathmandu|Ulaanbaatar|Pyongyang|Phnom Penh|Nicosia|Monaco|Vatican City|Rio|Luxembourg|Zagreb|Sarajevo|Belgrade|Bucharest|Sofia|Riga|Vilnius|Tallinn|Valletta""".split('|'))
out = []
for r in caps:
    c = by2.get(r['cc'])
    if not c or not c.get('unMember'): continue
    name = r['name']
    if name == 'Washington, D. C.': name = 'Washington, D.C.'
    nb = [by3[b] for b in c.get('borders', []) if b in by3]
    sub = c['subregion'] or c['region']
    bits = []
    if c.get('landlocked'): bits.append('a landlocked country')
    else: bits.append('a country')
    desc = f"Capital of {c['name']['common']}, {bits[0]} in {sub}"
    if nb:
        nbs = nb[:6]
        desc += '. Neighbours: ' + ', '.join(nbs[:-1]) + (' and ' + nbs[-1] if len(nbs) > 1 else nbs[0])
    else:
        desc += '. It has no land borders'
    desc += '.'
    pop = r['pop']
    tier = 1 if any(f and f in name for f in FAMOUS) else (2 if pop >= 1200000 else 3)
    out.append({'name': name, 'country': c['name']['common'], 'lat': r['lat'], 'lon': r['lon'],
                'tier': tier, 'clue': desc, 'kind': 'capital', 'pop': pop})
json.dump(out, open('caps_final.json','w'), indent=0)
from collections import Counter
print(len(out), Counter(x['tier'] for x in out))
for t in (1,2,3):
    print('T'+str(t), ', '.join(x['name'] for x in out if x['tier']==t))
