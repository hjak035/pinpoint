"""Download a GIBS EPSG:3857 layer at zoom Z and stitch it into one image."""
import sys, os, io, time
from concurrent.futures import ThreadPoolExecutor
import urllib.request
from PIL import Image

BASE = "https://gibs.earthdata.nasa.gov/wmts/epsg3857/best"
TMS = "GoogleMapsCompatible_Level8"

def tile(layer, z, x, y, outdir):
    path = f"{outdir}/{z}_{x}_{y}.jpg"
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return path
    url = f"{BASE}/{layer}/default/{TMS}/{z}/{y}/{x}.jpeg"
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'pinpoint-build/1.0'})
            data = urllib.request.urlopen(req, timeout=40).read()
            with open(path, 'wb') as f:
                f.write(data)
            return path
        except Exception as e:
            if attempt == 3:
                print('FAIL', url, e)
                return None
            time.sleep(1.5 * (attempt + 1))

def grab(layer, z, outdir, workers=8):
    os.makedirs(outdir, exist_ok=True)
    n = 2 ** z
    jobs = [(x, y) for y in range(n) for x in range(n)]
    done = 0
    with ThreadPoolExecutor(workers) as ex:
        futs = {ex.submit(tile, layer, z, x, y, outdir): (x, y) for x, y in jobs}
        for f in futs:
            pass
        for f in futs:
            f.result(); done += 1
            if done % 128 == 0:
                print(f'  {done}/{len(jobs)}', flush=True)
    canvas = Image.new('RGB', (n * 256, n * 256))
    missing = 0
    for x, y in jobs:
        p = f"{outdir}/{z}_{x}_{y}.jpg"
        if os.path.exists(p):
            try: canvas.paste(Image.open(p), (x * 256, y * 256))
            except Exception: missing += 1
        else: missing += 1
    print('missing tiles:', missing)
    return canvas

if __name__ == '__main__':
    layer, z, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    img = grab(layer, z, f'gibs/{layer}_{z}')
    img.save(out, quality=88)
    print(out, img.size)
