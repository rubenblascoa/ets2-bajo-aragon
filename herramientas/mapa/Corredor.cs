using System.Globalization;
using System.Numerics;
using TruckLib.ScsMap;

// Que elementos del juego hay a menos de "radio" metros de una linea (x1 z1 x2 z2 ...): dice si el camino esta libre.
static class Corredor
{
    public static void Ver(string mbd, string radio, string[] v)
    {
        var c = CultureInfo.InvariantCulture; float r = float.Parse(radio, c);
        var q = Enumerable.Range(0, v.Length / 2).Select(i => new Vector2(float.Parse(v[2 * i], c), float.Parse(v[2 * i + 1], c))).ToList();
        float Dist(Vector2 p) => Enumerable.Range(0, q.Count - 1).Min(i =>
        { var d = q[i + 1] - q[i]; var t = Math.Clamp(Vector2.Dot(p - q[i], d) / d.LengthSquared(), 0, 1); return Vector2.Distance(p, q[i] + d * t); });
        var map = Map.Open(mbd);
        var cerca = map.Nodes.Values.Where(n => Dist(new(n.Position.X, n.Position.Z)) < r).ToList();
        foreach (var g in cerca.SelectMany(n => new[] { n.ForwardItem, n.BackwardItem }.OfType<MapItem>().Select(i => (i, n.Position))).DistinctBy(x => x.i.Uid).GroupBy(x => x.i.GetType().Name))
            Console.WriteLine($"{g.Key} {g.Count()}: " + string.Join(" ", g.Take(8).Select(x => $"({x.Position.X:F0},{x.Position.Y:F0},{x.Position.Z:F0})")));
        Console.WriteLine("sectores de la linea que ya existen: " + string.Join(" ", q.Select(p => ((int)MathF.Floor(p.X / 4000), (int)MathF.Floor(p.Y / 4000))).Distinct()
            .Select(s => $"{s}={map.Sectors.Keys.Any(k => k.X == s.Item1 && k.Z == s.Item2)}")));
    }
}
