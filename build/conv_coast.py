import json, math, sys
d = json.load(open('world50.json'))
sx, sy = d['transform']['scale']; tx, ty = d['transform']['translate']
W = 1000.0
def merc(lon, lat):
    lat = max(-85.05112878, min(85.05112878, lat))
    s = math.sin(lat*math.pi/180)
    return ((lon+180)/360*W, (0.5 - math.log((1+s)/(1-s))/(4*math.pi))*W)
arcs=[]
for a in d['arcs']:
    x=y=0; pts=[]
    for p in a:
        x+=p[0]; y+=p[1]; pts.append((x*sx+tx, y*sy+ty))   # keep lon/lat; project later
    arcs.append(pts)
def ring(idx):
    pts=[]
    for i in idx:
        seg = arcs[~i][::-1] if i<0 else arcs[i]
        if pts: seg=seg[1:]
        pts.extend(seg)
    return pts
def rdp(pts, eps):
    if len(pts) < 3: return pts
    dmax=0; idx=0
    x1,y1=pts[0]; x2,y2=pts[-1]
    dx,dy=x2-x1,y2-y1; L=math.hypot(dx,dy)
    for i in range(1,len(pts)-1):
        px,py=pts[i]
        if L==0: dist=math.hypot(px-x1,py-y1)
        else: dist=abs(dy*px-dx*py+x2*y1-y2*x1)/L
        if dist>dmax: dmax=dist; idx=i
    if dmax>eps:
        return rdp(pts[:idx+1],eps)[:-1]+rdp(pts[idx:],eps)
    return [pts[0],pts[-1]]
def fmt(v):
    s=f"{v:.2f}".rstrip('0').rstrip('.')
    return s if s not in ('-0','') else '0'
OBJ=sys.argv[2] if len(sys.argv)>2 else 'land'
VAR=sys.argv[3] if len(sys.argv)>3 else 'COASTLINE'
EPS=float(sys.argv[1]) if len(sys.argv)>1 else 0.08
feats=[]
sys.setrecursionlimit(100000)
for g in d['objects'][OBJ]['geometries']:
    rings=[]
    if g['type']=='Polygon': rings=[ring(r) for r in g['arcs']]
    else:
        for poly in g['arcs']: rings+=[ring(r) for r in poly]
    parts=[]
    for r in rings:
        # unwrap longitudes so a ring that crosses the antimeridian stays continuous
        lons=[r[0][0]]
        for lon,_ in r[1:]:
            prev=lons[-1]
            while lon-prev>180: lon-=360
            while lon-prev<-180: lon+=360
            lons.append(lon)
        lats=[p[1] for p in r]
        polar = min(lats) <= -84 and (max(lons)-min(lons)) > 300
        proj=[merc(lo,la) for lo,la in zip(lons,lats)]
        # merc() clamps lon-wrapped values, so rebuild x from the unwrapped longitude
        proj=[((lo+180)/360*W, merc(0,la)[1]) for lo,la in zip(lons,lats)]
        xs=[p[0] for p in proj]; ys=[p[1] for p in proj]
        diag=math.hypot(max(xs)-min(xs), max(ys)-min(ys))
        pr = rdp(proj, min(EPS, diag/25))
        if len(pr)<3: continue
        if polar:                      # close the polar ring along the bottom edge
            pr = pr[:-1] + [(pr[-1][0],1010.0),(pr[0][0],1010.0)]
        copies=[0.0]
        if max(xs)>W: copies.append(-W)
        if min(xs)<0: copies.append(W)
        for off in copies:
            parts.append('M'+' '.join(f"{fmt(p[0]+off)},{fmt(p[1])}" for p in pr)+'Z')
    if parts: feats.append({'n': g.get('properties',{}).get('name','land'), 'd': ''.join(parts)})
js='window.'+VAR+'='+json.dumps(feats,separators=(',',':'))+';\n'
open(sys.argv[4] if len(sys.argv)>4 else 'coastline.js','w').write(js)
print('eps',EPS,'|',len(feats),'countries |',len(js),'bytes')
