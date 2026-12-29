#!/bin/bash
# Entra con el camion en todos los cruces por todos sus brazos (salida/rodar_todo.txt), en tandas de 24, y deja una hoja por tanda.
split -l 24 -d salida/rodar_todo.txt salida/rodar_tanda_; for t in salida/rodar_tanda_0?; do n=t${t##*_}; bash scripts/rodar.sh $n 6 "$(tr '\n' ' ' < $t)" >/dev/null
D=$(ls -d C:/Users/Ruben/ets2-mcp/data/ba11juego/fotos/*_$n | tail -1); python - "$D" "$t" "salida/rodar_$n.jpg" <<'PY'
import sys,glob,re
from PIL import Image,ImageDraw
F=sorted(glob.glob(sys.argv[1]+"/f_*.png"),key=lambda f:int(re.findall(r"f_(\d+)",f)[0])); N=open(sys.argv[2]).read().split(); O=Image.new("RGB",(1920,260*((len(F)+5)//6)))
for i,f in enumerate(F):
    a=Image.open(f).convert("RGB"); x,y=i%6*320,i//6*260; O.paste(a.resize((320,180)),(x,y)); O.paste(a.crop((1470,700,1690,735)).resize((320,51)),(x,y+180)); ImageDraw.Draw(O).text((x+4,y+236),N[i],fill="yellow")
O.save(sys.argv[3],quality=85)
PY
echo "$n $(ls $D/f_*.png | wc -l)"; done
