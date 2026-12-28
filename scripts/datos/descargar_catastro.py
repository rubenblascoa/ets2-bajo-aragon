"""Baja del Catastro (INSPIRE) los edificios de los municipios del ambito a data/grande/catastro.
Uso: python scripts/datos/descargar_catastro.py <atom.xml de Teruel> <atom.xml de Zaragoza>"""
import os, re, sys, unicodedata, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
PUEBLOS = """ALCAÑIZ|ALCORISA|CALANDA|CASTELSERAS|HIJAR|LA PUEBLA DE HIJAR|SAMPER DE CALANDA|ANDORRA|MONROYO|VALDEALGORFA|MAS DE LAS MATAS|CASTELLOTE|AGUAVIVA|FOZ CALANDA|LOS OLMOS|LA MATA DE LOS OLMOS|GARGALLO|EJULVE|VILLARLUENGO|CANTAVIEJA|MOLINOS|BERGE|SENO|LA GINEBROSA|LA CAÑADA DE VERICH|LA CEROLLERA|BELMONTE DE SAN JOSE|TORREVELILLA|LA CODOÑERA|TORRECILLA DE ALCAÑIZ|LAS PARRAS DE CASTELLOTE|CASPE|AZAILA|LA ZOMA|CAÑADA DE BENATANDUZ|PITARQUE|MONTORO DE MEZQUITA""".split("|")
norma = lambda s: re.sub(r"[^A-Z ]", "", unicodedata.normalize("NFD", s.upper())).strip()
quiero, hay = {norma(p) for p in PUEBLOS}, {}
for f in sys.argv[1:]:
    x = open(f, encoding="latin-1").read()
    for u in re.findall(r'href="([^"]*A\.ES\.SDGC\.BU\.\d+\.zip)"', x):
        n = norma(re.search(r"/\d{5}-([^/]+)/", u).group(1))
        if n in quiero: hay[n] = u
print("no encontrados:", sorted(quiero - set(hay)))
def baja(par):
    n, u = par; d = f"data/grande/catastro/{re.search(r'(\d+)\.zip', u).group(1)}.zip"
    if not os.path.exists(d):
        p = urllib.parse.urlsplit(u)
        for cod in ("utf-8", "latin-1"):
            try: b = urllib.request.urlopen(urllib.request.Request(f"https://{p.netloc}{urllib.parse.quote(p.path, encoding=cod)}", headers={"User-Agent": "map-tools/1.0"}), timeout=60).read(); break
            except Exception as e: b = None; err = e
        if not b or b[:2] != b"PK": return f"{n}: FALLO {err if not b else 'no es zip'}"
        open(d, "wb").write(b)
    return f"{n}: {os.path.getsize(d) // 1024} KB"
with ThreadPoolExecutor(4) as p: print("; ".join(p.map(baja, sorted(hay.items()))))
