"""30 elementos al azar para que Rubén los compruebe -> docs/comprobacion_30.csv. Uso: python scripts/inventario/muestra.py [semilla]"""
import csv, random, sys
F = [f for f in csv.DictReader(open("data/inventario.csv", encoding="utf-8")) if f["prioridad"] in "AB"]; random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 2026)
with open("docs/comprobacion_30.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f, delimiter=";"); w.writerow("id tipo codigo texto carretera pk sentido lado mapa esta_bien que_cambia".split())
    for e in sorted(random.sample(F, 30), key=lambda e: (e["carretera"], float(e["pk"]))): w.writerow([e[k] for k in "id tipo codigo texto carretera pk sentido lado".split()]+[f"https://www.openstreetmap.org/?mlat={e['lat']}&mlon={e['lon']}#map=19/{e['lat']}/{e['lon']}", "", ""])
