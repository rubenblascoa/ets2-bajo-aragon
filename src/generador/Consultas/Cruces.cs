using System.Numerics;
using TruckLib.Models.Ppd;
using TruckLib.ScsMap;

// Que prefabs une SCS a cada tipo de carretera: cuantas veces, con que variante y con que geometria
static class Cruces
{
    public static void Ver(string mbd, string carpetaJuego, string tipos)
    {
        using var juego = new Juego(carpetaJuego); var ok = tipos.Split(',').ToHashSet();
        var usos = Map.Open(mbd).MapItems.Values.OfType<Prefab>()
            .Select(p => (p, r: p.Nodes.Select(n => ((n.BackwardItem as Road) ?? (n.ForwardItem as Road))?.RoadType.ToString() ?? "-").ToList()))
            .Where(x => x.r.Any(ok.Contains)).GroupBy(x => x.p.Model.ToString()).OrderByDescending(g => g.Count());
        foreach (var g in usos)
        {
            Console.WriteLine($"{g.Key} x{g.Count()} carreteras {string.Join(" ", g.GroupBy(x => string.Join("|", x.r)).OrderByDescending(x => x.Count()).Take(3).Select(x => $"{x.Key}={x.Count()}"))} variantes {string.Join(" ", g.GroupBy(x => $"{x.p.Variant}/{x.p.Look}").OrderByDescending(x => x.Count()).Take(3).Select(x => $"{x.Key}={x.Count()}"))} origen {string.Join(",", g.Select(x => x.p.Origin).Distinct().Take(5))}");
        }
    }
}
