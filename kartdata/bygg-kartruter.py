"""Lager kartrutene i kart/ for bruk uten dekning. Hele Finnmark og nabostrøkene, aldri bare ett område.

Nivå 13: N50 Raster (UTM35), nivå 12: N100 Raster (UTM33), nivå 9-11: toporaster fra cache.kartverket.no,
som Kartverket eier alene til og med nivå 11. Alt er © Kartverket, CC BY 4.0.
Bruk: python3 bygg-kartruter.py <mappe med n50/*.tif og n100/*.tif> <ut-mappe>   (trenger rasterio og Pillow)

Én fil per rute på nivå 9 (omtrent 28 x 28 km): 4 byte lengde (little endian), JSON [[z,x,y,lengde],...], så bildene (WebP).
"""
import concurrent.futures as cf, glob, io, json, os, struct, sys, urllib.request
import numpy as np, rasterio
from PIL import Image
from rasterio.coords import disjoint_bounds
from rasterio.enums import Resampling
from rasterio.transform import from_bounds
from rasterio.vrt import WarpedVRT
from rasterio.warp import transform_bounds

H = 20037508.342789244
INN, UT = sys.argv[1:3]
WMTS = 'https://cache.kartverket.no/v1/wmts/1.0.0/toporaster/default/webmercator/'
kilder = {}


def boks(z, x, y, n=1):
    s = 2 * H / 2**z
    return x * s - H, H - (y + n) * s, (x + n) * s - H, H - y * s


def flate(mappe, crs, z, x, y, n):
    """n x n ruter som ett bilde, eller None når ingen kilde dekker."""
    if mappe not in kilder:
        kilder[mappe] = [rasterio.open(f) for f in sorted(glob.glob(f'{INN}/{mappe}/*.tif'))]
    b = boks(z, x, y, n)
    lokal = transform_bounds('EPSG:3857', crs, *b)
    ut = None
    for d in kilder[mappe]:
        if disjoint_bounds(lokal, d.bounds):
            continue
        with WarpedVRT(d, src_crs=crs, crs='EPSG:3857', resampling=Resampling.cubic, add_alpha=True, transform=from_bounds(*b, 256 * n, 256 * n), width=256 * n, height=256 * n) as v:
            a = v.read()
        ut = a if ut is None else np.where(a[3:] > 127, a, ut)
    return None if ut is None else np.moveaxis(ut, 0, 2)


def webp(a):
    if a[:, :, 3].max() == 0 or a[:, :, :3].min() > 250:
        return None
    b = io.BytesIO()
    im = Image.fromarray(a)
    (im if a[:, :, 3].min() < 255 else im.convert('RGB')).save(b, 'WEBP', quality=40, method=6)
    return b.getvalue()


def hent(z, x, y):
    for _ in range(4):
        try:
            with urllib.request.urlopen(f'{WMTS}{z}/{y}/{x}.png', timeout=30) as r:
                return webp(np.asarray(Image.open(io.BytesIO(r.read())).convert('RGBA')))
        except Exception as e:
            feil = e
    raise feil


def rute(xy):
    x, y = xy
    navn = f'{UT}/{y}-{x}.bin'
    if os.path.exists(navn):
        return None
    grov = flate('n50', 'EPSG:25835', 9, x, y, 1)
    if grov is None:
        return None
    rgb = grov[:, :, :3].astype(int)
    hav = (rgb[:, :, 2] > 235) & (rgb[:, :, 0] < 235)
    land = ((grov[:, :, 3] > 127) & (rgb.min(2) < 250) & ~hav).mean()
    if land < .02:
        return None
    ut = []
    for z, mappe, crs in ((13, 'n50', 'EPSG:25835'), (12, 'n100', 'EPSG:25833')):
        k = 2**(z - 9)
        for i in range(0, k, 8):
            for j in range(0, k, 8):
                a = flate(mappe, crs, z, x * k + i, y * k + j, 8)
                if a is None:
                    continue
                for u in range(8):
                    for v in range(8):
                        b = webp(a[v * 256:v * 256 + 256, u * 256:u * 256 + 256])
                        if b:
                            ut.append((z, x * k + i + u, y * k + j + v, b))
    for z in (9, 10, 11):
        k = 2**(z - 9)
        for i in range(k):
            for j in range(k):
                b = hent(z, x * k + i, y * k + j)
                if b:
                    ut.append((z, x * k + i, y * k + j, b))
    topp = json.dumps([[z, i, j, len(b)] for z, i, j, b in ut], separators=(',', ':')).encode()
    with open(navn + '.tmp', 'wb') as f:
        f.write(struct.pack('<I', len(topp)) + topp + b''.join(b for *_, b in ut))
    os.rename(navn + '.tmp', navn)
    return y, x, os.path.getsize(navn), round(land, 2)


if __name__ == '__main__':
    os.makedirs(UT, exist_ok=True)
    b = [transform_bounds('EPSG:25835', 'EPSG:3857', *rasterio.open(f).bounds) for f in glob.glob(f'{INN}/n50/*.tif')]
    s = 2 * H / 512
    xs = range(int((min(q[0] for q in b) + H) / s), int((max(q[2] for q in b) + H) / s) + 1)
    ys = range(int((H - max(q[3] for q in b)) / s), int((H - min(q[1] for q in b)) / s) + 1)
    with cf.ProcessPoolExecutor(4) as p:
        for r in p.map(rute, [(x, y) for y in ys for x in xs]):
            if r:
                print(*r, flush=True)
    l = sorted([int(v) for v in f[:-4].split('-')] + [os.path.getsize(f'{UT}/{f}')] for f in os.listdir(UT) if f.endswith('.bin'))
    json.dump({'v': 1, 'ruter': l}, open(f'{UT}/liste.json', 'w'), separators=(',', ':'))
    print(len(l), 'ruter,', round(sum(r[2] for r in l) / 1e6), 'MB')
