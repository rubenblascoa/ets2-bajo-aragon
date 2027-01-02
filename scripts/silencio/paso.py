"""Prueba de paso por calculo: un camion con remolque recorre la A-1702 por su carril en los dos sentidos y se mide cuanto se le va la trasera hacia dentro.
Cabeza de 3,8 m entre ejes; semirremolque de 8,1 m del enganche al eje central y 2,55 m de ancho (medidas habituales, no de un modelo del juego). Eje del carril a 1,75 m. No sustituye a conducirlo.
Uso: python scripts/silencio/paso.py"""
import json
import numpy as np
from scipy.interpolate import splev, splprep
CAB, REM, ANCHO = 3.8, 8.1, 2.55; peor = 0
for e in json.load(open("data/red.json", encoding="utf-8"))["enlaces"]:
    if e["via"] not in ("A-1702", "A-2403"): continue
    N = np.array(e["eje"], float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(N, axis=0).T))]; t, _ = splprep(N.T, u=s, s=len(N)*.01); S = np.arange(0, s[-1], .5)
    for sg in (1, -1):
        P, D = (np.array(splev(S, t, der=k)).T[::sg] for k in (0, 1)); D = D*sg/np.hypot(*D.T)[:, None]; n = np.stack([-D[:, 1], D[:, 0]], 1); F = P+n*1.75      # z crece al sur: la derecha es (-dz, dx)
        a = F[0]-D[0]*CAB; b = a-D[0]*REM; W = []
        for i, f in enumerate(F):
            a = f+(a-f)/np.hypot(*(a-f))*CAB; b = a+(b-a)/np.hypot(*(b-a))*REM; j = max(0, i-60); k = j+np.hypot(*(P[j:i+1]-b).T).argmin(); W.append((b-P[k])@n[k])
        W = np.array(W[40:]); i = W.argmin(); inv = max(0, ANCHO/2-W.min()); peor = max(peor, inv); print(f"{e['via']} {e['de']}-{e['a']} {'ida' if sg > 0 else 'vuelta'}: la trasera invade {inv:.2f} m del carril contrario (metro {S[::sg][i+40]:.0f}); por la derecha llega a {W.max()+ANCHO/2:.2f} m del eje (calzada y arcen, hasta 6,25)")
print(f"peor invasion {peor:.2f} m:", "pasa con remolque" if peor < 1.75 else "ocupa mas de medio carril contrario")
