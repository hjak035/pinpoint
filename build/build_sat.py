"""Cut the downloaded GIBS tiles into the pyramid the game ships:
   sat/world.jpg  2048x2048 whole world (always loaded)
   sat/m/x_y.jpg  4x4 grid, 2048px each  (from the 8192px master)
   sat/f/x_y.jpg  8x8 grid, 2048px each  (from the 16384px master)
"""
import os, sys
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
OUT = sys.argv[1] if len(sys.argv) > 1 else 'sat'
Q = int(sys.argv[2]) if len(sys.argv) > 2 else 80
for d in ('', '/m', '/f'):
    os.makedirs(OUT + d, exist_ok=True)

def save(im, path):
    im.save(path, 'JPEG', quality=Q, optimize=True, progressive=True, subsampling=1)

def from_tiles(z, tx, ty, n):
    """Stitch an n x n block of 256px source tiles starting at tile (tx,ty)."""
    canvas = Image.new('RGB', (n * 256, n * 256))
    src = f'gibs/BlueMarble_NextGeneration_{z}'
    for dy in range(n):
        for dx in range(n):
            canvas.paste(Image.open(f'{src}/{z}_{tx+dx}_{ty+dy}.jpg'), (dx * 256, dy * 256))
    return canvas

# overview, straight from the z5 master
master5 = Image.open('master_z5.jpg')
save(master5.resize((2048, 2048), Image.LANCZOS), f'{OUT}/world.jpg')
print('world.jpg', os.path.getsize(f'{OUT}/world.jpg') // 1024, 'KB')

# mid level: 4x4 of 2048 from z5 (32x32 source tiles -> 8x8 each)
for y in range(4):
    for x in range(4):
        save(master5.crop((x*2048, y*2048, (x+1)*2048, (y+1)*2048)), f'{OUT}/m/{x}_{y}.jpg')
m = sum(os.path.getsize(f'{OUT}/m/{f}') for f in os.listdir(f'{OUT}/m'))
print('mid  16 tiles', m // 1024, 'KB')

# fine level: 8x8 of 2048 from z6 (64x64 source tiles -> 8x8 each)
for y in range(8):
    for x in range(8):
        save(from_tiles(6, x*8, y*8, 8), f'{OUT}/f/{x}_{y}.jpg')
f = sum(os.path.getsize(f'{OUT}/f/{n}') for n in os.listdir(f'{OUT}/f'))
print('fine 64 tiles', f // 1024, 'KB')
print('TOTAL', (os.path.getsize(f'{OUT}/world.jpg') + m + f) // 1024, 'KB')
