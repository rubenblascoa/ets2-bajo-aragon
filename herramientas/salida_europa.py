"""Copia la cabecera original de Europa cambiando solo el punto de salida (para -preview en la carpeta aislada; NO se distribuye).
uso: salida_europa.py <europe.mbd original> <destino> x y z rumbo_grados"""
import sys,struct,math
o,d,*v=sys.argv[1:];x,y,z,r=map(float,v)
b=bytearray(open(o,"rb").read())
assert struct.unpack_from("<I",b,0)[0]==900 and struct.unpack_from("<ff",b,0x3c)==(19.0,3.0)
struct.pack_into("<3f",b,0x18,x,y,z)
struct.pack_into("<I",b,0x24,0x4b000800)  # desplazamiento en bloques de 512 m (12 bits x, 12 bits z): cero
a=math.radians(r)/2;struct.pack_into("<4f",b,0x28,math.cos(a),0,math.sin(a),0)
open(d,"wb").write(b);print("salida",x,y,z,r)
