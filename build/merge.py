import json, math
from collections import Counter
T1 = set("""Beijing|Tokyo|Seoul|Moscow|London|Paris|Berlin|Rome|Madrid|Lisbon|Amsterdam|Brussels|Vienna|Dublin|Oslo|Stockholm|Copenhagen|Helsinki|Athens|Prague|Warsaw|Budapest|Bern|Washington, D.C.|Ottawa|Mexico City|Havana|Brasília|Buenos Aires|Santiago|Lima|Bogotá|Cairo|Nairobi|Rabat|Tehran|Baghdad|Riyadh|Ankara|New Delhi|Bangkok|Jakarta|Manila|Hanoi|Singapore|Canberra|Wellington|Kyiv|Dhaka|Kabul|Pyongyang|Reykjavík|Vatican City|Monaco""".split('|'))
places = []
for r in json.load(open('caps_final.json')):
    n = 'Washington, D.C.' if r['name'].startswith('Washington') else r['name']
    t = 1 if n in T1 else max(r['tier'], 2)
    places.append({'n': n, 'c': r['country'], 'la': r['lat'], 'lo': r['lon'], 't': t, 'k': 'capital', 'h': r['clue']})
for r in json.load(open('landmarks.json')):
    places.append({'n': r['name'], 'c': r['country'], 'la': r['lat'], 'lo': r['lon'], 't': r['tier'], 'k': 'landmark', 'h': r['clue']})
# dedupe by name
seen = {}
for p in places: seen[p['n']] = p
places = list(seen.values())
print(len(places), Counter(p['t'] for p in places), Counter(p['k'] for p in places))
json.dump(places, open('places.json','w'), indent=0)
