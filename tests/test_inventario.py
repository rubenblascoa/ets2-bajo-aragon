"""Pruebas del control del inventario. Uso: python -m unittest discover -s tests"""
import sys, unittest
sys.path.insert(0, "scripts/inventario")
from comparar import compara, lee
S = lambda la, lo: (la*100, lo*100)
f = lambda i, p="A", pk="10": dict(id=i, prioridad=p, carretera="N-232", pk=pk, lat="1", lon="1")
Z = [dict(carretera="N-232", pk_desde="0", pk_hasta="50")]
class Control(unittest.TestCase):
    def e(s, inv, puestos={}, cambios={}, zonas=Z, v="v1.0"): return compara(inv, puestos, cambios, zonas, S, v)
    def test_colocado(s): F, _, E = s.e([f("a")], {"a": (100, 103)}); s.assertEqual((F[0][1], E), ("colocado", []))
    def test_movido_sin_motivo_falla(s): F, _, E = s.e([f("a")], {"a": (100, 130)}); s.assertEqual(F[0][1], "movido"); s.assertTrue(E)
    def test_movido_con_motivo(s): s.assertEqual(s.e([f("a")], {"a": (100, 130)}, {"a": dict(accion="movido", motivo="cruce")})[2], [])
    def test_quitado_de_a_no_llega_al_minimo(s): s.assertTrue(any("prioridad A" in e for e in s.e([f("a")], cambios={"a": dict(accion="quitado", motivo="no cabe")})[2]))
    def test_agrupado_cuenta(s): s.assertEqual(s.e([f("a")], cambios={"a": dict(accion="agrupado", motivo="repetida")})[2], [])
    def test_pendiente_fuera_de_zona_no_falla(s): s.assertEqual(s.e([f("a", pk="60")])[2], [])
    def test_minimo_b(s):
        inv = [f(str(i), "B") for i in range(20)]; p = lambda n: {str(i): (100, 100) for i in range(n)}
        s.assertEqual(s.e(inv, p(17))[2], []); s.assertTrue(s.e(inv, p(16))[2]); s.assertTrue(s.e(inv, p(19), v="v2.0")[2])
    def test_desconocido_en_el_mapa(s): s.assertTrue(s.e([], {"x": (0, 0)})[2])
class Datos(unittest.TestCase):
    def test_inventario(s):
        R = lee("data/inventario.csv"); O = {x["codigo"] for x in lee("data/senales_oficiales.csv")}
        s.assertEqual(len({r["id"] for r in R}), len(R))
        for r in R:
            s.assertIn(r["prioridad"], "ABC"); s.assertIn(r["verificado"], ("sí", "no")); s.assertTrue(r["fuente"] and r["tipo"], r["id"]); float(r["pk"])
            s.assertTrue(40.9 < float(r["lat"]) < 41.2 and -.35 < float(r["lon"]) < .05, r["id"])
            if r["codigo"]: s.assertIn(r["codigo"], O)
if __name__ == "__main__": unittest.main()
