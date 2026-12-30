using TruckLib.ScsMap;
using System.Numerics;
// Que servicios hay en unos sectores y de que pieza cuelga cada uno: talleres, garajes, aparcamientos, empresas. Uso: ba11 servicios <juego> <sector>...
static class Servicios
{
    public static void Ver(string juegoDir, string[] sectores)
    {
        using var juego = new Juego(juegoDir); var dir = Directory.CreateTempSubdirectory("ba11s").FullName; foreach (var s in sectores) try { juego.Sector(s, dir); } catch (Exception e) { Console.WriteLine($"# {s}: {e.Message}"); }
        var m = Insercion.Abrir(dir, sectores);
        foreach (var p in m.MapItems.Values.OfType<Prefab>().Where(p => p.SlaveItems.Count > 0))
        {
            Console.WriteLine($"{p.Model} variante {p.Variant} aspecto {p.Look} en {p.Nodes[0].Position:F0}, origen {p.Origin}");
            Vector3 F(INode n) => Vector3.Transform(-Vector3.UnitZ, n.Rotation); float Sale(INode n) { var o = p.Nodes.MinBy(q => Vector3.Distance(q.Position, n.Position)); var a = o.Position - n.Position; a.Y = 0; return Vector3.Dot(F(n), Vector3.Normalize(a)); }      // 1: mira hacia la salida
            foreach (var s in p.SlaveItems) if (m.MapItems.TryGetValue(s.Uid, out var i)) foreach (var (que, n) in i switch { Company c => c.SpawnPoints.Select(q => (q.Type.ToString(), q.Node)), Garage g => g.TrailerSpawnPoints.Select(q => ("remolque", q)).Append((g.IsBuyPoint ? "compra" : "garaje", g.Node)), Service v => [(v.ServiceType.ToString(), v.Node)], _ => [] }) Console.WriteLine($"   mira {que} {F(n):F2} salida {Sale(n):F2}");
            foreach (var s in p.SlaveItems) Console.WriteLine("   " + (m.MapItems.TryGetValue(s.Uid, out var i) ? i switch
            {
                Garage g => $"Garage ciudad {g.CityName} compra {g.IsBuyPoint} remolques {g.TrailerSpawnPoints?.Count} en {g.Node.Position:F1}",
                FuelPump f => $"FuelPump en {f.Node.Position:F1}",
                Service v => $"Service {v.ServiceType} nodos {v.Nodes?.Count} en {v.Node.Position:F1}",
                Company c => $"Company {c.CompanyName} de {c.CityName}: {string.Join(' ', c.SpawnPoints.GroupBy(q => q.Type).Select(g => $"{g.Key}x{g.Count()}"))} en {c.Node.Position:F1}",
                _ => i.GetType().Name + " " + s.Uid
            } : "fuera del sector"));
        }
    }
}
