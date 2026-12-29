#!/bin/bash
# Con el juego aislado abierto: lleva el camion a varios puntos de la red, acelera recto unos segundos y hace una foto en cada uno.
# Si algo invisible corta la calzada, el velocimetro sale a 0. Uso: rodar.sh nombre segundos "de,a,fraccion[,vuelta] ..."
B=C:/Users/Ruben/ets2-mcp/data/ba11juego; P=$(tr -d '\r\n ' < $B/pid.txt); D=$B/fotos/$(date +%H%M%S)_$1; mkdir -p $D
K=$(python - "$2" "$3" <<'PY'
import json,math,sys
E=json.load(open("salida/relieve.json",encoding="utf-8"))["enlaces"]; o=[]
R=json.load(open("data/red.json",encoding="utf-8"))["enlaces"]
def X_igual(e,X): p=e["nodos"][0]; return math.hypot(X[0][0]-p[0],X[0][1]-p[2])<=math.hypot(X[-1][0]-p[0],X[-1][1]-p[2])
for q in sys.argv[2].split():
    de,a,f,*v=q.split(","); f=float(f); e=next(e for e in E if {de,a}=={e["de"],e["a"]}); inv=(e["de"]!=de)
    if inv: f=1-f
    n=len(e["nodos"])-1; i=min(int(f*n),n-1); t=f*n-i; x,y,z=[p+(r-p)*t for p,r in zip(e["nodos"][i],e["nodos"][i+1])]; s=-1 if inv else 1; d=[s*(r-p) for p,r in zip(e["nodos"][i],e["nodos"][i+1])]; l=math.hypot(d[0],d[2]); d=[c/l for c in d]
    X=next(r for r in R if {de,a}=={r["de"],r["a"]})["eje"]; X=X if X and X_igual(e,X) else X[::-1]; j=min(range(len(X)-1),key=lambda k:math.hypot((X[k][0]+X[k+1][0])/2-x,(X[k][1]+X[k+1][1])/2-z))   # la curva real, no la cuerda entre nodos
    x,z=[(p+r)/2 for p,r in zip(X[j],X[j+1])]; d=[s*(X[j+1][0]-X[j][0]),0,s*(X[j+1][1]-X[j][1])]; l=math.hypot(d[0],d[2]); d=[c/l for c in d]
    x-=d[2]*1.8; z+=d[0]*1.8
    o.append(f"N0:100 -:300 CONSOLA:100 -:400 T=goto_{x:.1f};{y+1.5:.1f};{z:.1f};{math.atan2(-d[0],-d[2]):.3f};0 ENTER:80 -:300 CONSOLA:100 -:2200 CTRLF9 -:1500 N2:100 -:700 W:{int(float(sys.argv[1])*1000)} FOTO S:1800")
print(" ".join(o))
PY
)
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/teclas.ps1 -Id $P -Prefijo $D/f_ -Teclas "$K" | tail -1; python scripts/datos/hoja.py $D/f; cp $D/f.jpg $B/$1.jpg
