import json, math
d = json.load(open('world110.json'))
sx, sy = d['transform']['scale']; tx, ty = d['transform']['translate']
arcs=[]
for a in d['arcs']:
    x=y=0; pts=[]
    for p in a:
        x+=p[0]; y+=p[1]; pts.append((x*sx+tx, y*sy+ty))
    arcs.append(pts)
def ring(idx):
    pts=[]
    for i in idx:
        seg = arcs[~i][::-1] if i<0 else arcs[i]
        if pts: seg=seg[1:]
        pts.extend(seg)
    return pts
rings=[]
for g in d['objects']['countries']['geometries']:
    if g['type']=='Polygon': rings += [ring(r) for r in g['arcs']]
    else:
        for poly in g['arcs']: rings += [ring(r) for r in poly]
def inside(lon, lat, r):
    c=False; n=len(r)
    for i in range(n):
        x1,y1=r[i]; x2,y2=r[(i+1)%n]
        if (y1>lat)!=(y2>lat):
            if lon < x1+(lat-y1)/(y2-y1)*(x2-x1): c=not c
    return c
def seg_km(lon,lat,r):
    best=1e9; k=math.cos(math.radians(lat))
    for i in range(len(r)-1):
        x1,y1=r[i]; x2,y2=r[i+1]
        dx=(x2-x1)*k; dy=y2-y1
        px=(lon-x1)*k; py=lat-y1
        L=dx*dx+dy*dy
        t=0 if L==0 else max(0,min(1,(px*dx+py*dy)/L))
        ddx=px-t*dx; ddy=py-t*dy
        best=min(best, math.hypot(ddx,ddy))
    return best*111.32
res=[]
for p in json.load(open('places.json')):
    lon,lat=p['lo'],p['la']
    cand=[r for r in rings if min(x for x,_ in r)-6<=lon<=max(x for x,_ in r)+6 and min(y for _,y in r)-6<=lat<=max(y for _,y in r)+6]
    on = any(inside(lon,lat,r) for r in cand)
    dist = min([seg_km(lon,lat,r) for r in cand], default=9999)
    if not on and dist>50: res.append((round(dist), p['n'], p['c']))
res.sort(reverse=True)
print(len(res),'places with no land under the pin')
for r in res: print(' ', r)
