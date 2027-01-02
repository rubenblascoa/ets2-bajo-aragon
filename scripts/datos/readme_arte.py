"""Dibuja las imagenes del README (docs/readme): portada, mapa de la comarca, rotulos, perfil de la Ruta del Silencio y fotos con su placa.
Las fotos son capturas del juego aislado: solo se recortan los paneles y se tapa el puntero. El mapa es el real, no el del juego: trazos de data/tramos.json. Lo construido se marca por cercania a la red de la v0.2.9, la ultima antes de abrir hueco a la ciudad a 1:1.
Uso: python scripts/datos/readme_arte.py <carpeta de fotos del juego aislado>      (usa Edge sin ventana para dibujar)"""
import base64, csv, io, json, math, os, subprocess, sys, tempfile
import numpy as np, tifffile
from PIL import Image, ImageDraw, ImageFilter
from scipy.spatial import cKDTree
SAL = "docs/readme"; os.makedirs(SAL, exist_ok=True); FOT = sys.argv[1]; EDGE = "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
ASF, PAP, TIN, ROJ, TEJ, OLI, OCR, MOR = "#25282C", "#F4EFE4", "#1B1D20", "#B5261E", "#C4562E", "#6F7A45", "#D9A441", "#8A3A74"
# nombre de salida: (foto, placa)
FOTOS = {"n232": ("222116_n232/f03_1", "Carretera N-232"), "cruce": ("222116_n232/f07_1", "N-232 y N-211"), "olivos": ("141325_campo/f_4", "Olivares"), "secano": ("140420_campo/f_5", "Campos de secano"), "puente": ("232217_repaso2/f05_1", "Puente a la entrada"),
    "castillo": ("234046_r4/f08_1", "Castillo de los Calatravos"), "santa-maria": ("233608_r2/f09_1", "Santa María la Mayor"), "plaza-espana": ("000847_cuesta/f02_1", "Plaza de España"), "torreones": ("233608_r2/f06_1", "Torreones del Corcho"),
    "fuente": ("234046_r4/f03_1", "Fuente de los 72 caños"), "glorieta": ("233608_r2/f04_1", "La Glorieta"), "andrade": ("232054_vista9/f04_1", "Paseo de Andrade"), "toros": ("233347_r1/f09_1", "Plaza de toros"), "avenida-aragon": ("000237_bloques/f05_1", "Avenida Aragón"),
    "ronda-belchite": ("000847_cuesta/f04_1", "Ronda Belchite"), "galan-bergua": ("000237_bloques/f06_1", "Avenida Galán Bergua"), "calle-mayor": ("233608_r2/f08_1", "Calle Mayor"), "zaragoza": ("233347_r1/f06_1", "Carretera de Zaragoza"), "hospital": ("233347_r1/f01_1", "Hospital nuevo"), "ciudad": ("233608_r2/f02_1", "Alcañiz desde el sur"), "senales": ("233753_r3/f07_1", "Señales"), "noche": ("221821_noche/f01_1", "Avenida Aragón, de noche"),
    "motorland": ("143021_lectura1/f08_1", "MotorLand Aragón"), "estanca": ("165033_silencio1/f14_1", "La Estanca"), "organos": ("170631_organos2/f04_1", "Órganos de Montoro"), "silencio": ("165930_organos/f12_1", "Ruta del Silencio, A-1702"), "ejulve": ("165930_organos/f09_1", "Ejulve"), "villarluengo": ("165930_organos/f11_1", "Villarluengo"), "tambor": ("143021_lectura1/f05_1", "Monumento al tambor"), "estacion": ("143209_lectura2/f02_1", "Estación de autobuses"), "caminante": ("143021_lectura1/f03_1", "Mujer caminante")}
def foto(f):
    im = Image.open(f"{FOT}/{f}.png").convert("RGB"); x, y, a, b = 953, 533, 26, 34
    m = Image.new("L", (a, b), 0); ImageDraw.Draw(m).rectangle((3, 3, a-4, b-4), fill=255); im.paste(im.crop((x+a, y, x+2*a, y+b)), (x, y), m.filter(ImageFilter.GaussianBlur(1.5))); return im.crop((0, 26, 1470, 853))
def uri(im): b = io.BytesIO(); im.save(b, "JPEG", quality=95); return "data:image/jpeg;base64,"+base64.b64encode(b.getvalue()).decode()
PIEZAS = []                                                         # (archivo, ancho, alto, html)
CSS = f"""*{{margin:0;box-sizing:border-box}}body{{font-family:Bahnschrift,sans-serif;color:{TIN};background:transparent}}.p{{position:absolute;left:0;overflow:hidden}}
.placa{{position:absolute;left:30px;bottom:30px;background:#fff;border:4px solid {TIN};outline:5px solid #fff;border-radius:9px;padding:9px 24px 8px;font-size:38px;font-weight:600;letter-spacing:.3px}}
.esc{{display:inline-block;color:#fff;border:3px solid #fff;border-radius:7px;padding:3px 14px 2px;font-weight:700;font-size:34px;letter-spacing:.5px}}"""
def dibuja():
    """Todo en una o dos paginas altas: Edge se abre pocas veces y luego se recorta."""
    i = 0; d = tempfile.mkdtemp()
    while i < len(PIEZAS):
        y, L = 0, []
        while i < len(PIEZAS) and y+PIEZAS[i][2] < 7600: L.append((y, PIEZAS[i])); y += PIEZAS[i][2]+10; i += 1
        h, s = f"{d}/a{i}.html", f"{d}/a{i}.png"
        open(h, "w", encoding="utf-8").write(f"<meta charset=utf-8><style>{CSS}</style>"+"".join(f'<div class=p style="top:{t}px;width:{p[1]}px;height:{p[2]}px">{p[3]}</div>' for t, p in L))
        subprocess.run([EDGE, "--headless", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={d}/perfil", "--default-background-color=00000000", f"--window-size=1600,{y}", f"--screenshot={s}", "file:///"+h.replace("\\", "/")], check=True, capture_output=True, timeout=90)
        H = Image.open(s)
        for t, (n, w, a, _) in L:
            c = H.crop((0, t, w, t+a))
            if n.endswith("jpg"): c.convert("RGB").save(f"{SAL}/{n}", quality=87, optimize=True)
            else: c.save(f"{SAL}/{n}", optimize=True)
# --- portada
PIEZAS.append(("portada.jpg", 1600, 800, f"""<img src="{uri(foto('222116_n232/f02_1'))}" style="position:absolute;width:1600px;top:-8px"><div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(18,42,74,.62),rgba(18,42,74,.12) 52%,rgba(0,0,0,0) 62%)"></div>
<div style="position:absolute;left:80px;top:44px;color:#fff"><div style="font-size:168px;font-weight:700;line-height:.86;letter-spacing:-4px;text-shadow:0 3px 22px rgba(10,30,60,.45)">BAJO<br>ARAGÓN</div><div style="font-size:39px;font-weight:600;margin-top:14px;text-shadow:0 2px 12px rgba(10,30,60,.7)">Euro Truck Simulator 2</div></div>
<div style="position:absolute;right:80px;top:84px;text-align:right"><span class=esc style="background:{ROJ}">N-232</span><br><br><span class=esc style="background:{ROJ}">N-211</span><br><br><span class=esc style="background:{ROJ}">N-420</span></div>"""))
# --- fotos con placa
for n, (f, t) in FOTOS.items(): PIEZAS.append((n+".jpg", 1470, 827, f'<img src="{uri(foto(f))}" style="display:block"><div class=placa>{t}</div>'))
# --- captura del mapa del juego, sin los botones
MAPA = "165001_mapa/f_1"; Image.open(f"{FOT}/{MAPA}.png").convert("RGB").crop((600, 180, 1700, 972)).save(f"{SAL}/mapa-juego.jpg", quality=88, optimize=True)
# --- mapa
K = json.load(open("data/escala_juego.json", encoding="utf-8"))
def plano(la, lo): x, z = lo*111.32*math.cos(math.radians(41)), -la*111.2; return K["a"]*x-K["b"]*z+K["tx"], K["a"]*z+K["b"]*x+K["tz"]
T = json.load(open("data/tramos.json", encoding="utf-8")); T = T if isinstance(T, list) else next(iter(T.values())); ENL = json.loads(subprocess.run(["git", "show", "1ebcf37:data/red.json"], capture_output=True, check=True).stdout)["enlaces"]
C = json.load(open("data/ciudad_1a1.json", encoding="utf-8")); g = math.radians(C["giro"]); c_, s_ = math.cos(g), math.sin(g); CAL = json.load(open("salida/replica/red_ciudad.json", encoding="utf-8"))["vias"]
PU = {p["pueblo"]: p for p in csv.DictReader(open("docs/pueblos.csv", encoding="utf-8"))}; X0, Z0, E = -53700, 45480, 1600/9350
m = lambda q: f"{(q[0]-X0)*E:.1f},{(q[1]-Z0)*E:.1f}"
def linea(L, st): return f'<polyline points="{" ".join(m(q) for q in L)}" fill="none" stroke-linecap="round" stroke-linejoin="round" {st}/>'
HECHO = cKDTree(np.vstack([np.array([q[:2] for q in x["eje"]]) for x in ENL])); CEN = np.array([C["x"], C["z"]])
NOM = {"Híjar": (12, 5), "Caspe": (12, -8), "Calanda": (-14, -8), "Alcorisa": (-14, -8), "Andorra": (-14, 4), "Albalate del Arzobispo": (-14, 4), "Castellote": (-12, 22), "Mas de las Matas": (14, 18), "Cantavieja": (14, 24), "Villarluengo": (-14, 6), "Ejulve": (-14, 6), "Gargallo": (-10, -12), "Montalbán": (0, -16),
       "Valdealgorfa": (20, 44), "Monroyo": (12, 18), "Morella": (14, 8), "Calaceite": (0, -16), "Gandesa": (0, -16), "Mequinenza": (0, -16), "Allepuz": (0, -16)}
BOCAS = [("Zaragoza", "N-232 norte"), ("Lleida", "N-211 este"), ("Tarragona", "N-420"), ("Costa", "N-232 sur"), ("Monreal", "N-211 oeste"), ("Teruel", "A-226")]
REAL = json.load(open("data/tramos_reales.json", encoding="utf-8")); km_ = lambda la, lo: (lo*111.32*math.cos(math.radians(40.85)), -la*111.2)
TR = []                                                             # (tramo, puntos reales en km, hecho?)
for t, r in zip(T, REAL):
    for l, k in zip(t["lineas"], r["lineas"]): n = min(len(l), len(k)); TR.append((t, np.array([km_(*q) for q in k[:n]]), (HECHO.query(np.array(l)[:n, :2])[0] <= 45) | t["nombre"].startswith("A-1702")))
_A = np.vstack([q for _, q, _ in TR]); X0, Z0 = _A.min(0)-(8, 9); E = 1600/(np.ptp(_A[:, 0])+16); ALTO = int((np.ptp(_A[:, 1])+17)*E); print("mapa", ALTO)
def mapa(idi):
    es = idi == "es"; S = ""; Lg = ("Hecho", "Ruta del Silencio, en curso", "Previsto", "Calles de Alcañiz, a escala 1:1") if es else ("Built", "Ruta del Silencio, in progress", "Planned", "Streets of Alcañiz, at 1:1 scale")
    for paso in (0, 1, 2):                                          # previsto, Ruta del Silencio y, encima, lo hecho
        for t, q, h in TR:
            if paso == 2:
                if t["version"] == "v0.6": S += linea(q, f'stroke="{MOR}" stroke-width="8"') if h.any() else ""; continue
                c = np.flatnonzero(np.diff(np.r_[0, h.astype(int), 0]))
                for a, z in zip(c[::2], c[1::2]): S += linea(q[a:z], f'stroke="{ASF}" stroke-width="8"') if z-a > 4 else ""
            elif paso == (t["version"] == "v0.6"): S += linea(q, f'stroke="{MOR}" stroke-width="6"' if paso else 'stroke="#9A917E" stroke-width="3" stroke-dasharray="2 8"')
    halo = f'paint-order="stroke" stroke="{PAP}" stroke-width="7" stroke-linejoin="round"'
    for n, (dx, dy) in NOM.items():
        if n not in PU: print("sin pueblo", n); continue
        x, y = (float(k) for k in m(km_(float(PU[n]["lat"]), float(PU[n]["lon"]))).split(",")); S += f'<circle cx="{x}" cy="{y}" r="6" fill="{PAP}" stroke="{TIN}" stroke-width="3"/><text x="{x+dx}" y="{y+dy}" font-size="21" text-anchor="{"end" if dx < 0 else "middle" if dx == 0 else "start"}" fill="{TIN}" {halo}>{n}</text>'
    for n, pre in BOCAS:
        L = np.vstack([q for t, q, _ in TR if t["nombre"].startswith(pre)]); q = L[np.hypot(*(L-km_(41.0505, -.1326)).T).argmax()]; x, y = (float(k) for k in m(q).split(",")); w = 30+17*len(n); x = min(max(x, w/2+12), 1588-w/2); y = min(max(y, 40), ALTO-36)
        S += f'<rect x="{x-w/2}" y="{y-25}" width="{w}" height="46" rx="8" fill="#fff" stroke="{TIN}" stroke-width="4"/><text x="{x}" y="{y+8}" font-size="26" font-weight="600" text-anchor="middle" fill="{TIN}">{n}</text>'
    AL = km_(41.0505, -.1326); x, y = (float(k) for k in m(AL).split(",")); lx, ly, lr = 1362, 742, 208       # lupa con las calles de la ciudad
    S += f'<line x1="{x+86}" y1="{y}" x2="{lx}" y2="{ly}" stroke="{TIN}" stroke-width="3"/><circle cx="{lx}" cy="{ly}" r="{lr}" fill="#fff" stroke="{TIN}" stroke-width="6"/><clipPath id="l"><circle cx="{lx}" cy="{ly}" r="{lr-5}"/></clipPath><g clip-path="url(#l)">'
    for v in CAL: S += '<polyline points="'+" ".join(f"{lx+q[0]*.176:.1f},{ly-q[1]*.176-18:.1f}" for q in v["p"])+f'" fill="none" stroke="{TEJ}" stroke-linejoin="round" stroke-width="{4 if v["hw"] in ("trunk", "secondary", "tertiary") else 2}"/>'
    S += f'</g><rect x="{x-88}" y="{y-29}" width="176" height="56" rx="9" fill="{TEJ}" stroke="#fff" stroke-width="5"/><text x="{x}" y="{y+13}" font-size="37" font-weight="700" text-anchor="middle" fill="#fff">ALCAÑIZ</text>'
    for i, (t, st) in enumerate(zip(Lg, (f'stroke="{ASF}" stroke-width="8"', f'stroke="{MOR}" stroke-width="6"', 'stroke="#9A917E" stroke-width="3" stroke-dasharray="2 8"', f'stroke="{TEJ}" stroke-width="5"'))): S += f'<line x1="40" x2="96" y1="{50+i*40}" y2="{50+i*40}" stroke-linecap="round" {st}/><text x="114" y="{58+i*40}" font-size="24" fill="{TIN}">{t}</text>'
    PIEZAS.append((f"mapa-{idi}.png", 1600, ALTO, f'<svg width="1600" height="{ALTO}" style="background:{PAP};border-radius:14px;display:block">{S}</svg>'))
mapa("es"); mapa("en")
# --- perfil de la Ruta del Silencio
sys.path[:0] = ["scripts/datos"]
def utm(la, lo):
    a, f, k0 = 6378137., 1/298.257222101, .9996; e2 = f*(2-f); ep = e2/(1-e2); p, l = math.radians(la), math.radians(lo+3); N = a/math.sqrt(1-e2*math.sin(p)**2); t, c, A = math.tan(p)**2, ep*math.cos(p)**2, math.cos(p)*l
    M = a*((1-e2/4-3*e2**2/64)*p-(3*e2/8+3*e2**2/32)*math.sin(2*p)+15*e2**2/256*math.sin(4*p)); return 500000+k0*N*(A+(1-t+c)*A**3/6), k0*(M+N*math.tan(p)*(A*A/2+(5-t+9*c)*A**4/24))
def geo(x, z):
    d = K["a"]**2+K["b"]**2; u, v = x-K["tx"], z-K["tz"]; X, Zr = (K["a"]*u+K["b"]*v)/d, (K["a"]*v-K["b"]*u)/d; return -Zr/111.2, X/(111.32*math.cos(math.radians(41)))
with tifffile.TiffFile("data/grande/ign/mdt25.tif") as t: ZT = t.pages[0].asarray(); tp = t.pages[0].tags["ModelTiepointTag"].value
L = [np.array(l)[:, :2] for t in T if t["nombre"].startswith("A-1702") for l in t["lineas"]]; ga = np.array(plano(float(PU["Gargallo"]["lat"]), float(PU["Gargallo"]["lon"]))); R = []; q = ga
while L:                                                            # une los trozos en orden, empezando por Gargallo
    i, r = min(((i, r) for i in range(len(L)) for r in (0, 1)), key=lambda k: np.hypot(*(L[k[0]][-k[1]]-q))); l = L.pop(i); l = l[::-1] if r else l; R.append(l); q = l[-1]
R = np.vstack(R); U = np.array([utm(*geo(*q)) for q in R]); km = np.r_[0, np.cumsum(np.hypot(*np.diff(U, axis=0).T))]/1000; v = np.arange(0, km[-1], .1)
al = np.convolve(np.pad(ZT[((tp[4]-np.interp(v, km, U[:, 1]))/25).astype(int), ((np.interp(v, km, U[:, 0])-tp[3])/25).astype(int)].astype(float), 2, "edge"), np.ones(5)/5, "valid")
print("ruta: km", round(km[-1], 1), "altitud", al.min().round(), al.max().round())
px = lambda k: 70+1460*k/v[-1]; py = lambda a: 440-300*(a-700)/1000
HI = [("Gargallo", *(float(PU["Gargallo"][k]) for k in ("lat", "lon"))), ("Ejulve", 40.7764, -.5519), ("Órganos de Montoro", 40.6753, -.5489), ("Villarluengo", 40.6484, -.5302), ("Cantavieja", 40.5253, -.4062)]
def perfil(idi):
    S = f'<path d="M{px(0)},520 '+" ".join(f"L{px(a):.1f},{py(b):.1f}" for a, b in zip(v, al))+f' L{px(v[-1])},520 Z" fill="{MOR}"/><polyline points="'+" ".join(f"{px(a):.1f},{py(b):.1f}" for a, b in zip(v, al))+f'" fill="none" stroke="#fff" stroke-width="5"/><polyline points="'+" ".join(f"{px(a):.1f},{py(b)+34:.1f}" for a, b in zip(v, al))+'" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="2.5" stroke-dasharray="16 14"/>'
    for n, la, lo in HI:
        u = np.array(utm(la, lo)); i = np.hypot(*(U-u).T).argmin(); k = km[i]; a = float(np.interp(k, v, al)); anc = "start" if k < 3 else "end" if k > v[-1]-3 else "middle"
        S += f'<line x1="{px(k)}" x2="{px(k)}" y1="{py(a)-8}" y2="{py(a)-38}" stroke="{TIN}" stroke-width="3"/><text x="{px(k)}" y="{py(a)-76}" font-size="27" font-weight="600" text-anchor="{anc}" fill="{TIN}">{n}</text><text x="{px(k)}" y="{py(a)-48}" font-size="21" text-anchor="{anc}" fill="#6B6252">{f"{a:,.0f}".replace(",", "." if idi == "es" else ",")} m</text>'
    PIEZAS.append((f"ruta-{idi}.png", 1600, 520, f'<svg width="1600" height="520" style="background:{PAP};border-radius:14px;display:block"><g>{S}</g><rect x="1390" y="28" width="172" height="62" rx="9" fill="#E07A1F" stroke="#fff" stroke-width="4"/><text x="1476" y="71" font-size="36" font-weight="700" fill="#fff" text-anchor="middle">A-1702</text></svg>'))
perfil("es"); perfil("en")
# --- rotulos de cada apartado, como las flechas de carretera
ROT = [("comarca", "La comarca", "The district", ROJ, "N-232"), ("carreteras", "Las carreteras", "The roads", ROJ, "N-211"), ("alcaniz", "Alcañiz, a escala 1:1", "Alcañiz, at 1:1 scale", TEJ, "1:1"), ("silencio", "Ruta del Silencio", "Ruta del Silencio", "#E07A1F", "A-1702"), ("pueblos", "Pueblos y alrededores", "Villages and surroundings", OLI, "+"),
       ("dentro", "Cómo está hecho", "How it is made", ASF, "C#"), ("camino", "Hoja de ruta", "Roadmap", ASF, "km"), ("instalar", "Requisitos e instalación", "Requirements and installation", ASF, "ETS2"), ("creditos", "Licencia y créditos", "Licence and credits", ASF, "GPL")]
for n, es, en, col, et in ROT:
    for idi, t in (("es", es), ("en", en)):
        w = 980; PIEZAS.append((f"r-{n}-{idi}.png", w, 104, f'<svg width="{w}" height="104"><path d="M12 6 H{w-70} L{w-12} 52 L{w-70} 98 H12 Q6 98 6 92 V12 Q6 6 12 6 Z" fill="#fff" stroke="{TIN}" stroke-width="6"/><rect x="26" y="25" width="{48+22*len(et)}" height="54" rx="8" fill="{col}"/><text x="{50+11*len(et)}" y="64" font-size="34" font-weight="700" fill="#fff" text-anchor="middle">{et}</text><text x="{98+22*len(et)}" y="68" font-size="46" font-weight="600" fill="{TIN}">{t}</text></svg>'))
# --- de los datos al mod
def proceso(idi):
    C3 = [("Catastro", "edificios", "buildings"), ("IGN", "relieve", "terrain"), ("OpenStreetMap", "calles y señales", "streets and signs")]; P4 = [("Python", "réplica de la ciudad", "town replica", OLI), ("C#", "mapa, cruces y modelos", "map, junctions, models", TEJ), ("Validador" if idi == "es" else "Validator", "pruebas y avisos", "tests and warnings", ROJ), (".scs", "listo para el juego", "ready for the game", ASF)]
    k = 1 if idi == "es" else 2; S = f'<path d="M330 190 H1520" stroke="{ASF}" stroke-width="58" stroke-linecap="round"/><path d="M345 190 H1520" stroke="#fff" stroke-width="5" stroke-dasharray="34 26"/>'
    for i, c in enumerate(C3): y = 40+i*106; S += f'<path d="M300 {y+44} C350 {y+44} 330 190 380 190" stroke="{ASF}" stroke-width="10" fill="none"/><rect x="30" y="{y}" width="276" height="88" rx="10" fill="#fff" stroke="{TIN}" stroke-width="4"/><text x="52" y="{y+40}" font-size="29" font-weight="700" fill="{TIN}">{c[0]}</text><text x="52" y="{y+71}" font-size="22" fill="#6B6252">{c[k]}</text>'
    for i, c in enumerate(P4): x = 412+i*292; S += f'<rect x="{x}" y="118" width="262" height="144" rx="12" fill="{c[3]}" stroke="#fff" stroke-width="5"/><text x="{x+131}" y="186" font-size="42" font-weight="700" fill="#fff" text-anchor="middle">{c[0]}</text><text x="{x+131}" y="226" font-size="22" fill="#fff" text-anchor="middle">{c[k]}</text>'
    PIEZAS.append((f"proceso-{idi}.png", 1600, 380, f'<svg width="1600" height="380" style="background:{PAP};border-radius:14px;display:block">{S}</svg>'))
proceso("es"); proceso("en")
RR = Image.open("docs/esquemas/18-real-y-replica.png").convert("RGB")     # comparacion, sin los rotulos de la lamina
for n, y in (("real", 182), ("replica", 1094)): RR.crop((0, y, 1600, y+830)).save(f"{SAL}/{n}.jpg", quality=87)
dibuja(); print(len(PIEZAS), "imagenes en", SAL)
