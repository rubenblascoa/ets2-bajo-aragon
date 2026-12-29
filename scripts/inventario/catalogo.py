"""Catálogo oficial de señales (RD 465/2025) -> data/senales_oficiales.csv. Uso: python scripts/inventario/catalogo.py <texto del PDF del BOE>"""
import csv, re, sys
t = open(sys.argv[1], encoding="utf-8").read(); F = {}
t = re.sub(r"BOLETÍN OFICIAL DEL ESTADO|Núm\. 145.*|cve: BOE.*|Verificable en.*", "", t)
# en las tablas el código va al principio de línea, seguido del nombre; la descripción empieza en la línea de debajo
for m in re.finditer(r"\n[ \t]*\n[ \t]*([PRS]-\d+(?:\.\d+)?[a-z]?)[ \t]+([A-ZÁÉÍÓÚÑ«][^\n]+(?:\n[ \t]*[a-záéíóúñ][^\n]*){0,3})\n", t):
    n = re.sub(r"\s+", " ", m[2]).strip().rstrip(".")
    if len(n) < 260: F.setdefault(m[1], n)
with open("data/senales_oficiales.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["codigo", "nombre"]); w.writerows(sorted(F.items(), key=lambda x: (x[0][0], int(re.search(r"\d+", x[0])[0]), x[0])))
sys.stdout.reconfigure(encoding="utf-8"); print(len(F), {k: sum(c[0] == k for c in F) for k in "PRS"})
