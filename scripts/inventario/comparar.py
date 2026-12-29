"""Compara el inventario con lo puesto en el mapa y escribe la cobertura en docs/metricas.md.
Uso: python scripts/inventario/comparar.py [v1.0|v2.0]   Sale con error si algo falta sin motivo o no se llega al mínimo.
- salida/colocados.csv (id,x,z): lo escribe el generador al construir (desde la etapa 3).
- data/inventario_cambios.csv (id,accion,motivo): lo movido, agrupado o quitado a propósito.
- data/zonas_construidas.csv (carretera,pk_desde,pk_hasta): solo ahí se exige el mínimo."""
import csv, math, os, sys
from collections import defaultdict
MINIMO = {"v1.0": {"A": 1., "B": .85}, "v2.0": {"A": 1., "B": 1., "C": .95}}
TOLERANCIA = 5.0   # metros de juego: más lejos cuenta como movido
CUENTAN = ("colocado", "movido", "agrupado")
def estado(f, puestos, cambios, sitio):
    """Estado de un elemento y su motivo."""
    c = cambios.get(f["id"])
    if f["id"] in puestos:
        d = math.dist(puestos[f["id"]], sitio(float(f["lat"]), float(f["lon"])))
        return ("colocado", "") if d <= TOLERANCIA else ("movido", (c or {}).get("motivo", ""))
    return (c["accion"], c.get("motivo", "")) if c and c["accion"] in ("agrupado", "quitado") else ("pendiente", "")
def construido(f, zonas): return any(z["carretera"] == f["carretera"] and float(z["pk_desde"]) <= float(f["pk"]) <= float(z["pk_hasta"]) for z in zonas)
def compara(inv, puestos, cambios, zonas, sitio, version="v1.0"):
    """Filas (id, estado, motivo), cobertura por prioridad en lo construido y lista de fallos."""
    F, C, E = [], defaultdict(lambda: [0, 0]), []
    ids = {f["id"] for f in inv}
    E += [f"{i}: está en el mapa pero no en el inventario" for i in puestos if i not in ids]
    E += [f"{i}: cambio apuntado de algo que no está en el inventario" for i in cambios if i not in ids]
    for f in inv:
        e, m = estado(f, puestos, cambios, sitio); F.append((f["id"], e, m))
        if e in ("movido", "agrupado", "quitado") and not m.strip(): E.append(f"{f['id']}: {e} sin motivo")
        if construido(f, zonas): C[f["prioridad"]][0] += e in CUENTAN; C[f["prioridad"]][1] += 1
    E += [f"prioridad {p}: {C[p][0]} de {C[p][1]}, se pide {m:.0%}" for p, m in MINIMO[version].items() if C[p][1] and C[p][0] < m*C[p][1]]
    return F, dict(C), E
def lee(p):
    if not os.path.exists(p): return []
    with open(p, encoding="utf-8") as f: return list(csv.DictReader(f))
def tabla(inv, F):
    T = defaultdict(lambda: [0, 0, 0]); e = {i: s for i, s, _ in F}
    for f in inv: t = T[(f["carretera"], f["prioridad"], f["tipo"])]; t[0] += 1; t[1] += f["verificado"] == "sí"; t[2] += e[f["id"]] in CUENTAN
    return "\n".join(["| Carretera | Prioridad | Tipo | Conocidos | Verificados | En el mapa |", "|---|---|---|---|---|---|"]+[f"| {c} | {p} | {t} | {a} | {b} | {d} |" for (c, p, t), (a, b, d) in sorted(T.items())])
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); sys.path.insert(0, "scripts/datos")
    from tramos_geo import plano
    inv = lee("data/inventario.csv"); v = sys.argv[1] if len(sys.argv) > 1 else "v1.0"
    F, C, E = compara(inv, {f["id"]: (float(f["x"]), float(f["z"])) for f in lee("salida/colocados.csv")}, {f["id"]: f for f in lee("data/inventario_cambios.csv")}, lee("data/zonas_construidas.csv"), plano, v)
    os.makedirs("salida", exist_ok=True)
    with open("salida/comparacion.csv", "w", newline="", encoding="utf-8") as f: w = csv.writer(f); w.writerow(["id", "estado", "motivo"]); w.writerows(F)
    M = "<!-- cobertura: lo escribe scripts/inventario/comparar.py -->"; s = open("docs/metricas.md", encoding="utf-8").read().split(M)[0].rstrip()
    n = sum(f["verificado"] == "sí" for f in inv)
    open("docs/metricas.md", "w", encoding="utf-8", newline="\n").write(f"{s}\n\n{M}\n## Cobertura del inventario\n\n{len(inv)} elementos conocidos, {n} verificados. \"Conocidos\" es lo que sale en los datos abiertos y en vídeos, no todo lo que hay de verdad: faltan sentidos sin vídeo y la travesía.\n\n{tabla(inv, F)}\n")
    print(len(inv), "elementos;", {s: sum(e == s for _, e, _ in F) for s in ("colocado", "movido", "agrupado", "quitado", "pendiente")}); print("construido:", {k: c for k, c in C.items() if c[1]} or "nada todavía"); [print("FALLO", e) for e in E[:30]]; sys.exit(bool(E))
