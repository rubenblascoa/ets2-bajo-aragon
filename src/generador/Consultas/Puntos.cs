using System.Numerics;
using TruckLib.ScsMap;
// Puntos de camara en calles de las ciudades de unos sectores: 4 por ciudad, los mas repartidos. Uso: ba11 puntos <juego> <sector>...
static class Puntos
{
    public static void Ver(string juegoDir, string[] sectores)
    {
        using var juego = new Juego(juegoDir);
        foreach (var s in sectores)
        {
            var dir = Directory.CreateTempSubdirectory("ba11q").FullName; Map m; try { juego.Sector(s, dir); m = Insercion.Abrir(dir, [s]); } catch (Exception e) { Console.WriteLine($"# {s}: {e.GetType().Name}"); continue; }
            foreach (var c in m.MapItems.Values.OfType<CityArea>().Where(c => c.ShowInUi))
            {
                var p = c.Node.Position; var R = m.MapItems.Values.OfType<Road>().Where(r => r.Length > 25 && Vector3.Distance(r.Node.Position, p) < 700).ToList(); var L = new List<Road>();
                while (L.Count < 4 && R.Count > 0) { var r = L.Count == 0 ? R.MinBy(q => Vector3.Distance(q.Node.Position, p)) : R.Where(q => L.All(o => Vector3.Distance(o.Node.Position, q.Node.Position) > 90)).MinBy(q => Vector3.Distance(q.Node.Position, p)); if (r == null) break; L.Add(r); }
                foreach (var r in L) { var d = r.ForwardNode.Position - r.Node.Position; var o = r.Node.Position + new Vector3(0, 2.6f, 0); Console.WriteLine(FormattableString.Invariant($"{c.Name};{o.X:F1};{o.Y:F1};{o.Z:F1};{MathF.Atan2(-d.X, -d.Z):F3};0")); }
            }
        }
    }
}
