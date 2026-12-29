"""Junta las fotos <prefijo>_N.png en una hoja <prefijo>.jpg"""
import sys,glob; from PIL import Image
F=sorted(glob.glob(sys.argv[1]+"_*.png"),key=lambda f:int(f.rsplit("_",1)[1][:-4])); n=len(F); c=2 if n<=6 else 3; o=Image.new("RGB",(960*c,540*(-(-n//c))))
for i,f in enumerate(F): o.paste(Image.open(f).convert("RGB").resize((960,540)),(960*(i%c),540*(i//c)))
o.save(sys.argv[1]+".jpg",quality=85); print(n,"fotos")
