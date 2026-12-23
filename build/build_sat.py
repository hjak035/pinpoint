"""Cut the downloaded GIBS imagery into an XYZ-shaped pyramid of 2048px tiles:
     sat/0/0_0.jpg      whole world
     sat/1/x_y.jpg      2x2
     sat/2/x_y.jpg      4x4
     sat/3/x_y.jpg      8x8
These are ordinary {z}/{x}/{y} web-map tiles, just 2048px instead of 256px, so
the same code can draw them or a remote tile service.
"""
import os, sys
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
OUT = sys.argv[1] if len(sys.argv) > 1 else 'sat'
Q = int(sys.argv[2]) if len(sys.argv) > 2 else 80

def save(im, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, 'JPEG', quality=Q, optimize=True, progressive=True, subsampling=1)

def stitch(z, tx, ty, n):
    """n x n block of 256px GIBS tiles starting at (tx,ty)."""
    c = Image.new('RGB', (n*256, n*256))
    src = f'gibs/BlueMarble_NextGeneration_{z}'
    for dy in range(n):
        for dx in range(n):
            c.paste(Image.open(f'{src}/{z}_{tx+dx}_{ty+dy}.jpg'), (dx*256, dy*256))
    return c

m5 = Image.open('master_z5.jpg')                      # 8192px world
save(m5.resize((2048, 2048), Image.LANCZOS), f'{OUT}/0/0_0.jpg')
half = m5.resize((4096, 4096), Image.LANCZOS)         # z1: 2x2 of 2048
for y in range(2):
    for x in range(2):
        save(half.crop((x*2048, y*2048, (x+1)*2048, (y+1)*2048)), f'{OUT}/1/{x}_{y}.jpg')
for y in range(4):                                     # z2: 4x4, straight from the 8192 master
    for x in range(4):
        save(m5.crop((x*2048, y*2048, (x+1)*2048, (y+1)*2048)), f'{OUT}/2/{x}_{y}.jpg')
for y in range(8):                                     # z3: 8x8, from the 16384 master
    for x in range(8):
        save(stitch(6, x*8, y*8, 8), f'{OUT}/3/{x}_{y}.jpg')

total = 0
for z in range(4):
    s = sum(os.path.getsize(f'{OUT}/{z}/{f}') for f in os.listdir(f'{OUT}/{z}'))
    print(f'z{z}: {len(os.listdir(f"{OUT}/{z}")):>2} tiles  {s//1024:>6} KB')
    total += s
print('TOTAL', total // 1024, 'KB')
