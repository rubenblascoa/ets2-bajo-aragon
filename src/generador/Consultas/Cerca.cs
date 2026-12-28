using System.Globalization;
using System.Numerics;
using TruckLib.ScsMap;

// Carreteras cercanas a un punto y areas de ciudad que las cubren (para elegir una salida de prueba)
static class Cerca
{
    public static void Ver(string mbd, string x, string z, string ciudad)
    {
        var map = Map.Open(mbd);
        var q = new Vector3(float.Parse(x, CultureInfo.InvariantCulture), 0, float.Parse(z, CultureInfo.InvariantCulture));
        var areas = map.MapItems.Values.OfType<CityArea>().Where(a => a.Name.ToString() == ciudad).ToList();
        foreach (var a in areas) Console.WriteLine($"area {a.Node.Position} {a.Width}x{a.Height} giro {a.Node.Rotation}");
        bool En(Vector3 p) => areas.Any(a => Math.Abs(p.X - a.Node.Position.X) < a.Width / 2 && Math.Abs(p.Z - a.Node.Position.Z) < a.Height / 2);
        foreach (var r in map.MapItems.Values.OfType<Road>().OrderBy(r => Vector2.Distance(new(r.Node.Position.X, r.Node.Position.Z), new(q.X, q.Z))).Take(16))
        {
            Vector3 a = r.Node.Position, b = r.ForwardNode.Position, d = b - a;
            Console.WriteLine($"{r.RoadType} L={r.Length:F0} {a} -> {b} rumbo {MathF.Atan2(-d.X, -d.Z) * 180 / MathF.PI:F1} ciudad {En(a)}/{En(b)}");
        }
    }
}
