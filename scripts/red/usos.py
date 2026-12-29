"""Uso real del suelo (OpenStreetMap, ODbL) en cualquier punto del juego, con transiciones suaves entre parcelas.
Cada clase tiene su suelo y su vegetacion en CLASES; el generador lee los mismos indices."""
import json, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, map_coordinates
sys.path[:0] = ["scripts/datos", "scripts/red"]
from geo import utm
PASTO, LABRADO, RASTROJO, OLIVAR, MATORRAL, PINAR, ROCA, URBANO, HIERBA, RIBERA, TIERRA, ASFALTO = range(12)
#          suelo          vegetacion [(token, densidad)]      nombres comprobados en def/world/terrain_material.sii y vegetation.sii
CLASES = [("dlc_it_31", [("10ibe", 90)]), ("ibe_26", []), ("dlc_it_32", []), ("ibe_09", [("5ibe", 260)]), ("ibe_01", [("3ibe", 220), ("11ibe", 60)]), ("ibe_12", [("pines_01_ibe", 260), ("pines_03_ibe", 120)]),
          ("ibe_19", [("1ibe", 70)]), ("ibe_07", []), ("dlc_fr_3", [("2ibe", 60)]), ("dlc_fr_4", [("v2_75", 260), ("12ibe", 60)]), ("ibe_09", []), ("ibe_42", [])]
PASO = 10.; X0, X1, Y0, Y1 = 720000., 757000., 4533000., 4567000.      # UTM 30N, metros
NX, NY = int((X1-X0)/PASO), int((Y1-Y0)/PASO)

def clase(t, i):
    lu, na = t.get("landuse"), t.get("natural")
    if lu in ("residential", "industrial", "retail", "commercial", "farmyard", "quarry", "landfill", "brownfield", "cemetery"): return URBANO
    if lu in ("orchard", "vineyard"): return OLIVAR
    if lu == "forest" or na == "wood": return PINAR
    if na in ("scrub", "heath"): return MATORRAL
    if na == "bare_rock": return ROCA
    if lu in ("grass", "village_green", "allotments") or t.get("leisure") in ("park", "garden") or t.get("crop") in ("alfalfa", "rice"): return HIERBA
    if lu == "farmland": return LABRADO if i % 5 < 2 else RASTROJO        # el dato no dice en que fase esta el campo: dos de cada cinco, labrados
    if na == "grassland": return PASTO
def _raster():
    im = Image.new("L", (NX, NY), 255); d = ImageDraw.Draw(im); L = []
    q = lambda e: [((x-X0)/PASO, (Y1-y)/PASO) for x, y in (utm(p["lat"], p["lon"]) for p in e["geometry"])]
    for e in json.load(open("data/grande/osm/suelo.json", encoding="utf-8"))["elements"]:
        if e["type"] != "way" or len(e.get("geometry", [])) < 4: continue
        c = clase(e["tags"], e["id"])
        if c is not None: L.append((c, q(e)))
    for c, p in sorted(L, key=lambda a: (a[0] == URBANO, a[0] == HIERBA)): d.polygon(p, fill=c)
    for e in json.load(open("data/osm/agua.json", encoding="utf-8"))["elements"]:
        if e.get("tags", {}).get("waterway") == "river" and "geometry" in e: d.line(q(e), fill=RIBERA, width=11)
    return np.array(im)
M = _raster(); n = len(CLASES)
_capas = {}
def _capa(c, s):
    if (c, s) not in _capas: _capas[c, s] = gaussian_filter((M == c).astype(np.float32), s)
    return _capas[c, s]
_r = np.random.default_rng(7); _R = gaussian_filter(_r.standard_normal((1024, 1024)), 3, mode="wrap"); _R /= _R.std()
def ruido(p, k): return map_coordinates(_R, [p[..., 1]/k % 1023, p[..., 0]/k % 1023], order=1)
def pesos(U, p, dentro):
    """U: UTM; p: posicion en el juego; dentro: 1 en el casco (1:2), 0 fuera (1:20). -> peso de cada clase, sumando 1."""
    rc = [(Y1-U[..., 1])/PASO-.5, (U[..., 0]-X0)/PASO-.5]; W = np.zeros(p.shape[:-1]+(n,), np.float32)
    for c in range(10):
        W[..., c] = map_coordinates(_capa(c, 1.2), rc, order=1, cval=0)*dentro+map_coordinates(_capa(c, 5.), rc, order=1, cval=0)*(1-dentro)
    f = 1-np.clip(W.sum(-1), 0, 1); a = ruido(p, 9.)                    # sin dato: secano con manchas de matorral
    W[..., PASTO] += f*np.clip(.5+a, 0, 1); W[..., MATORRAL] += f*np.clip(.5-a, 0, 1); return W
def cuadros(W):
    """Suelo principal, segundo suelo y opacidad 0-15 del juego: en el limite entre dos, mitad y mitad por los dos lados."""
    o = np.argsort(-W, -1); a, b = o[..., 0], o[..., 1]; wa, wb = np.take_along_axis(W, a[..., None], -1)[..., 0], np.take_along_axis(W, b[..., None], -1)[..., 0]
    return a.astype("u1"), b.astype("u1"), np.clip(np.round(15*wb/np.maximum(wa+wb, 1e-6)), 0, 7).astype("u1")
