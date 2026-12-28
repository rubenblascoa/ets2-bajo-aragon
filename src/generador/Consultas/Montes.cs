using System.Globalization;
using System.Numerics;
using TruckLib.ScsMap;

// Montanas de fondo (1143) que pisan alguna carretera. Las que flotan muy abajo (y < -300) no cuentan.
static class Montes
{
    public static void Ver(string mbd)
    {
        var map = Map.Open(mbd); var c = CultureInfo.InvariantCulture; int n = 0, t = 0;
        var pts = map.MapItems.Values.OfType<Road>().SelectMany(r => Enumerable.Range(0, 11).Select(i => (r, p: Vector3.Lerp(r.Node.Position, r.ForwardNode.Position, i / 10f)))).ToList();
        foreach (var m in map.MapItems.Values.OfType<Model>().Where(m => m.Name == "1143" && m.Node.Position.Y > -300))
        {
            t++; var (r, d) = pts.Select(q => (q.r, Retoques.AMontana(m, m.Node.Position, q.p))).MinBy(q => q.Item2);
            if (d < 15) { n++; Console.WriteLine(string.Create(c, $"{m.Uid:x} {m.Node.Position:F0} a {d:F0} m de {r.RoadType} {r.Node.Position:F0} ui={r.ShowInUiMap}")); }
        }
        Console.WriteLine($"{n} de {t} montanas pisan carretera");
    }
}
