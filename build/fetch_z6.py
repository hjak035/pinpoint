import os, sys, time
from concurrent.futures import ThreadPoolExecutor
import urllib.request
LAYER = "BlueMarble_NextGeneration"; Z = 6
BASE = "https://gibs.earthdata.nasa.gov/wmts/epsg3857/best"
OUT = f"gibs/{LAYER}_{Z}"
os.makedirs(OUT, exist_ok=True)
def get(xy):
    x, y = xy
    p = f"{OUT}/{Z}_{x}_{y}.jpg"
    if os.path.exists(p) and os.path.getsize(p) > 0: return 1
    url = f"{BASE}/{LAYER}/default/GoogleMapsCompatible_Level8/{Z}/{y}/{x}.jpeg"
    for a in range(4):
        try:
            d = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent':'pinpoint-build/1.0'}), timeout=45).read()
            open(p,'wb').write(d); return 1
        except Exception as e:
            if a == 3: print('FAIL', x, y, e, flush=True); return 0
            time.sleep(1.5*(a+1))
n = 2**Z
jobs = [(x,y) for y in range(n) for x in range(n)]
ok = 0
with ThreadPoolExecutor(12) as ex:
    for i, r in enumerate(ex.map(get, jobs), 1):
        ok += r
        if i % 512 == 0: print(f'{i}/{len(jobs)}', flush=True)
print('downloaded ok:', ok, 'of', len(jobs))
