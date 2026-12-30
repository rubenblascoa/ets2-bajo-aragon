"""Datos para calcar Alcañiz: foto aerea PNOA (CC BY 4.0 scne.es) y relieve de 5 m del IGN, 4 x 3 km. Todo a data/grande (fuera de git).
Uso: python scripts/datos/descargar_replica.py"""
import os, urllib.request
from concurrent.futures import ThreadPoolExecutor
X0, Y0, L = 739600, 4546900, 1500                                  # UTM 30N; cuatro teselas de 1500 m
def lee(u): return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "map-tools/1.0"}), timeout=90).read()
def orto(ij):
    i, j = ij; f = f"data/grande/pnoa/{i}{j}.jpg"
    if not os.path.exists(f):
        b = f"{X0+i*L},{Y0+j*L},{X0+(i+1)*L},{Y0+(j+1)*L}"
        d = lee(f"https://www.ign.es/wms-inspire/pnoa-ma?SERVICE=WMS&REQUEST=GetMap&VERSION=1.3.0&LAYERS=OI.OrthoimageCoverage&STYLES=&CRS=EPSG:25830&BBOX={b}&WIDTH=4096&HEIGHT=4096&FORMAT=image/jpeg")
        assert d[:2] == b"\xff\xd8", d[:300]; open(f, "wb").write(d)
    return f, os.path.getsize(f)
W = 1008                                                            # ampliacion al oeste (avenida Zaragoza, decision 030): 14 losetas de 72 m
def oeste(j):
    f = f"data/grande/pnoa/w{j}.jpg"
    if not os.path.exists(f):
        d = lee(f"https://www.ign.es/wms-inspire/pnoa-ma?SERVICE=WMS&REQUEST=GetMap&VERSION=1.3.0&LAYERS=OI.OrthoimageCoverage&STYLES=&CRS=EPSG:25830&BBOX={X0-W},{Y0+j*L},{X0},{Y0+(j+1)*L}&WIDTH=2752&HEIGHT=4096&FORMAT=image/jpeg")
        assert d[:2] == b"\xff\xd8", d[:300]; open(f, "wb").write(d)
    return f, os.path.getsize(f)
def mdt():
    f = "data/grande/ign/mdt05_alcaniz_w.tif"
    if not os.path.exists(f):
        d = lee(f"https://servicios.idee.es/wcs-inspire/mdt?SERVICE=WCS&VERSION=2.0.1&REQUEST=GetCoverage&COVERAGEID=Elevacion25830_5&SUBSET=x({X0-W-200},{X0+2*L+200})&SUBSET=y({Y0-200},{Y0+2*L+200})&FORMAT=image/tiff")
        assert d[:2] in (b"II", b"MM"), d[:400]; open(f, "wb").write(d)
    return f, os.path.getsize(f)
if __name__ == "__main__":
    os.makedirs("data/grande/pnoa", exist_ok=True)
    with ThreadPoolExecutor(3) as p:
        m = p.submit(mdt); print(*p.map(orto, [(i, j) for i in (0, 1) for j in (0, 1)]), *p.map(oeste, (0, 1)))
        try: print(m.result())
        except Exception as e: print("relieve:", type(e).__name__, str(e)[:300])
