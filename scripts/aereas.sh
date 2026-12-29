#!/bin/bash
# Fotos desde arriba con la camara libre, con el juego aislado ya abierto. Cada tanda va a una carpeta nueva.
# uso: aereas.sh nombre altura "x,z x,z ..." | aereas.sh nombre altura piezas [desde] [cuantas]
B=C:/Users/Ruben/ets2-mcp/data/ba11juego; P=$(tr -d '\r\n ' < $B/pid.txt); D=$B/fotos/$(date +%H%M%S)_$1; mkdir -p $D
K=$(python - "$2" "$3" "${4:-0}" "${5:-99}" <<'PY'
import json,sys
h,q,d,n=float(sys.argv[1]),sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); R=json.load(open("salida/relieve.json",encoding="utf-8"))
E=[p for e in R["enlaces"] for p in e["nodos"]]; P=[p["centro"] for p in R["piezas"]] if q=="piezas" else [tuple(map(float,t.split(","))) for t in q.split()]
print(" ".join(f"T=goto_{x:.0f};{min(E,key=lambda e:(e[0]-x)**2+(e[2]-z)**2)[1]+h:.0f};{z:.0f} ENTER:80 -:1300 FOTO" for x,z in P[d:d+n]))
PY
)
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/teclas.ps1 -Id $P -Prefijo $D/f_ -Teclas "CONSOLA:100 -:600 $K CONSOLA:100" | tail -1; python scripts/datos/hoja.py $D/f; cp $D/f.jpg $B/$1.jpg
