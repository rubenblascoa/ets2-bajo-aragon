using System.Globalization;
using System.Numerics;
using TruckLib.ScsMap;

// Elementos cuya caja o nodos quedan cerca de un punto, con su altura: para saber que es algo que flota
static class Encima
{
    public static void Ver(string mbd, string x, string z, string radio)
    {
        var c = CultureInfo.InvariantCulture; var q = new Vector2(float.Parse(x, c), float.Parse(z, c)); float r = float.Parse(radio, c);
        var map = Map.Open(mbd);
        foreach (var g in map.MapItems.Values.Select(i => (i, n: i switch { PolylineItem p => new[] { p.Node, p.ForwardNode }, Prefab p => p.Nodes.ToArray(), PolygonItem p => p.Nodes.ToArray(), SingleNodeItem s => new[] { s.Node }, _ => Array.Empty<INode>() }))
            .Select(t => (t.i, t.n, d: t.n.Length == 0 ? 1e9f : t.n.Min(n => Vector2.Distance(new(n.Position.X, n.Position.Z), q)))).Where(t => t.d < r).OrderBy(t => t.d).GroupBy(t => t.i.GetType().Name))
            Console.WriteLine($"{g.Key} {g.Count()}: " + string.Join(" | ", g.Take(12).Select(t => string.Create(c, $"{t.i switch { Terrain e => $"largo {e.Length:F0} ", Model m => m.Name + " ", Buildings b => b.Name + " ", Curve k => k.Model + " ", _ => "" }}{t.i.Uid:x} a {t.d:F0} m, y {t.n.Min(n => n.Position.Y):F0}..{t.n.Max(n => n.Position.Y):F0}"))));
    }
}
