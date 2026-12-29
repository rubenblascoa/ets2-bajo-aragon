using System.Numerics;
using TruckLib.ScsMap;
// Donde pone SCS una senal respecto a su carretera: distancia al eje, altura y giro. Uso: ba11 postes <juego> <senal,senal> <sector>...
static class Postes
{
    public static void Ver(string juegoDir, string senales, string[] sectores)
    {
        using var juego = new Juego(juegoDir); var dir = Directory.CreateTempSubdirectory("ba11p").FullName; foreach (var s in sectores) juego.Sector(s, dir);
        var m = Insercion.Abrir(dir, sectores); var R = m.MapItems.Values.OfType<Road>().Where(r => r.RoadType.ToString() == "ibe14").ToList(); int n = 0;
        foreach (var s in m.MapItems.Values.OfType<Sign>().Where(s => senales.Split(',').Contains(s.Model.ToString())))
        {
            var p = s.Node.Position; (Road r, float t, float d) mejor = (null, 0, 1e9f);
            foreach (var r in R) { Vector3 a = r.Node.Position, b = r.ForwardNode.Position; if (Vector3.Distance(a, p) > 200) continue; for (float t = 0; t <= 1; t += .05f) { var q = r.InterpolateCurve(t) is var o ? o.Position : a; var d = Vector2.Distance(new(q.X, q.Z), new(p.X, p.Z)); if (d < mejor.d) mejor = (r, t, d); } }
            if (mejor.r == null || mejor.d > 15 || n++ > 24) continue;
            var c = mejor.r.InterpolateCurve(mejor.t); var dir2 = Vector3.Transform(-Vector3.UnitZ, c.Rotation); var ds = Vector3.Transform(-Vector3.UnitZ, s.Node.Rotation); var v = p - c.Position; float lado = dir2.X * v.Z - dir2.Z * v.X;
            float ang = MathF.Atan2(dir2.X * ds.Z - dir2.Z * ds.X, dir2.X * ds.X + dir2.Z * ds.Z) * 57.3f;
            Console.WriteLine($"{s.Model} lado {(lado > 0 ? "derecha" : "izquierda")} {mejor.d:F1} m, alto {v.Y:F2}, giro respecto a la via {ang:F0}, arcen {mejor.r.Right.LeftEdge}/{mejor.r.Right.RightEdge} aspecto '{s.Look}' variante '{s.Variant}' sigue {s.FollowRoadDir} vista {s.ViewDistance} fichero {s.ItemFile} plantilla '{s.SignTemplate}'");
        }
    }
}
