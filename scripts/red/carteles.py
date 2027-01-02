"""Carteles de preseñalizacion de las rotondas, escritos desde cero con los marcos, flechas y letras del juego.
Lee data/red.json y data/destinos.csv (rotonda;hacia;carretera;destinos). Los destinos son los reales.
-> mod/def/sign/... (tablero y plantilla de cada acceso) y data/carteles.json (donde van)   Uso: python scripts/red/carteles.py"""
import csv, json, math, os, struct, sys
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
R = json.load(open("data/red.json", encoding="utf-8")); PZ = {p["nombre"]: p for p in R["piezas"]}
D = {(r["cruce"], r["hacia"]): (r["carretera"], [d for d in r["destinos"].split("|") if d]) for r in csv.DictReader(open("data/destinos.csv", encoding="utf-8"), delimiter=";")}
AN, AL = 3.28, 4.14                                                # tablero del soporte doble de 5 lineas (ibe_14004)
f = lambda v: "&"+struct.pack(">f", v).hex()
esc = lambda t: '"'+"".join(chr(b) if b < 128 else f"\\x{b:02x}" for b in t.encode())+'"'
class Tablero:
    def __init__(s, nombre): s.n, s.I, s.k = nombre, [], 0
    def _pon(s, tipo, l, t, r, b, extra):
        s.k += 1; s.I.append((tipo, f"_nameless.ba11.{int(s.n):02x}{s.k:02x}", extra+f" id: {1000+s.k}\n area_name: \"\"\n area_idx: nil\n coords_l: {f(l)}\n coords_r: {f(r)}\n coords_t: {f(t)}\n coords_b: {f(b)}\n z_order: {s.k}\n tag: \"\"\n"))
    def marco(s, cual, *c): s._pon("sign_template_frame", *c, f' frame_path: "/def/sign/frame/{cual}.sii"\n color: 16777215\n opacity: 1\n')
    def dibujo(s, cual, *c, color=0, espejo=False): s._pon("sign_template_image", *c, f' atlas_path: "/def/sign/atlas/{cual}.sii"\n image_idx: 0\n color: {color}\n opacity: 1\n hflip: {str(espejo).lower()}\n vflip: false\n image_overridable: false\n')
    def texto(s, t, tam, *c, color=0, lado="center"): s._pon("sign_template_text", *c, f' text: {esc(t)}\n font_face: "/font/sign/es_sr.font"\n font_size: {f(tam)}\n text_halign: {lado}\n text_valign: center\n font_color: {color}\n font_opacity: 1\n line_spacing: {f(.2)}\n letter_spacing: 0\n')
    def guarda(s):
        o = f'SiiNunit\n{{\nsign_board_template : _nameless.ba11.{int(s.n):02x}00 {{\n board_name: "ba11 {s.n}"\n width: {f(AN)}\n height: {f(AL)}\n model_name: ibe_16008\n items: {len(s.I)}\n'
        o += "".join(f" items[{i}]: {n}\n" for i, (_, n, _) in enumerate(s.I))+" dynamic_attributes: 0\n}\n\n"+"".join(f"{t} : {n} {{\n{e}}}\n\n" for t, n, e in s.I)+"}\n"
        open(f"mod/def/sign/board/ba11_{s.n}.sii", "w", newline="\n").write(o)
        open(f"mod/def/sign/template/ba11_{s.n}.sii", "w", newline="\n").write(f'SiiNunit\n{{\nsign_template : _nameless.ba11t.{int(s.n):02x}01 {{\n template_name: ba11_{s.n}\n model_name: ibe_14004\n stand_model_name: ""\n traffic_rule: null\n boards: 1\n boards[0]: _nameless.ba11t.{int(s.n):02x}02\n items: 0\n dynamic_attributes: 0\n}}\n\nsign_template_board_binding : _nameless.ba11t.{int(s.n):02x}02 {{\n area_name: sb2\n linked_board: sign_board.ba11_{s.n}\n}}\n\n}}\n')
def bloque(T, x0, x1, y, via, dest):
    """Destinos de una salida, con el numero de carretera en su recuadro (rojo las nacionales, naranja las autonomicas, amarillo las locales)."""
    al = .36*len(dest)+(.36 if via else 0); y += al/2
    if via:
        c = "frame_red_es" if via[0] == "N" else "frame_yellow_es" if via.startswith("TE") else "frame_orange_es"; w = .15*len(via)+.14; m = (x0+x1)/2
        T.marco(c, m-w/2, y, m+w/2, y-.31); T.texto(via, .27, m-w/2, y, m+w/2, y-.31, color=16777215 if via[0] == "N" else 0); y -= .37
    for d in dest: T.texto(d, min(.32, (x1-x0)/(.56*len(d))), x0, y, x1, y-.35); y -= .36
os.makedirs("mod/def/sign/board", exist_ok=True); os.makedirs("mod/def/sign/template", exist_ok=True); L = []
for n, p in PZ.items():
    if not any(k[0] == n for k in D): continue
    glorieta = p["tipo"][0] == "R"
    B = []                                                         # brazos: vecino, rumbo de salida, eje desde la rotonda
    for e in R["enlaces"]:
        for a, b, x in ((e["de"], e["a"], e["eje"]), (e["a"], e["de"], e["eje"][::-1])):
            if a == n: x = np.array(x); v = x[min(8, len(x)-1)]-np.array(p["centro"]); B.append((b, v/np.hypot(*v), x))
    for j, (b, v, x) in enumerate(B):
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(x, axis=0).T))]
        if b == "corte" or s[-1] < 60: continue
        T = Tablero(f"{len(L):02d}"); T.marco("frame_white1_round_es", .02, AL-.03, AN-.05, .03); hay = 0
        if glorieta: T.dibujo("roundabout_es", 1.2, 2.2, 2.04, 1.36); T.dibujo("arrow_tail_vertical_es", 1.39, 1.42, 1.85, .83)
        for i, (c, w, _) in enumerate(B):
            if i == j or (n, c) not in D: continue
            g = math.degrees(math.atan2(-v[0]*w[1]+v[1]*w[0], -v@w)); via, dest = D[n, c]; hay += 1       # 0 de frente, positivo a la derecha
            if abs(g) < 45: T.dibujo("arrow_up_diagram_tail_es", 1.43, 2.75, 1.81, 2.18); bloque(T, .15, AN-.17, 3.42, via, dest)
            elif g > 0: T.dibujo("arrow_right_diagram_es", 2.0, 1.98, 2.6, 1.59); bloque(T, 1.98, AN-.12, 1.0, via, dest)
            else: T.dibujo("arrow_right_diagram_es", .64, 1.98, 1.24, 1.59, espejo=True); bloque(T, .1, 1.3, 1.0, via, dest)
        if not hay: continue
        q = min(62, s[-1]*.55); o = np.array([np.interp(q, s, x[:, 0]), np.interp(q, s, x[:, 1])]); u = np.array([np.interp(q-3, s, x[:, 0]), np.interp(q-3, s, x[:, 1])])-o; u /= np.hypot(*u)
        T.guarda(); pos = o+np.array([-u[1], u[0]])*9.4; L.append(dict(plantilla=f"ba11_{T.n}", cruce=n, viene=b, x=round(float(pos[0]), 2), z=round(float(pos[1]), 2), rumbo=u.round(4).tolist()))
def ruta(r):
    """Cartel de confirmacion (S-600): numero de la carretera y distancias."""
    e = next(e for e in R["enlaces"] if (e["via"], e["de"], e["a"]) == (r["via"], r["de"], r["a"])); x = np.array(e["eje"]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(x, axis=0).T))]; q = float(r["donde"])*s[-1]
    o, w = (np.array([np.interp(v, s, x[:, 0]), np.interp(v, s, x[:, 1])]) for v in (q, q+3)); u = (w-o)/np.hypot(*(w-o))*(1 if r["sentido"] == "ida" else -1)
    T = Tablero(f"{len(L):02d}"); T.marco("frame_white1_round_es", .02, AL-.03, AN-.05, .03); c = r["numero"]; m = AN/2; a = .27*len(c)+.2
    T.marco("frame_red_es", m-a/2, 3.8, m+a/2, 3.2); T.texto(c, .5, m-a/2, 3.8, m+a/2, 3.2, color=16777215)
    for i, l in enumerate(r["lineas"].split("|")):
        n, _, km = l.rpartition(" ") if l[-1].isdigit() else (l, "", ""); y = 2.75-i*1.15
        T.texto(n, .46, .2, y, 2.15, y-.65, lado="left"); km and T.texto(km, .46, 2.05, y, AN-.2, y-.65, lado="right")
    T.guarda(); pos = o+np.array([-u[1], u[0]])*9.4; L.append(dict(plantilla=f"ba11_{T.n}", cruce=r["a"], viene=r["de"], x=round(float(pos[0]), 2), z=round(float(pos[1]), 2), rumbo=u.round(4).tolist()))
for r in csv.DictReader(open("data/carteles_ruta.csv", encoding="utf-8"), delimiter=";"): ruta(r)
def poblado(nombre, via, de, a, donde, sentido):
    """Entrada a poblado (S-500): fondo blanco, borde rojo y el nombre."""
    e = next(e for e in R["enlaces"] if (e["via"], e["de"], e["a"]) == (via, de, a)); x = np.array(e["eje"]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(x, axis=0).T))]; q = donde*s[-1]
    o, w = (np.array([np.interp(v, s, x[:, 0]), np.interp(v, s, x[:, 1])]) for v in (q, q+3)); u = (w-o)/np.hypot(*(w-o))*(1 if sentido == "ida" else -1)
    T = Tablero(f"{len(L):02d}"); T.marco("frame_red_es", .05, 3.2, AN-.05, 1.9); T.marco("frame_white1_round_es", .11, 3.14, AN-.11, 1.96); T.texto(nombre, .62, .2, 3.1, AN-.2, 2.0)
    T.guarda(); pos = o+np.array([-u[1], u[0]])*9.4; L.append(dict(plantilla=f"ba11_{T.n}", cruce=nombre, viene=sentido, x=round(float(pos[0]), 2), z=round(float(pos[1]), 2), rumbo=u.round(4).tolist()))
for p in (("Gargallo", "A-1702", "gargallo", "ejulve", .12, "ida"), ("Gargallo", "A-1702", "gargallo", "ejulve", .68, "vuelta"), ("Ejulve", "A-1702", "gargallo", "ejulve", .93, "ida"), ("Ejulve", "A-1702", "ejulve", "cantavieja", .13, "vuelta"),
          ("Villarluengo", "A-1702", "ejulve", "cantavieja", .34, "ida"), ("Villarluengo", "A-1702", "ejulve", "cantavieja", .46, "vuelta"), ("Cantavieja", "A-1702", "ejulve", "cantavieja", .86, "ida")): poblado(*p)
for t, u in (("board", "sign_board"), ("template", "sign_template")):
    open(f"mod/def/sign/{t}s.ba11.sii", "w", newline="\n").write("SiiNunit\n{\n"+"".join(f'{u}_def : sign_{"templ" if t == "template" else t}.{c["plantilla"]} {{\n path: "/def/sign/{t}/{c["plantilla"]}.sii"\n}}\n\n' for c in L)+"}\n")
json.dump(L, open("data/carteles.json", "w", encoding="utf-8"), indent=0); print(len(L), "carteles:", [(c["cruce"], c["viene"]) for c in L])
