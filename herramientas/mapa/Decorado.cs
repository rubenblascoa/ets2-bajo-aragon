using System.Globalization;
using TruckLib.ScsMap;

// Objetos de un modelo dado dentro de un rectangulo: x1 z1 x2 z2
static class Decorado
{
    public static void Ver(string mbd, string modelo, string[] v)
    {
        var c = CultureInfo.InvariantCulture; var r = v.Select(t => float.Parse(t, c)).ToArray();
        var l = Map.Open(mbd).MapItems.Values.OfType<Model>().Where(m => m.Node.Position is var p && p.X > r[0] && p.X < r[2] && p.Z > r[1] && p.Z < r[3]).ToList();
        foreach (var m in l.Where(m => m.Name == modelo)) Console.WriteLine(string.Create(c, $"{m.Name} {m.Uid:x} {m.Node.Position:F0} escala {m.Scale} vista {m.ViewDistance}"));
        Console.WriteLine("con vista de mas de 1000 m o escala mayor de 2: " + string.Join(", ", l.Where(m => m.ViewDistance > 1000 || m.Scale.X > 2).GroupBy(m => m.Name.ToString()).OrderByDescending(g => g.Count()).Select(g => $"{g.Key} x{g.Count()}")));
    }
}
