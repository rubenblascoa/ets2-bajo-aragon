"""Cuenta los edificios de Catastro por municipio y uso, y sus plantas. -> data/edificios.json"""
import glob, json, re, sys, zipfile
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
def uno(f):
    z = zipfile.ZipFile(f); b = p = None
    for n in z.namelist():
        if n.endswith("building.gml"): b = z.read(n).decode("utf-8")
        if n.endswith("buildingpart.gml"): p = z.read(n).decode("utf-8")
        if n.endswith(".xml"): t = z.read(n).decode("latin-1", "replace")
    usos = Counter(re.findall(r"<bu-ext2d:currentUse>([^<]*)", b)); pl = {}
    for m in re.finditer(r"<bu-core2d:localId>|<base:localId>([^<]+)_part\d+</base:localId>.*?numberOfFloorsAboveGround>(\d+)<", p, re.S):
        if m.group(1): pl[m.group(1)] = max(pl.get(m.group(1), 0), int(m.group(2)))
    alt = Counter(min(v, 6) for v in pl.values())
    return f[-9:-4], {"edificios": len(re.findall(r"<bu-ext2d:Building ", b)), "usos": dict(usos), "plantas": {str(k): alt[k] for k in sorted(alt)}}
if __name__ == "__main__":
    with ProcessPoolExecutor(6) as e: r = dict(e.map(uno, sorted(glob.glob("data/grande/catastro/*.zip")), chunksize=2))
    json.dump(r, open("data/edificios.json", "w"), indent=1)
    print(sum(x["edificios"] for x in r.values()), {k: x["edificios"] for k, x in r.items()}); print(r["44013"])
