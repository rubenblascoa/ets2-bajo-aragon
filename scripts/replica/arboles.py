"""Arboles reales de Alcañiz (copas vistas en la ortofoto PNOA, CC BY 4.0) con el arbol del juego que mas se les parece.
-> salida/replica/arboles.json: {modelos: {nombre: [cerca, medio, lejos]}, arboles: [[este, norte, altura del suelo, radio de copa, grupo, vuelta]]}
Los modelos no se copian: la definicion apunta a los archivos del juego. Uso: python scripts/replica/arboles.py radio"""
import sys, re, glob, json, numpy as np
from scipy.spatial import cKDTree
sys.path[:0] = ["scripts/replica"]; import escena as e, suelo_real as s, servicios
G = {"hoja": ["maple.sdry1", "maple.sdry2", "maple.sdry3", "maple.sdry4", "oakt1.sdry", "oakt2.sdry", "oakm1.sdry"], "pino": ["pine.rounded2", "pine7.ibe", "pine8.ibe", "pine9.ibe"], "cipres": ["cypress.mediter.slim.green01", "cypress.mediter.slim.green02", "cypress.mediter.slim.green03", "cypress.mediter.slim.green04"]}
def modelos():
    M = {}
    for f in glob.glob("C:/Users/Ruben/ets2-mcp/data/extracted/**/world/vegetation_model*.sii", recursive=True)+glob.glob("C:/Users/Ruben/ets2-mcp/data/iberia_def/def/world/vegetation_model*.sii"):
        for m in re.finditer(r"vegetation_model\s*:\s*vegetmodel\.(\S+)\s*\{(.*?)\}", open(f, encoding="utf-8", errors="replace").read(), re.S): c = dict(re.findall(r'(\w+)_model:\s*"([^"]+)"', m[2])); M[m[1]] = [c.get("hi_poly"), c.get("med_poly") or c.get("hi_poly"), c.get("sprite") or c.get("med_poly") or c.get("hi_poly")]
    return {f"ba11_{g[0]}{i}": M[n] for g, L in G.items() for i, n in enumerate(L)}
def calles():
    """Puntos de las calles por las que se conduce (red_ciudad.json), cada metro, y su medio ancho."""
    q, w = [], []
    for v in json.load(open("salida/replica/red_ciudad.json", encoding="utf-8"))["vias"]:
        p = np.array(v["p"])[:, :2]
        for a, b in zip(p, p[1:]): k = max(2, int(np.hypot(*(b-a)))+1); q.append(a+(b-a)*np.linspace(0, 1, k)[:, None]); w += [v["w"]/2]*k
    return np.vstack(q), np.array(w)
def main(R):
    Z = np.load("salida/replica/alturas.npy"); P, r, C = e.arboles(); m = e.rad(P) < R; P, r, C = P[m], r[m], C[m]
    import monumentos; m = np.hypot(*(P-monumentos.FU).T) > 0; b = P-monumentos.FU; m &= ~((abs(b@monumentos.FD) < 13) & (abs(b@np.array([-monumentos.FD[1], monumentos.FD[0]])) < 2.6)); P, r, C = P[m], r[m], C[m]
    # fuera de la calzada y de las casas; en espesura, una copa cada 4,5 m
    q = np.concatenate([v["q"] for v in e.VIAS if v["hw"] not in ("track", "pedestrian")]); w = np.concatenate([v["m"] for v in e.VIAS if v["hw"] not in ("track", "pedestrian")]); d, i = cKDTree(q).query(P); j = e.px(P, .5)
    m = (d > w[i]+np.maximum(.9, r*.45)) & (e.DE[j[:, 1], j[:, 0]] > 1.2) & servicios.libra(P); quita = int((~m).sum()); P, r, C = P[m], r[m], C[m]
    o = np.argsort(-r); T = cKDTree(P); vivo = np.ones(len(P), bool)
    for k in o:
        if vivo[k]: v = [x for x in T.query_ball_point(P[k], max(4.5, r[k]*1.5)) if x != k]; vivo[v] = False
    P, r, C = P[vivo], r[vivo], C[vivo]
    q, w = calles(); d, i = cKDTree(q).query(P); m = d > w[i]+1.1; quita += int((~m).sum()); P, r, C = P[m], r[m], C[m]      # y fuera de las calles tal como se conducen
    lum = C.mean(1); az = np.random.default_rng(44600).random((len(P), 2))
    g = np.where((lum < .2) & (r < 2.2) & (az[:, 0] < .35), 2, np.where(lum < .215, 1, 0))
    json.dump(dict(modelos=modelos(), arboles=[[round(float(p[0]), 2), round(float(p[1]), 2), round(float(s.altura(Z, p)), 2), round(float(a), 2), int(k), round(float(z[1])*360)] for p, a, k, z in zip(P, r, g, az)]), open("salida/replica/arboles.json", "w"))
    print(len(P), "arboles; hoja, pino, cipres:", np.bincount(g).tolist(), "; quitados de calzada o casa", quita, "; luz", np.percentile(lum, [10, 50, 90]).round(2))
if __name__ == "__main__": main(float(sys.argv[1]))
