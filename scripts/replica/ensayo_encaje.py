# Ensayo del reparto nuevo, sin tocar nada: donde caen los cruces y que separacion queda
import sys,json,math,numpy as np; sys.path[:0]=['scripts/datos','scripts/red','scripts/replica']; sys.stdout.reconfigure(encoding='utf-8')
import tramos_geo as T; from geo import utm; sys.path.insert(0,'scripts/red'); import red
A,R0,R1,RF=T.ALC,T.R0,T.R1,T.RF; C0,C1=1300/19.8648,1300.
def vieja_inv(p):
    d=np.array(p,float)-A; r=np.hypot(*d); return (A+d if r>=RF else A+d/r*(r*R0/R1 if r<R1 else R0+(r-R1)*(RF-R0)/(RF-R1)))
def nueva(p):
    d=p-A; r=np.hypot(*d); return p if r>=RF or r==0 else A+d/r*(r*C1/C0 if r<C0 else C1+(RF-C1)*((r-C0)/(RF-C0))**.55)
print('giro',math.degrees(math.atan2(T.J['b'],T.J['a'])),'escala',1000/math.hypot(T.J['a'],T.J['b']))
# el centro del juego frente al origen de la replica, y error de la proyeccion local en 1300 m
O=np.array([741000.,4548300.]); g=math.atan2(T.J['b'],T.J['a']); E=[]
for la in np.linspace(41.040,41.062,5):
    for lo in np.linspace(-.148,-.119,5):
        x,y=np.array(utm(la,lo))-O; q=nueva(np.array(T.juego(la,lo))); E.append((x,y,*q))
E=np.array(E); r=np.hypot(E[:,2]-A[0],E[:,3]-A[1])<1290; E=E[r]; M=np.c_[E[:,0],E[:,1],np.ones(len(E))]; s,res,*_=np.linalg.lstsq(M,E[:,2:],rcond=None); print('ajuste local->juego',s.round(5).tolist(),'error max m',np.abs(M@s-E[:,2:]).max().round(2),'giro',math.degrees(math.atan2(s[0,1],s[0,0])).__round__(3))
N={k:nueva(vieja_inv(v[1:])) for k,v in red.CRUCES.items()}
for k,v in N.items(): print(f"{k:20}{v.round().astype(int).tolist()} r={np.hypot(*(v-A)):.0f}", 'DENTRO' if np.hypot(*(v-A))<1300 else '')
K=[k for k in N if np.hypot(*(N[k]-A))>=1300]; D=sorted((np.hypot(*(N[a]-N[b])),a,b) for i,a in enumerate(K) for b in K[i+1:]); print('mas juntos:',[(round(d),a,b) for d,a,b in D[:8]])
S=json.load(open('salida/scs.json')); Q=np.vstack([np.array(a['nodos'],float)[:,[0,2]] for a in S if a['nodos'] and a['tipo'] in('Road','Prefab','Buildings','Company')]); print('distancia minima de un cruce a SCS:',min((round(np.hypot(*(Q-v).T).min()),k) for k,v in N.items()))
