using System.Numerics;
using TruckLib.ScsMap;

// Que marcas llevan las carreteras reales dentro y fuera de las ciudades, y que pais llevan los nodos
static class Ciudad
{
    public static void Ver(string mbd)
    {
        var map = Map.Open(mbd);
        var areas = map.MapItems.Values.OfType<CityArea>().ToList();
        bool Dentro(Vector3 q) => areas.Any(a => Math.Abs(q.X - a.Node.Position.X) < a.Width / 2 && Math.Abs(q.Z - a.Node.Position.Z) < a.Height / 2);
        var rs = map.MapItems.Values.OfType<Road>().Select(r => (r.IsCityRoad, d: Dentro(r.Node.Position), r.Node.ForwardCountry)).ToList();
        foreach (var d in new[] { true, false })
            Console.WriteLine($"{(d ? "dentro" : "fuera")} de ciudad: {rs.Count(x => x.d == d && x.IsCityRoad)} con IsCityRoad de {rs.Count(x => x.d == d)}");
        Console.WriteLine("pais (ForwardCountry): " + string.Join(", ", rs.GroupBy(x => x.ForwardCountry).OrderByDescending(g => g.Count()).Select(g => $"{g.Key}:{g.Count()}")));
    }
}
