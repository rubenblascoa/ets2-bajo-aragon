"""Nombres de calles, barrios y entradas de Alcañiz para el mapa del juego (pedido por Rubén, decision 024).
Lee data/nombres_mapa.csv (nombre;tipo;sitio) y OSM. sitio: vacio = la calle de ese nombre en OSM; pieza:<cruce>; juego:x,z; o lat,lon.
-> mod/material/ui/map/road/road_ba11_NN.{dds,tobj,mat}, mod/def/world/overlay.ba11.sii y data/rotulos.json   Uso: python scripts/red/rotulos.py"""
import csv, json, os, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import matplotlib
sys.path[:0] = ["scripts/datos", "scripts/red"]; sys.stdout.reconfigure(encoding="utf-8")
from rio import _g, rio
RUTA = "material/ui/map/road"; os.makedirs(f"mod/{RUTA}", exist_ok=True); os.makedirs("mod/def/world", exist_ok=True)
# el juego dibuja cada rotulo en un cuadrado fijo (icon_size de map_data.sii, 37 pixeles a 1080p con el zoom maximo): texto en lineas y lienzo cuadrado
COLOR = {"calle": (255, 255, 255), "avenida": (255, 255, 255), "zona": (255, 214, 120), "entrada": (150, 220, 255), "pueblo": (255, 255, 255), "comarca": (255, 214, 120), "agua": (120, 190, 255)}
LADO, SEP = 64, 50.; LETRA = os.path.join(matplotlib.get_data_path(), "fonts/ttf/DejaVuSans-Bold.ttf")       # letra libre; SEP = metros minimos entre rotulos
# zooms 0-1 navegador 3D, 2-3 minimapa, 4 mapa de cerca, 5 medio, 6-7 Europa. El bit 17+n del elemento lo esconde en el zoom n (visto en el juego)
OCULTO = {"calle": (2, 3, 5, 6, 7), "avenida": (2, 3, 5, 6, 7), "agua": (2, 3, 5, 6, 7), "zona": (3, 5, 6, 7), "entrada": (3, 5, 6, 7), "pueblo": (3, 6, 7), "comarca": (3, 6, 7)}
def dibuja(t, color):
    L = t.split("|"); im = Image.new("RGBA", (LADO, LADO), (0, 0, 0, 0)); d = ImageDraw.Draw(im); alto = LADO/len(L)
    tam = next(k for k in range(26, 6, -1) if k*1.12 <= alto and max(ImageFont.truetype(LETRA, k).getlength(x) for x in L) <= LADO-5); f = ImageFont.truetype(LETRA, tam)
    for i, x in enumerate(L): d.text((LADO/2, LADO/2+(i-(len(L)-1)/2)*tam*1.08), x, font=f, fill=color+(255,), stroke_width=2, stroke_fill=(20, 24, 30, 255), anchor="mm")
    return im, tam
def dds(im):
    an, al = im.size; a = np.asarray(im)[..., [2, 1, 0, 3]].tobytes()             # A8R8G8B8 sin comprimir, sin mipmaps
    return b"DDS "+struct.pack("<7I44x", 124, 0x100F, al, an, an*4, 0, 0)+struct.pack("<8I", 32, 0x41, 0, 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000)+struct.pack("<5I", 0x1000, 0, 0, 0, 0)+a
def tobj(ruta): r = ruta.encode(); return bytes.fromhex("010ab17000000000000000000000000000000000010000000200030302000202"+"0000000000010000")+struct.pack("<II", len(r), 0)+r     # igual que los de road_es_*
calles = {}; SAL = json.load(open("data/salidas_ciudad.json", encoding="utf-8"))
for e in json.load(open("data/osm/alcaniz_vias.json", encoding="utf-8"))["elements"]:
    n = e.get("tags", {}).get("name")
    if n and "geometry" in e: calles.setdefault(n, []).extend((p["lat"], p["lon"]) for p in e["geometry"])
PZ = {p["nombre"]: p["centro"] for p in json.load(open("data/red.json", encoding="utf-8"))["piezas"]}; S = []; hoja = []; puestos = []; EJE = np.array(rio(json.load(open("data/red.json", encoding="utf-8"))))
for i, r in enumerate(csv.DictReader(open("data/nombres_mapa.csv", encoding="utf-8"), delimiter=";")):
    s = r["sitio"]
    q = EJE if s == "rio" else np.array([SAL[s[7:]]["p"]]) if s.startswith("salida:") else np.array([PZ[s[6:]]]) if s.startswith("pieza:") else np.array([list(map(float, s[6:].split(",")))]) if s.startswith("juego:") else np.array([_g(*map(float, s.split(",")))]) if s else np.array([_g(*c) for c in calles[r["nombre"]]])
    libre = np.array([all(np.hypot(*(p-o)) > SEP for o in puestos) for p in q]); nombre = r["rotulo"].replace("-|", "").replace("|", " ")
    if not libre.any(): print("no cabe:", nombre); continue                      # manda el orden del csv
    p = q[np.where(libre, np.hypot(*(q-q.mean(0)).T), 1e9).argmin()]; puestos.append(p)      # el punto libre de la calle mas cercano a su centro
    k = f"ba11_{i:02d}"; b = f"mod/{RUTA}/road_{k}"; im, tam = dibuja(r["rotulo"], COLOR[r["tipo"]]); hoja.append(im)
    open(b+".dds", "wb").write(dds(im)); open(b+".tobj", "wb").write(tobj(f"/{RUTA}/road_{k}.dds"))
    open(b+".mat", "w", newline="\n").write(f'effect : "ui.rfx" {{\n\ttexture : "texture" {{\n\t\tsource : "road_{k}.tobj"\n\t\tu_address : clamp\n\t\tv_address : clamp\n\t\tmip_filter : none\n\t}}\n}}\n')
    S.append(dict(look=k, nombre=r["nombre"], marcas=sum(1 << (17+z) for z in OCULTO[r["tipo"]]), letra=tam, x=round(float(p[0]), 1), z=round(float(p[1]), 1)))
open("mod/def/world/overlay.ba11.sii", "w", newline="\n").write("SiiNunit\n{\noverlay_def : .overlay\n{\n"+"".join(f'\troad_names[]: "{s["look"]}"\n' for s in S)+"}\n}\n")
json.dump(S, open("data/rotulos.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
P = np.array([[s["x"], s["z"]] for s in S]); D = np.hypot(*(P[:, None]-P[None]).transpose(2, 0, 1))+np.eye(len(P))*1e9; print(len(S), "rotulos; los mas juntos:", [(S[i]["nombre"], S[int(D[i].argmin())]["nombre"], round(D[i].min())) for i in D.min(1).argsort()[:6]])
H = Image.new("RGBA", (LADO*13, LADO*2), (38, 42, 46, 255))
for i, im in enumerate(hoja): H.alpha_composite(im, (i % 13*LADO, i//13*LADO))
H.resize((37*13, 37*2), Image.BILINEAR).resize((37*39, 37*6), Image.NEAREST).save("salida/rotulos.png")      # como se veran a 1080p, ampliado x3
