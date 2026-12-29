"""Laminas de la replica: esquema de Alcañiz a tamaño real, comparacion con la foto aerea y vistas rotuladas.
-> docs/esquemas y la carpeta de esquemas del escritorio. Antes: bash scripts/replica/todo.sh.  Uso: python scripts/replica/laminas.py"""
import sys, os, json, numpy as np
sys.path[:0] = ["scripts/replica"]
import escena as e, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.patheffects as pe
from matplotlib.collections import PolyCollection, LineCollection
from matplotlib.patches import Circle, Rectangle
from PIL import Image, ImageDraw, ImageFont
SAL = ["docs/esquemas", os.path.expanduser("~/Desktop/Esquemas Bajo Aragón")]
def guarda(im, n, t):
    k = f"{n} - {t}.png"; im.save(f"{SAL[1]}/{k}")
    s = t.lower().replace(",", "").replace(" ", "-"); [s := s.replace(a, b) for a, b in zip("áéíóúñ", "aeioun")]; im.save(f"{SAL[0]}/{n}-{s}.png", optimize=True); print(k)
F = lambda s, b=False: ImageFont.truetype("C:/Windows/Fonts/segoeui"+("b" if b else "")+".ttf", s)
def rotulo(im, tit, sub, alto=118):
    o = Image.new("RGB", (im.width, im.height+alto), "#FBFAF6"); o.paste(im, (0, alto)); d = ImageDraw.Draw(o); d.text((28, 14), tit, font=F(38, 1), fill="#222"); d.text((30, 68), sub, font=F(22), fill="#555"); return o
AV = "Simulación con datos reales: NO es una captura del juego. "
V = lambda n: Image.open(f"salida/replica/{n}.png")
def vistas():
    guarda(rotulo(V("ciudad"), "Alcañiz a tamaño real", AV+"Cada edificio con su planta y sus alturas del Catastro; relieve del IGN; árboles de la foto aérea."), 17, "Alcañiz real, vista general")
    m = 2600*np.tan(np.radians(5.9/2)); a = m*9/16; c = np.array((500, 192)); T = Image.new("RGB", (8192, 8192))
    [T.paste(Image.open(f"data/grande/pnoa/{i}{j}.jpg"), (i*4096, (1-j)*4096)) for i in (0, 1) for j in (0, 1)]
    k = 8192/e.L; x, y = (c-e.X0)*k; r = T.crop((int(x-m*k), int(8192-y-a*k), int(x+m*k), int(8192-y+a*k))).resize((1600, 900), Image.LANCZOS)
    H = Image.new("RGB", (1600, 1812), "white"); H.paste(r, (0, 0)); H.paste(V("planta"), (0, 912)); d = ImageDraw.Draw(H)
    for y0, t in ((0, "REAL · foto aérea PNOA, IGN (CC BY 4.0)"), (912, "RÉPLICA · simulación")): w = d.textlength(t, font=F(26, 1)); d.rectangle((16, y0+16, 36+w, y0+58), fill="#222"); d.text((26, y0+18), t, font=F(26, 1), fill="white")
    guarda(rotulo(H, "Real y réplica: Plaza Constitución y plaza de toros", "Mismo encuadre y misma escala, vistos desde arriba. Unos 270 x 150 m."), 18, "Real y réplica")
    def dos(a, b): H = Image.new("RGB", (1600, 1812), "white"); H.paste(V(a), (0, 0)); H.paste(V(b), (0, 912)); return H
    guarda(rotulo(dos("constitucion", "constitucion_aire"), "Plaza Constitución: bandera, rotonda, pasos y plaza de toros", AV+"Alto del mástil y ventanas, estimados."), 19, "Plaza Constitución")
    guarda(rotulo(V("toros"), "Plaza de toros", AV+"Hecha mirando su foto del Catastro; alturas estimadas."), 20, "Plaza de toros")
    guarda(rotulo(dos("glorieta", "andrade"), "Paseo Andrade y parque de La Glorieta", AV+"Faltan los caminos y detalles del parque."), 21, "La Glorieta y paseo Andrade")
    guarda(rotulo(V("casco"), "Casco antiguo y Santa María", AV+"Iglesia solo en volumen: falta la portada, torres y alturas reales."), 22, "Casco antiguo")
def esquema():
    f = plt.figure(figsize=(24, 17), facecolor="#FBFAF6"); ax = f.add_axes((.015, .03, .70, .88)); ax.set_facecolor("#EFEBDF"); h = lambda w=3: [pe.withStroke(linewidth=w, foreground="white")]
    f.text(.015, .972, "Alcañiz a tamaño real: así será la réplica", fontsize=34, weight="bold", va="top"); f.text(.015, .935, "Escala 1:1. Edificios: Catastro. Calles, parques y pasos: OpenStreetMap. Es un plano de trabajo, todavía no está en el juego.", fontsize=16, color="#555", va="top")
    g = lambda d: d.get("elements", d) if isinstance(d, dict) else d
    Z = [z for z in g(json.load(open("data/grande/osm/inv_zonas.json", encoding="utf-8"))) if z.get("tags", {}).get("leisure") in ("park", "garden", "pitch") and z.get("geometry")]
    for z in Z:
        p = np.array([e.ll(q["lat"], q["lon"]) for q in z["geometry"]])
        if len(p) > 2 and np.hypot(*p.mean(0)) < 1500: ax.fill(*p.T, color="#9CC27E" if z["tags"]["leisure"] != "pitch" else "#C98D74", zorder=1.5)
    for a in e.AGUA:
        if np.hypot(*(a-0).T).min() < 1800: ax.fill(*a.T, color="#8DB9CF", zorder=1.2)
    for hw, c in (("fina", "#CFC9BA"), ("media", "#8C887F"), ("gorda", "#4A4A4C")):
        L = [v for v in e.VIAS if (hw == "gorda") == (v["hw"] in ("trunk", "secondary", "tertiary", "trunk_link")) and (hw == "fina") == (v["hw"] in ("service", "track", "pedestrian"))]
        if hw == "fina": ax.add_collection(LineCollection([v["q"] for v in L], colors=c, linewidths=1, zorder=2))
        else: ax.add_collection(PolyCollection([np.r_[v["q"]+v["nn"]*v["m"][:, None], (v["q"]-v["nn"]*v["m"][:, None])[::-1]] for v in L], facecolors=c, edgecolors=c, linewidths=.6, zorder=3 if hw == "media" else 3.5))
    C = ["#F2D9B3", "#EDBE86", "#E39A5C", "#CC6F43", "#A54A35", "#6E2C2C"]; G = ["1", "2", "3", "4", "5 y 6", "7 o más"]; ix = lambda n: n-1 if n < 5 else 4 if n < 7 else 5
    ax.add_collection(PolyCollection([q[0] for *_, q in e.B], facecolors=[C[ix(n)] for _, _, n, _ in e.B], edgecolors="#FFFFFF", linewidths=.15, zorder=4))
    P = {k: np.array([q for q, t in e.NOD if t["highway"] == k and np.hypot(*q) < 1600]) for k in ("crossing", "stop", "give_way")}
    ax.scatter(*P["crossing"].T, s=26, marker="s", c="#1F5FBF", edgecolors="white", linewidths=.6, zorder=8); ax.scatter(*P["stop"].T, s=110, marker="8", c="#C4161C", edgecolors="white", zorder=9); ax.scatter(*P["give_way"].T, s=50, marker="v", c="white", edgecolors="#C4161C", linewidths=1.6, zorder=8)
    ax.scatter(*np.array([c for c, _ in e.anillos()]).T, s=120, facecolors="none", edgecolors="#111", linewidths=2, zorder=8)
    S = [("Plaza Constitución", e.PC+(30, 12), 1), ("Bandera de España", e.ll(41.05124, -.12702)+(-32, -28), 1), ("Plaza de toros", e.TO, 1), ("La Glorieta (parque)", e.ll(41.0529, -.13686), 1), ("Paseo Andrade", e.ll(41.05401, -.13167)+(0, 14), 1), ("Plaza 3 de Marzo", e.ll(41.0523, -.13812), 1),
         ("Santa María la Mayor", e.ll(41.0514, -.13257), 2), ("Plaza de España: Lonja y Ayuntamiento", e.ll(41.0506, -.13243), 2), ("Castillo / Parador", e.ll(41.04829, -.13262), 2), ("Teatro y Tamborilero", e.ll(41.04916, -.13102), 2), ("Fuente de los 72 caños", e.ll(41.05248, -.13713), 2), ("Escolapios", e.ll(41.0502, -.1323), 2),
         ("Parque de la Avenida", e.ll(41.04747, -.12995), 3), ("Hospital Comarcal", e.ll(41.04514, -.12991), 3), ("Ciudad Deportiva y piscinas", e.ll(41.0505, -.12544), 3), ("Estación de autobuses", e.ll(41.0422, -.12786), 3), ("Parque de los Brigadistas", e.ll(41.04621, -.12575), 3), ("Parque de los Alcañizanos Ausentes", e.ll(41.05187, -.12923), 3),
         ("Hospital nuevo y su avenida", e.ll(41.05898, -.13164), 4), ("Bomberos y avenida Zaragoza", e.ll(41.05188, -.14556), 4), ("Skate Park", e.ll(41.05059, -.13597), 4)]
    K = {1: "#1B7F4B", 2: "#8A3FA0", 3: "#0F6E9C", 4: "#B4541A"}
    for i, (n, p, k) in enumerate(S, 1): ax.scatter(*p, s=430, c=K[k], edgecolors="white", linewidths=1.8, zorder=12); ax.text(*p, str(i), color="white", weight="bold", fontsize=12.5, ha="center", va="center", zorder=13)
    for t, p in (("N-232a, a Zaragoza", (-1290, 268)), ("N-211, a Caspe", (840, 1090)), ("TE-V-7032, a Valmuel", (-1130, 1100)), ("N-232, variante", (-950, -640)), ("A-1409, a Castelserás", (-290, -1130)), ("N-232a, salida sur", (640, -1090))):
        ax.text(*p, t, fontsize=15, weight="bold", color="#222", path_effects=h(5), zorder=14, ha="center")
    ax.set_xlim(-1500, 1150); ax.set_ylim(-1180, 1180); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([]); ax.plot([-1440, -1240], [-1130, -1130], c="#111", lw=5, zorder=15); ax.text(-1340, -1112, "200 m", ha="center", fontsize=14, weight="bold", zorder=15, path_effects=h())
    y = .905; X = .728; T = lambda t, s=14, **k: f.text(X, y, t, fontsize=s, va="top", **k)
    for k, t in ((1, "1.º  Plaza Constitución y paseo Andrade"), (2, "2.º  Casco antiguo"), (3, "3.º  Avenida Aragón, ensanche y salida sur"), (4, "4.º  Entrada de Zaragoza y hospital nuevo")):
        T(t, 17, weight="bold", color=K[k]); y -= .023
        for i, (n, _, q) in enumerate(S, 1):
            if q == k: T(f"{i}.  {n}", 14); y -= .0175
        y -= .007
    T("Plantas de cada edificio", 16, weight="bold"); y -= .038
    for i, (c, t) in enumerate(zip(C, G)): f.patches.append(Rectangle((X+i*.042, y), .038, .014, transform=f.transFigure, facecolor=c)); f.text(X+i*.042+.019, y-.004, t, ha="center", va="top", fontsize=12)
    y -= .035; nb = sum(1 for r in {b[0] for b in e.B})
    for m, c, ec, t in (("s", "#1F5FBF", "white", f"Paso de peatones ({len(P['crossing'])})"), ("8", "#C4161C", "white", f"Stop ({len(P['stop'])} en los datos; faltan por mirar)"), ("v", "white", "#C4161C", f"Ceda el paso ({len(P['give_way'])}, también incompleto)"), ("o", "none", "#111", "Rotonda")):
        f.add_artist(matplotlib.lines.Line2D([X+.006], [y-.007], marker=m, markersize=12, markerfacecolor=c, markeredgecolor=ec, markeredgewidth=1.6, linestyle="", transform=f.transFigure)); f.text(X+.018, y, t, fontsize=14, va="top"); y -= .0195
    T(f"{nb} edificios dibujados en 3 x 3 km", 14, weight="bold")
    a2 = f.add_axes((.75, .012, .225, .195)); a2.set_facecolor("#EFEBDF"); a2.set_title("¿Cabe en el juego?  Sí", fontsize=15, weight="bold", loc="left")
    a2.add_patch(Circle((0, 0), 2180, fc="#DDE8D0", ec="#6A8F4E", lw=2)); a2.add_patch(Circle((0, 0), 1200, fc="#E39A5C", ec="#A54A35", lw=2)); a2.add_patch(Circle((0, 0), 600, fc="none", ec="#222", lw=2, ls="--"))
    a2.text(0, 1700, "hueco libre: 2.180 m hasta lo de SCS", ha="center", fontsize=12); a2.text(0, 850, "tamaño real: 1.200 m", ha="center", fontsize=12, weight="bold"); a2.text(0, 0, "como está\nahora: 1:2", ha="center", va="center", fontsize=12); a2.set_xlim(-2900, 2900); a2.set_ylim(-2300, 2300); a2.set_aspect("equal"); a2.set_xticks([]); a2.set_yticks([])
    f.savefig("salida/replica/_esquema.png", dpi=100, facecolor=f.get_facecolor()); guarda(Image.open("salida/replica/_esquema.png").convert("RGB"), 16, "Alcañiz real, esquema")
if __name__ == "__main__": (esquema() if "vistas" not in sys.argv else None); (vistas() if "esquema" not in sys.argv else None)
