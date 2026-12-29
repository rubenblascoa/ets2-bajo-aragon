#!/bin/bash
# Fotografia los modelos de una lista (token;variante;aspecto;nombre;ancho;alto), cada uno por +Z y por -Z. Uso: catalogo.sh lista prefijo   -> salida/<prefijo>_N.jpg
source scripts/red.sh; BA11_CATALOGO=$1 generar > salida/generar_cat.txt 2>&1 || { tail -3 salida/generar_cat.txt; exit 1; }
bash scripts/probar_red.sh cat acceso_oeste n232_n211 0.45 "E:300 FOTO" | tail -1
B=C:/Users/Ruben/ets2-mcp/data/ba11juego; P=$(tr -d '\r\n ' < $B/pid.txt); D=$B/fotos/$(date +%H%M%S)_cat; mkdir -p $D
K=$(python - "$1" <<'PY'
import sys
o=[]
for i,l in enumerate(open(sys.argv[1]).read().split("\n")):
    c=l.split(";"); w,h=float(c[4]),float(c[5]); d=max(w*.95,h*1.5,9)+8; x=-50900+i%10*120; z=44300+i//10*200
    for s,y in ((1,0),(-1,3.1416)): o.append(f"T=goto_{x};{300+h*.55:.1f};{z+s*d:.1f};{y};-0.04 ENTER:80 -:{1600 if i==0 or s==1 else 700} FOTO")
print(" ".join(o))
PY
)
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/teclas.ps1 -Id $P -Prefijo $D/f_ -Teclas "N0:100 -:400 CONSOLA:100 -:600 $K CONSOLA:100" | tail -1
python - $D "$1" "$2" <<'PY'
import sys
from PIL import Image,ImageDraw
D,l,p=sys.argv[1:]; L=open(l).read().split("\n"); N=12
for k in range(0,len(L),N):
    O=Image.new("RGB",(1920,4*300))
    for j,c in enumerate(L[k:k+N]):
        for s in (0,1):
            a=Image.open(f"{D}/f_{(k+j)*2+s+1}.png").convert("RGB").crop((240,30,1460,1000)).resize((318,253)); O.paste(a,((j%3)*640+s*320,j//3*300))
        c=c.split(";"); ImageDraw.Draw(O).text(((j%3)*640+4,j//3*300+258),f"{c[0]}  {c[3]}  {c[4]} x {c[5]} m   (izq +Z, der -Z)",fill="yellow")
    O.save(f"salida/{p}_{k//N}.jpg",quality=85)
PY
