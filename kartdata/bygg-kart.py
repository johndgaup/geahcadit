#!/usr/bin/env python3
"""Lager kart.js, kartet som følger med appen. Bruk: python3 kartdata/bygg-kart.py N1000MAPPE NATURALEARTHMAPPE UTFIL
N1000 Kartdata (GML, EPSG 4258): https://nedlasting.geonorge.no/geonorge/Basisdata/N1000Kartdata/GML/ (Kartverket, CC BY 4.0)
Nabolandene: https://github.com/nvkelso/natural-earth-vector, geojson/ne_10m_* (Natural Earth, fri bruk)
Krever shapely."""
import glob, json, sys
import xml.etree.ElementTree as ET
from shapely import make_valid
from shapely.geometry import LineString, Polygon, box, shape
from shapely.ops import linemerge, unary_union

N, E, OUT = sys.argv[1:4]
BOX, TOL = box(4, 57.5, 32, 71.6), .0015
tag = lambda e: e.tag.split('}')[1]

def features(theme, *names):
    for _, m in ET.iterparse(glob.glob(f'{N}/*N1000{theme}_GML.gml')[0]):
        if tag(m) != 'featureMember': continue
        f = m[0]
        if tag(f) in names: yield tag(f), f
        m.clear()
def coords(e):
    v = [float(x) for x in e.text.split()]
    return list(zip(v[1::2], v[::2]))
def ring(f):
    out = []
    for p in (x for x in f.iter() if tag(x) == 'PolygonPatch'):
        r = {'exterior': [], 'interior': []}
        for s in p:
            r[tag(s)].append(coords(next(x for x in s.iter() if tag(x) == 'posList')))
        out.append(make_valid(Polygon(r['exterior'][0], r['interior'])))
    return unary_union(out)
line = lambda f: LineString(coords(next(x for x in f.iter() if tag(x) == 'posList')))
text = lambda f, n: next((x.text or '' for x in f.iter() if tag(x) == n), '')

def world(name):
    for x in json.load(open(f'{E}/{name}.json'))['features']:
        if x['geometry']:
            g = make_valid(shape(x['geometry']))
            if g.intersects(BOX): yield x['properties'], g.intersection(BOX)

def parts(g): return [g] if g.geom_type in ('Polygon', 'LineString') else [p for q in getattr(g, 'geoms', []) for p in parts(q)]
def enc(c):
    o, px, py = [], 0, 0
    for x, y, *_ in c:
        x, y = round(x * 1000), round(y * 1000)
        if o and x == px and y == py: continue
        o += [x - px, y - py]; px, py = x, y
    return o
def polys(gs, least):
    return [[enc(r.coords) for r in [p.exterior, *(i for i in p.interiors if Polygon(i).area > least)]]
            for g in gs for p in parts(g.simplify(TOL)) if p.geom_type == 'Polygon' and p.area > least]
def lines(gs, least=.01):
    m = unary_union([p for g in gs for p in parts(g) if p.geom_type == 'LineString'])
    return [enc(p.coords) for p in parts(linemerge(m) if m.geom_type == 'MultiLineString' else m) if p.length > least for p in [p.simplify(TOL)]]

norge = unary_union([ring(f) for _, f in features('AdministrativeOmrader', 'Kommune')]).buffer(.0005)
hav = unary_union([ring(f) for _, f in features('Arealdekke', 'Havflate')])
out = lambda name: [g.difference(norge) for _, g in world(name)]
land = unary_union([*out('ne_10m_land'), norge.difference(hav)])
vann = [ring(f) for _, f in features('Arealdekke', 'Innsjø')] + out('ne_10m_lakes') + out('ne_10m_lakes_europe')
elv = [line(f) for _, f in features('Arealdekke', 'ElvBekk')] + out('ne_10m_rivers_lake_centerlines') + out('ne_10m_rivers_europe')
veg = [line(f) for _, f in features('Samferdsel', 'Veglenke') if text(f, 'vegkategori') in 'ER' and text(f, 'vegkategori')]
grense = [line(f) for _, f in features('AdministrativeOmrader', 'Riksgrense')] + out('ne_10m_admin_0_boundary_lines_land')

# Rekkefølgen avgjør hvilke navn som vises først når det er trangt. Under 90 er steder med prikk, over er natur.
RANK = {'by': 1, 'tettsted': 5, 'innsjø': 90, 'vidde': 91, 'fjellområde': 91, 'tettbebyggelse': 7, 'bygdelagBygd': 8, 'dalføre': 91, 'fjord': 90,
        'fjell': 92, 'vann': 90, 'grend': 8, 'elv': 90, 'øyISjø': 92, 'halvøyISjø': 92, 'landskapsområde': 91, 'dal': 92, 'isbre': 92, 'turisthytte': 9}
order, sted, seen = list(RANK), [], set()
for _, f in features('Stedsnavn', 'StedsnavnTekst'):
    t, n = text(f, 'navneobjekttype'), text(f, 'fulltekst')
    x, y = coords(next(x for x in f.iter() if tag(x) == 'posList'))[0]
    if t in RANK and n and (n, round(x), round(y)) not in seen:
        seen.add((n, round(x), round(y))); sted.append((order.index(t), [RANK[t], round(x * 1000), round(y * 1000), n]))
for p, g in world('ne_10m_populated_places'):
    if not norge.contains(g): sted.append((0 if p['SCALERANK'] < 7 else 1, [1 if p['SCALERANK'] < 7 else 5, round(g.x * 1000), round(g.y * 1000), p['NAME']]))
sted = [s for _, s in sorted(sted, key=lambda s: (s[0], s[1][3]))]

k = {'land': polys([land], 4e-6), 'vann': polys([make_valid(g) for g in vann], 4e-5), 'elv': lines(elv, .03), 'veg': lines(veg), 'grense': lines(grense), 'sted': sted,
     'kilde': 'N1000 © Kartverket (CC BY 4.0), forenklet. Nabolandene: Natural Earth.'}
s = 'window.KART=' + json.dumps(k, separators=(',', ':'), ensure_ascii=False) + ';\n'
open(OUT, 'w', encoding='utf-8').write(s)
print(len(s.encode()), {a: (len(b), len(json.dumps(b, separators=(',', ':')))) for a, b in k.items()})
