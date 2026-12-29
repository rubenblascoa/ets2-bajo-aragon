"""Qué señal española del juego sirve para cada código oficial -> data/senales_juego.csv
Uso: python scripts/inventario/senales_juego.py <sign.sii del juego>. El modelo se ha elegido por su nombre: falta verlo en el juego."""
import csv, re, sys
S = dict(re.findall(r'sign_model\s*:\s*(\S+)\s*\{[^}]*?model_desc:\s*"([^"]+)"', open(sys.argv[1], encoding="utf-8", errors="ignore").read()))
O = {f["codigo"]: f["nombre"] for f in csv.DictReader(open("data/senales_oficiales.csv", encoding="utf-8"))}
M = [("R-1", "", "ibe_68"), ("R-2", "", "ibe_73"), ("R-3", "", "ibe_77"), ("R-4", "", "ibe_79"), ("R-101", "", "ibe_72"), ("R-116", "", "ibe_1401d"), ("R-302", "", "ibe_37"), ("R-303", "", "ibe_36"), ("R-305", "", "ibe_84"), ("R-307", "", "ibe_80"), ("R-308", "", "ibe_78"), ("R-402", "", "ibe_45")]
M += [("R-301", v, i) for v, i in (("30", "ibe_49"), ("40", "ibe_51"), ("50", "ibe_105"), ("60", "ibe_52"), ("70", "ibe_50"), ("80", "ibe_106"), ("90", "ibe_108"), ("100", "ibe_47"), ("110", "ibe_48"), ("120", "ibe_107"))]
M += [("P-3", "", "ibe_71"), ("P-4", "", "ibe_88"), ("P-13a", "", "ibe_76"), ("P-13b", "", "ibe_75"), ("P-16a", "", "ibe_81"), ("P-16b", "", "ibe_82"), ("P-17", "", "ibe_83"), ("P-18", "", "ibe_43"), ("P-25", "", "ibe_104"), ("S-15a", "", "ibe_0"), ("S-17", "", "ibe_67"), ("S-19", "", "ibe_1401o"), ("S-105", "", "ibe_1"), ("S-500", "", "ibe_2k008"), ("S-510", "", "ibe_2k009")]
# lo que hará falta y no aparece con nombre reconocible entre las señales españolas
FALTAN = ["R-107", "R-201", "R-203", "R-204", "R-205", "R-306", "R-502", "P-1", "P-1a", "P-1b", "P-14a", "P-14b", "P-19", "P-20a", "P-20b", "P-21a", "P-23", "P-24", "P-26", "P-29", "S-13", "S-109", "S-572", "S-574"]
with open("data/senales_juego.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow("codigo valor nombre_oficial senal_juego modelo estado".split())
    for c, v, i in M: w.writerow([c, v, O[c], "sign."+i, S["sign."+i], "elegida por el nombre, sin ver"])
    for c in FALTAN: w.writerow([c, "", O[c], "", "", "no encontrada: buscar o crear"])
sys.stdout.reconfigure(encoding="utf-8"); print(len(M), "con modelo,", len(FALTAN), "sin modelo"); [print(c, v, O[c], "<-", S["sign."+i].split("/")[-1]) for c, v, i in M if c != "R-301"]
