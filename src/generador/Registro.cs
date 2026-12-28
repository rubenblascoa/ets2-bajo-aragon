using System.Text.RegularExpressions;

// Compara dos game.log.txt y separa los errores y avisos que solo salen con el mod.
static partial class Registro
{
    [GeneratedRegex(@"^\d+:\d+:\d+\.\d+ : ")] private static partial Regex Hora();

    public static Dictionary<string, int> Leer(IEnumerable<string> lineas) => lineas
        .Where(l => l.Contains("<ERROR>") || l.Contains("<WARNING>"))
        .Select(l => Hora().Replace(l, "").Trim()).GroupBy(l => l).ToDictionary(g => g.Key, g => g.Count());

    // Los del menu se repiten un numero distinto de veces en cada arranque: cuenta que aparezca, no cuantas
    public static List<string> Nuevos(IEnumerable<string> sin, IEnumerable<string> con)
    { var a = Leer(sin); return Leer(con).Keys.Where(k => !a.ContainsKey(k)).ToList(); }

    public static int Comparar(string sin, string con)
    {
        var a = File.ReadAllLines(sin); var b = File.ReadAllLines(con);
        if (!b.Any(l => l.Contains("Map loaded")) || !a.Any(l => l.Contains("Map loaded"))) { Console.WriteLine("ERROR: algun registro no llega a \"Map loaded\""); return 1; }
        var n = Nuevos(a, b);
        Console.WriteLine($"sin el mod: {Leer(a).Count} errores o avisos distintos; con el mod: {Leer(b).Count}; nuevos: {n.Count}");
        foreach (var l in n) Console.WriteLine("  " + l);
        return n.Any(l => l.Contains("<ERROR>")) ? 1 : 0;
    }
}
