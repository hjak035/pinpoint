import json, math
d = json.load(open('world110.json'))
sx, sy = d['transform']['scale']; tx, ty = d['transform']['translate']
arcs = []
for a in d['arcs']:
    x = y = 0; pts = []
    for p in a:
        x += p[0]; y += p[1]; pts.append((x*sx+tx, y*sy+ty))
    arcs.append(pts)
bbox = {}
for g in d['objects']['countries']['geometries']:
    idxs = []
    if g['type']=='Polygon': idxs=[i for r in g['arcs'] for i in r]
    else: idxs=[i for poly in g['arcs'] for r in poly for i in r]
    xs=[]; ys=[]
    for i in idxs:
        for p in arcs[i if i>=0 else ~i]: xs.append(p[0]); ys.append(p[1])
    bbox[g['properties']['name']] = (min(xs),min(ys),max(xs),max(ys))
alias = {'United States':'United States of America','Czechia':'Czechia','Vatican City':'Italy','Singapore':'Malaysia',
 'Zambia / Zimbabwe':'Zambia','French Polynesia':None,'Christmas Island':None,'Antarctica':'Antarctica','Greenland':'Greenland',
 'Maldives':None,'Bahrain':None,'Monaco':'France','Liechtenstein':'Austria','San Marino':'Italy','Andorra':'Spain','Malta':None,
 'Mauritius':None,'Seychelles':None,'Comoros':None,'Cape Verde':None,'Sao Tome and Principe':None,'Tonga':None,'Samoa':None,
 'Kiribati':None,'Tuvalu':None,'Nauru':None,'Marshall Islands':None,'Micronesia':None,'Palau':None,'Barbados':None,
 'Saint Lucia':None,'Grenada':None,'Antigua and Barbuda':None,'Dominica':None,'Saint Kitts and Nevis':None,
 'Saint Vincent and the Grenadines':None,'Bermuda':None,'Hong Kong':'China','Macau':'China','Gibraltar':'Spain'}
bad=[]
for r in json.load(open('landmarks.json')):
    c = alias.get(r['country'], r['country'])
    if c is None: continue
    b = bbox.get(c)
    if not b: bad.append((r['name'], r['country'], 'NO COUNTRY POLY')); continue
    lo,la = r['lon'], r['lat']; t=1.5
    if not (b[0]-t<=lo<=b[2]+t and b[1]-t<=la<=b[3]+t):
        bad.append((r['name'], r['country'], f"{la},{lo} outside {tuple(round(v,1) for v in b)}"))
print('suspect:', len(bad))
for x in bad: print(' ', x)
