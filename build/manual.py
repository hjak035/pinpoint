"""Hand corrections after the automatic pass: features OSM only knew as a point,
and a few where it returned an administrative region instead of the thing itself.
Radii are in km, axes are centre-lines that get the radius as their half-width."""
import json, sys
P = sys.argv[1]
R = {
    # OSM had only a point for these
    'Ha Long Bay': 22, 'Mount Everest': 8, 'Mount Fuji': 10, 'Matterhorn': 5,
    'Mount Kailash': 8, 'Mount Sinai': 6, 'Uluru': 5, 'Amazon Meeting of Waters': 12,
    'Angel Falls': 4, 'Pompeii': 1.5, 'Great Zimbabwe': 2, 'Meroe pyramids': 4,
    'Havana Malecon': 4, 'Port Lockroy': 5, 'Panama Canal Miraflores Locks': 2,
    'Great Sphinx of Giza': 0.6, 'Marina Bay Sands': 0.6, 'Christ the Redeemer': 0.6,
    'Dubrovnik Old Town': 0.8, 'Big Ben': 0.5, 'Sossusvlei': 10,
    'Svalbard Longyearbyen': 80,        # anywhere on Spitsbergen should count
    'Cappadocia': 40,                   # the region, not just Göreme
    'Carthage': 6, 'Timbuktu': 8, 'Varanasi': 12, 'Bagan': 6, 'Nuuk': 8,
    # OSM gave an administrative area far larger than the landmark
    'Cartagena walled city': 1.5,       # was the whole municipality, 79 km
    'Mount Kilimanjaro': 15,            # was Kilimanjaro Region, 112 km
}
# Long, thin features: a centre-line plus a half-width beats any circle.
AXIS = {
    'Great Barrier Reef': ([[-9.3,143.8],[-12.5,144.6],[-15.5,146.0],[-18.5,147.9],[-21.0,150.2],[-23.6,152.1]], 70),
    'Atacama Desert':     ([[-18.6,-70.1],[-21.5,-69.6],[-24.5,-69.5],[-27.2,-69.9]], 110),
}
places = json.load(open(P))
hit = 0
for p in places:
    if p['n'] in AXIS:
        pts, r = AXIS[p['n']]
        p['g'] = [[v for q in pts for v in q]]
        p['r'] = r
        p['la'] = round(sum(q[0] for q in pts)/len(pts), 5)
        p['lo'] = round(sum(q[1] for q in pts)/len(pts), 5)
        hit += 1
    elif p['n'] in R:
        p.pop('g', None)
        p['r'] = R[p['n']]
        hit += 1
# keep the data small: no place needs more than ~50 points
for p in places:
    g = p.get('g')
    if not g: continue
    while sum(len(r)//2 for r in g) > 50 and len(g) > 1:
        g.remove(min(g, key=len))
    if sum(len(r)//2 for r in g) > 50:
        r = max(g, key=len); step = (len(r)//2) // 48 + 1
        pts = list(zip(r[0::2], r[1::2]))
        kept = pts[::step]
        if kept[-1] != pts[-1]: kept.append(pts[-1])
        g[g.index(r)] = [v for q in kept for v in q]
json.dump(places, open(P, 'w'), ensure_ascii=False, separators=(',', ':'))
print(f'{hit} corrected')
print('with outline:', sum(1 for p in places if p.get('g')))
print('max points:  ', max(sum(len(r)//2 for r in p['g']) for p in places if p.get('g')))
print('radius range:', min(p['r'] for p in places), '-', max(p['r'] for p in places), 'km')
