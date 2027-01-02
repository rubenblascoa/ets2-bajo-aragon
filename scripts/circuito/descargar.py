"""Baja lo que necesitan MotorLand y La Estanca: alturas MDT05 y ortofoto PNOA (IGN, CC BY 4.0 scne.es). No repite lo que ya esta en data/grande.
Uso: python scripts/circuito/descargar.py"""
import io, os, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
E0, N0, N1, LADO = 733900, 4548300, 4552300, 500      # UTM 30N; la ortofoto va en cuadros de 500 m a 50 cm por pixel
def pide(url): return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "map-tool/1.0"}), timeout=90).read()
def cuadro(k):
    x, y = E0+k[0]*LADO, N0+k[1]*LADO
    q = dict(SERVICE="WMS", VERSION="1.3.0", REQUEST="GetMap", LAYERS="OI.OrthoimageCoverage", STYLES="", CRS="EPSG:25830", BBOX=f"{x},{y},{x+LADO},{y+LADO}", WIDTH=1000, HEIGHT=1000, FORMAT="image/jpeg")
    return k, Image.open(io.BytesIO(pide("https://www.ign.es/wms-inspire/pnoa-ma?"+urllib.parse.urlencode(q)))).convert("RGB")
def orto(f):
    n = (N1-N0)//LADO; I = Image.new("RGB", (8000, n*1000))
    with ThreadPoolExecutor(6) as p:
        for (i, j), im in p.map(cuadro, [(i, j) for i in range(8) for j in range(n)]): I.paste(im, (i*1000, (n-1-j)*1000))
    I.save(f, quality=92)
def alturas(f, x0, x1, y0, y1):
    d = pide(f"https://servicios.idee.es/wcs-inspire/mdt?SERVICE=WCS&VERSION=2.0.1&REQUEST=GetCoverage&COVERAGEID=Elevacion25830_5&SUBSET=x({x0},{x1})&SUBSET=y({y0},{y1})&FORMAT=image/tiff"); open(f, "wb").write(d)
if __name__ == "__main__":
    os.makedirs("data/grande/ign", exist_ok=True); os.makedirs("data/grande/pnoa", exist_ok=True); falta = lambda f: not os.path.exists(f)
    if falta(f := "data/grande/ign/mdt05_oeste.tif"): alturas(f, 733700, 737900, 4548000, 4552500)
    if falta(f := "data/grande/ign/mdt05_circuito.tif"): alturas(f, 733700, 737100, 4550100, 4552500)
    if falta(f := "data/grande/pnoa/oeste_50cm.jpg"): orto(f)
    if falta(f := "data/grande/pnoa/circuito_50cm.jpg"): Image.open("data/grande/pnoa/oeste_50cm.jpg").crop((0, 0, 6000, 4000)).save(f, quality=92)      # la esquina noroeste
