"""Turn the raw OSM outlines into compact extents on places.json.

Each place gets a radius `r` in km, and large features also get `g`: a list of
rings, each a flat [lat,lon,lat,lon,...] array. Scoring measures to the shape,
so anywhere on Lake Baikal or inside a city counts.
Cities are sized from population instead: OSM's admin boundaries are municipal,
and would make the Ogasawara Islands part of Tokyo.
"""
import json, math, sys

PLACES = sys.argv[1]
raw = json.load(open('extents_raw.json'))
caps = {c['name']: c for c in json.load(open('../caps_final.json'))}
places = json.load(open(PLACES))

def km(a, b):                      # a, b = (lat, lon)
    R = 6371.0088
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dp, dl = p2 - p1, math.radians(b[1] - a[1])
    h = math.sin(dp/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2 * R * math.asin(min(1, math.sqrt(h)))

def rings_of(geo):
    """Every ring in a geometry, as [(lat,lon), ...]."""
    t, c = geo['type'], geo['coordinates']
    if t == 'Point':        return []
    if t == 'LineString':   return [[(y, x) for x, y in c]]
    if t == 'MultiLineString': return [[(y, x) for x, y in l] for l in c]
    if t == 'Polygon':      return [[(y, x) for x, y in c[0]]]
    if t == 'MultiPolygon': return [[(y, x) for x, y in poly[0]] for poly in c]
    return []

def span_km(r):
    la = [p[0] for p in r]; lo = [p[1] for p in r]
    mid = math.radians((min(la)+max(la))/2)
    return ((max(lo)-min(lo))*111.32*math.cos(mid), (max(la)-min(la))*111.32)

def area_proxy(r):
    w, h = span_km(r); return w*h

def rdp(pts, tol):
    if len(pts) < 3: return pts
    a, b = pts[0], pts[-1]
    dx, dy = b[1]-a[1], b[0]-a[0]
    den = math.hypot(dx, dy) or 1e-12
    worst, idx = -1, 0
    for i in range(1, len(pts)-1):
        p = pts[i]
        d = abs(dy*(p[1]-a[1]) - dx*(p[0]-a[0])) / den
        if d > worst: worst, idx = d, i
    if worst <= tol: return [a, b]
    return rdp(pts[:idx+1], tol)[:-1] + rdp(pts[idx:], tol)

def thin(pts, tol, cap):
    # A closed ring starts and ends at the same point, which degenerates the
    # RDP baseline and collapses the whole thing to two points. Split it at the
    # vertex farthest from the start and simplify the two halves.
    closed = len(pts) > 3 and pts[0] == pts[-1]
    def once(t):
        if not closed: return rdp(pts, t)
        far = max(range(len(pts)), key=lambda i: (pts[i][0]-pts[0][0])**2 + (pts[i][1]-pts[0][1])**2)
        if far in (0, len(pts)-1): return rdp(pts, t)
        return rdp(pts[:far+1], t)[:-1] + rdp(pts[far:], t)
    out = once(tol)
    while len(out) > cap:
        tol *= 1.6
        out = once(tol)
    return out

def dist_to_rings(pt, rings):
    """0 inside any ring, else km to the nearest edge."""
    best = float('inf')
    for r in rings:
        if len(r) > 3 and inside(pt, r): return 0.0
        for i in range(len(r)-1):
            best = min(best, seg_km(pt, r[i], r[i+1]))
    return best

def inside(pt, ring):
    y, x, n, ins = pt[0], pt[1], len(ring), False
    j = n - 1
    for i in range(n):
        yi, xi = ring[i]; yj, xj = ring[j]
        if (yi > y) != (yj > y) and x < (xj-xi)*(y-yi)/((yj-yi) or 1e-12) + xi:
            ins = not ins
        j = i
    return ins

def seg_km(p, a, b):
    """Point-to-segment, flattened about the segment's latitude."""
    k = math.cos(math.radians((a[0]+b[0])/2))
    ax, ay = a[1]*k, a[0]; bx, by = b[1]*k, b[0]; px, py = p[1]*k, p[0]
    dx, dy = bx-ax, by-ay
    t = 0 if (dx == 0 and dy == 0) else max(0, min(1, ((px-ax)*dx + (py-ay)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-(ax+t*dx), py-(ay+t*dy)) * 111.32

report, used_geom = [], 0
for p in places:
    if p['k'] == 'capital':
        pop = max((caps.get(p['n']) or {}).get('pop') or 0, 20000)
        p['r'] = round(min(32, max(2.5, 3 * (pop/20000) ** 0.30)), 1)
        continue

    hit = (raw.get(p['n']) or {}).get('hit')
    pt = (p['la'], p['lo'])
    rings = rings_of(hit['geojson']) if hit and 'geojson' in hit else []
    rings = [r for r in rings if len(r) >= 2]
    if rings:
        rings.sort(key=area_proxy, reverse=True)
        big = area_proxy(rings[0])
        rings = [r for r in rings[:8] if area_proxy(r) >= big * 0.02 or len(rings) == 1]
        w, h = span_km([q for r in rings for q in r])
        diag = math.hypot(w, h)
        off = dist_to_rings(pt, rings)
        if diag > 2500 or off > 150:
            report.append(f"REJECT {p['n']:<32} span {diag:>6.0f} km, point {off:>5.0f} km away  [{raw[p['n']]['q']}]")
            rings = []
        else:
            tol = max(0.0006, diag / 120 / 111.32)
            dec = 4 if diag < 20 else 3
            out = []
            for r in rings:
                t = thin(r, tol, 44)
                if len(t) >= 2:
                    out.append([round(v, dec) for q in t for v in q])
            if sum(len(o) for o in out) > 240:          # keep the biggest parts only
                out = sorted(out, key=len, reverse=True)[:3]
            pts_total = sum(len(o)//2 for o in out)
            if pts_total < 5 or diag < 1.5:
                p['r'] = round(max(0.5, diag / 2), 1)
                report.append(f"radius {p['n']:<32} {p['r']:>6.1f} km  (outline too small to keep)")
                continue
            p['g'] = out
            used_geom += 1
            # a point outside its own shape (a town geocoded for a big feature)
            # would draw a marker in the wrong place: move it onto the shape.
            if off > 1:
                la = [q for o in out for q in o[0::2]]; lo = [q for o in out for q in o[1::2]]
                p['la'], p['lo'] = round(sum(la)/len(la), 5), round(sum(lo)/len(lo), 5)
                report.append(f"MOVED  {p['n']:<32} onto its outline ({off:.0f} km)")
            p['r'] = 0.3
            report.append(f"shape  {p['n']:<32} {diag:>6.0f} km span, {sum(len(o)//2 for o in out):>3} pts")
            continue
    # no usable outline: a radius from whatever extent the hit reported
    bb = [float(v) for v in hit['boundingbox']] if hit and 'boundingbox' in hit else None
    r = 0.8
    if bb:
        w = (bb[3]-bb[2]) * 111.32 * math.cos(math.radians(pt[0]))
        h = (bb[1]-bb[0]) * 111.32
        r = max(0.8, min(25, (w + h) / 4))
    p['r'] = round(r, 1)
    report.append(f"radius {p['n']:<32} {p['r']:>6.1f} km")

json.dump(places, open(PLACES, 'w'), ensure_ascii=False, separators=(',', ':'))
for line in sorted(report, key=lambda s: (s.split()[0] != 'REJECT', s.split()[0] != 'MOVED', s)):
    print(line)
print(f"\n{used_geom} with outlines, {len(places)-used_geom} with a radius")
