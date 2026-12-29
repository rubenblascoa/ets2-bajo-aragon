using System.Numerics;
using TruckLib.ScsMap;
// Areas de trafico de SCS: reglas usadas y un ejemplo de cada una. Uso: ba11 areas <juego> <sector>...
static class Areas
{
    public static void Ver(string juegoDir, string[] sectores)
    {
        using var juego = new Juego(juegoDir); var dir = Directory.CreateTempSubdirectory("ba11t").FullName; foreach (var s in sectores) juego.Sector(s, dir);
        var m = Insercion.Abrir(dir, sectores);
        foreach (var g in m.MapItems.Values.OfType<TrafficArea>().GroupBy(a => a.Rule.ToString()).OrderByDescending(g => g.Count()))
        {
            var a = g.First();
            Console.WriteLine($"{g.Count()} x {g.Key} nodos {g.Min(x => x.Nodes.Count)}-{g.Max(x => x.Nodes.Count)} rango {string.Join(",", g.Select(x => x.Range).Distinct().Take(4))} etiquetas [{string.Join(";", g.SelectMany(x => x.Tags.Select(t => t.ToString())).Distinct().Take(6))}] fichero {a.ItemFile} cruce {g.Count(x => x.CrossroadArea)}");
            Console.WriteLine($"     ej. ({string.Join(" ", a.Nodes.Take(6).Select(n => $"{n.Position.X:F0},{n.Position.Y:F1},{n.Position.Z:F0}"))})");
        }
    }
}
