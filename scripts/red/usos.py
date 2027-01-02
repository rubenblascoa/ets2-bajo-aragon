"""Uso real del suelo (OpenStreetMap, ODbL) en cualquier punto del juego, con transiciones suaves entre parcelas.
Cada clase tiene su suelo y su vegetacion en CLASES; el generador lee los mismos indices."""
import hashlib, os
import json, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, map_coordinates
sys.path[:0] = ["scripts/datos", "scripts/red"]
from geo import utm
PASTO, LABRADO, RASTROJO, OLIVAR, MATORRAL, PINAR, ROCA, URBANO, HIERBA, RIBERA, TIERRA, ASFALTO = range(12)
#          suelo          vegetacion [(token, densidad)]      nombres comprobados en def/world/terrain_material.sii y vegetation.sii
# el numero es la superficie por planta: MAS ALTO = MENOS PLANTAS. Son las medianas de SCS en Iberia (ba11 plantas)
CLASES = [("dlc_it_31", [("10ibe", 300)]), ("ibe_26", []), ("dlc_it_32", []), ("ibe_09", [("5ibe", 80)]), ("ibe_01", [("v2_61i", 300), ("3ibe", 160)]), ("ibe_12", [("pines_01_ibe", 400), ("pines_03_ibe", 300)]),
          ("ibe_55", [("1ibe", 100)]), ("ibe_07", []), ("dlc_fr_3", [("2ibe", 350)]), ("dlc_fr_4", [("12ibe", 260), ("v2_75", 600)]), ("ibe_53", []), ("ibe_42", [])]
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
# dos zonas: la de Alcañiz a 10 m y la de la Ruta del Silencio a 20 m. (archivos, x0, x1, y0, y1, metros por punto)
ZONAS = [("data/grande/osm/suelo.json", X0, X1, Y0, Y1, PASO), ("data/grande/osm/suelo_silencio.json", 698000., 722000., 4485000., 4526000., 20.)]
def _raster(f, x0, x1, y0, y1, paso):
    im = Image.new("L", (int((x1-x0)/paso), int((y1-y0)/paso)), 255); d = ImageDraw.Draw(im); L = []
    q = lambda e: [((x-x0)/paso, (y1-y)/paso) for x, y in (utm(p["lat"], p["lon"]) for p in e["geometry"])]
    for e in json.load(open(f, encoding="utf-8"))["elements"]:
        W = [e] if e["type"] == "way" else [m for m in e.get("members", []) if m["type"] == "way" and m.get("role") == "outer" and "geometry" in m and m["geometry"][0] == m["geometry"][-1]]      # de las relaciones, los contornos cerrados
        for w in W:
            if len(w.get("geometry", [])) < 4 or e["tags"].get("natural") == "cliff": continue
            c = clase(e["tags"], e["id"])
            if c is not None: L.append((c, q(w), e["type"] == "way"))
        if e["tags"].get("natural") == "cliff" and "geometry" in e: L.append((ROCA, q(e), None))
    for c, p, v in sorted(L, key=lambda a: (a[2] is not False, a[0] == URBANO, a[0] == HIERBA, a[2] is None)): d.line(p, fill=c, width=3) if v is None else d.polygon(p, fill=c)
    for e in json.load(open("data/osm/agua.json", encoding="utf-8"))["elements"]:
        if e.get("tags", {}).get("waterway") == "river" and "geometry" in e: d.line(q(e), fill=RIBERA, width=int(110/paso))
    return np.array(im)
n = len(CLASES)
def _capas(z):
    """Las 10 capas de uso suavizadas a 12 y 50 m. Es lo que mas tarda: se guardan y se rehacen si cambian los datos o este archivo."""
    if not os.path.exists(z[0]): return None                          # dato grande sin descargar: campos inventados, como antes
    h = hashlib.sha1()
    for f in (__file__, z[0], "data/osm/agua.json"): h.update(open(f, "rb").read())
    c = f"salida/usos_{h.hexdigest()[:12]}.npy"
    if not os.path.exists(c):
        M = _raster(*z); t = f"{c}.{os.getpid()}.npy"; np.save(t, np.stack([gaussian_filter((M == k).astype(np.float32), s/z[5]) for s in (12., 50.) for k in range(10)])); os.replace(t, c)
    return np.load(c, mmap_mode="r")
CAPAS = [(z, c) for z in ZONAS if (c := _capas(z)) is not None]
_r = np.random.default_rng(7); _R = gaussian_filter(_r.standard_normal((1024, 1024)), 3, mode="wrap"); _R /= _R.std()
def ruido(p, k): return map_coordinates(_R, [p[..., 1]/k % 1023, p[..., 0]/k % 1023], order=1)
def parcela(p):
    """Donde OSM no tiene dato: campos inventados pero verosimiles (secano del Bajo Aragon), de unos 100 x 65 m y con lindes algo torcidas."""
    q = np.floor(np.stack([(p[..., 0]*.94+p[..., 1]*.34+7*ruido(p, 60.))/100, (p[..., 1]*.94-p[..., 0]*.34+7*ruido(p[..., ::-1], 60.))/65], -1)).astype(np.int64)
    h = (q[..., 0]*73856093 ^ q[..., 1]*19349663) % 100
    return np.select([h < 42, h < 60, h < 74, h < 86], [RASTROJO, LABRADO, PASTO, OLIVAR], MATORRAL)
def pesos(U, p, dentro):
    """U: UTM; p: posicion en el juego; dentro: 1 en el casco (1:2), 0 fuera (1:20). -> peso de cada clase, sumando 1."""
    W = np.zeros(p.shape[:-1]+(n,), np.float32)
    for (_, x0, x1, y0, y1, paso), C in CAPAS:
        rc = [(y1-U[..., 1])/paso-.5, (U[..., 0]-x0)/paso-.5]
        if not ((U[..., 0] > x0) & (U[..., 0] < x1) & (U[..., 1] > y0) & (U[..., 1] < y1)).any(): continue
        for c in range(10): W[..., c] += map_coordinates(C[c], rc, order=1, cval=0)*dentro+map_coordinates(C[c+10], rc, order=1, cval=0)*(1-dentro)
    f = 1-np.clip(W.sum(-1), 0, 1); np.put_along_axis(W, (c := parcela(p))[..., None], np.take_along_axis(W, c[..., None], -1)+f[..., None], -1); return W
def cuadros(W):
    """Suelo principal, segundo suelo y opacidad 0-15 del juego: en el limite entre dos, mitad y mitad por los dos lados."""
    o = np.argsort(-W, -1); a, b = o[..., 0], o[..., 1]; wa, wb = np.take_along_axis(W, a[..., None], -1)[..., 0], np.take_along_axis(W, b[..., None], -1)[..., 0]
    return a.astype("u1"), b.astype("u1"), np.clip(np.round(15*wb/np.maximum(wa+wb, 1e-6)), 0, 7).astype("u1")
