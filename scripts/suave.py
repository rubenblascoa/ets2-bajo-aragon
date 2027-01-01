"""Lanza un proceso pesado sin saturar el PC: prioridad baja y sin llenar la RAM (93 %; con BA11_SUAVE=1, 85 % y media maquina, para cuando Rubén juega). Uno cada vez.
Uso: python scripts/suave.py orden argumentos...   Sale con 75 si lo ha parado (o no ha podido empezar) por falta de memoria."""
import ctypes, os, subprocess, sys, time
import psutil
SUAVE = "BA11_SUAVE" in os.environ                                                 # con Rubén jugando: BA11_SUAVE=1 (85 % de RAM, 7 GB, media maquina)
EMPEZAR, PARAR, MAXIMO, NUCLEOS = (79., 85., 7., list(range(os.cpu_count()//2, os.cpu_count()))) if SUAVE else (80., 93., 13., list(range(os.cpu_count())))      # % de RAM en uso para empezar, % en que se para, GB de la orden y nucleos
usada = lambda: psutil.virtual_memory().percent
m = ctypes.windll.kernel32.CreateMutexW(None, False, "ba11_suave")                # el segundo espera a que acabe el primero
ctypes.windll.kernel32.WaitForSingleObject(m, -1)
t = time.time()
while usada() > EMPEZAR:
    if time.time()-t > 300: print("suave: poca memoria libre, no empiezo", file=sys.stderr); sys.exit(75)
    time.sleep(5)
yo = psutil.Process(); yo.cpu_affinity(NUCLEOS); yo.nice(psutil.IDLE_PRIORITY_CLASS if SUAVE else psutil.BELOW_NORMAL_PRIORITY_CLASS)              # lo heredan los hijos
env = dict(os.environ, OMP_NUM_THREADS="8" if SUAVE else "16", OPENBLAS_NUM_THREADS="8" if SUAVE else "16", MKL_NUM_THREADS="8" if SUAVE else "16", NUMBA_NUM_THREADS="8" if SUAVE else "16", DOTNET_PROCESSOR_COUNT="8" if SUAVE else "16", BA11_PROCESOS=str(min(int(os.environ.get("BA11_PROCESOS", 8)), 4 if SUAVE else 8)))
p = subprocess.Popen(sys.argv[1:], env=env); h = psutil.Process(p.pid); pico = 0.
while p.poll() is None:
    try: L = [h, *h.children(recursive=True)]; uso = sum(x.memory_info().rss for x in L if x.is_running())/2**30
    except psutil.Error: time.sleep(.5); continue
    pico = max(pico, uso)
    if usada() > PARAR or uso > MAXIMO:
        for x in L[::-1]:
            try: x.kill()
            except psutil.Error: pass
        print(f"suave: parado; usaba {uso:.1f} GB y la RAM iba al {usada():.0f} %", file=sys.stderr); sys.exit(75)
    time.sleep(1)
print(f"suave: {time.time()-t:.0f} s, pico {pico:.1f} GB", file=sys.stderr); sys.exit(p.returncode)
