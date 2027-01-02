"""Junta los pueblos y los Organos de Montoro. -> salida/silencio. Uso: python scripts/silencio/montar.py   (unos 40 s; despues de relieve.py)"""
import json, os, sys
sys.path[:0] = ["scripts/silencio"]; import organos, pueblos as P
def hazlo(a): return a[0](a[1])
def casas(k):
    k, O, s = P.travesia(k); return k, O, s, P.modelos((k, O))
def roca(a): return organos.trozo(a)
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    os.makedirs(P.SAL, exist_ok=True)
    with ProcessPoolExecutor(7) as p: o = [p.submit(roca, (i, 3)) for i in range(3)]; T = list(p.map(casas, P.PUEBLOS)); R = [x for t in T for x in t[3]]+[x.result() for x in o]
    json.dump({k: dict(casas=[dict(r=x[0], n=x[2], p=x[3][0].round(2).tolist()) for x in O], sitio=s) for k, O, s, _ in T}, open(f"{P.SAL}/pueblos.json", "w"))
    json.dump([[[round(v, 1), round(-w, 1)] for v, w in x[3][0]] for _, O, _, _ in T for x in O], open("data/silencio_casas.json", "w"))      # lo lee relieve.py: suelo de pueblo y sin matorral dentro de las casas
    for k, O, s, _ in T: print(k, len({x[0] for x in O}), "casas; travesia real desde", round(s[0]), "m; en la nuestra de", round(s[1]), "a", round(s[1]+s[2]), "de", round(s[3]))
    P.guarda(*map(list, zip(*R))); print("triangulos de los Organos:", [c["tri"] for c in json.load(open(f"{P.SAL}/colocacion.json")) if c["t"].startswith("sil_org")])
