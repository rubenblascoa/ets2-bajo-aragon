"""Edificios reales de Alcañiz (Catastro INSPIRE): cada cuerpo con su planta exacta y su numero de plantas. -> salida/replica_edificios.json
Uso: python scripts/datos/catastro_alcaniz.py"""
import json, re, zipfile, numpy as np
C, R = np.array([741000., 4548300.]), 2600.                        # Plaza de España, UTM 30N
z = zipfile.ZipFile("data/grande/catastro/44013.zip"); lee = lambda f: z.read(next(n for n in z.namelist() if n.endswith(f))).decode("utf-8")
num = lambda t, k: int((re.search(k+r">(\d+)", t) or [0, 0])[1])
I = {}
for t in re.findall(r"<bu-ext2d:Building .*?</bu-ext2d:Building>", lee("building.gml"), re.S):
    r = re.search(r"<bu-core2d:reference>(\w+)", t)
    if r: I[r[1]] = dict(uso=(re.search(r"currentUse>([^<]+)", t) or [0, "?"])[1].split("_", 1)[-1], ano=int((re.search(r"<bu-core2d:end>(\d{4})", t) or [0, 0])[1]))
S = {}
for t in re.findall(r"<bu-ext2d:BuildingPart .*?</bu-ext2d:BuildingPart>", lee("buildingpart.gml"), re.S):
    ref = re.search(r"<base:localId>(\w+)_part", t)[1]; n, b = num(t, "numberOfFloorsAboveGround"), num(t, "numberOfFloorsBelowGround")
    P = [np.array(p.split(), float).reshape(-1, 2) for p in re.findall(r"<gml:posList[^>]*>([^<]+)", t)]
    if n and np.hypot(*(P[0].mean(0)-C)) < R: S.setdefault(ref, []).append(dict(n=n, p=[p.round(2).tolist() for p in P]))
json.dump({r: dict(I.get(r, dict(uso="?", ano=0)), cuerpos=v) for r, v in S.items()}, open("salida/replica_edificios.json", "w"))
print(len(S), "edificios,", sum(map(len, S.values())), "cuerpos; con patios:", sum(len(c["p"]) > 1 for v in S.values() for c in v))
