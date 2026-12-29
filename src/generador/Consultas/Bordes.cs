using System.Numerics;
using TruckLib.ScsMap;

// En que fichero esta cada nodo de los elementos que cruzan el limite de un sector. Uso: ba11 bordes <carpeta con sectores> <sector>...
static class Bordes
{
    public static void Ver(string dir, string[] sectores)
    {
        if (File.Exists(Path.Combine(dir, "base.scs")))      // la carpeta del juego: se copian los sectores originales a una temporal
        {
            using var juego = new Juego(dir); dir = Path.Combine(Path.GetTempPath(), "ba11_bordes"); foreach (var s in sectores) juego.Sector(s, dir);
        }
        var nodosEn = new Dictionary<ulong, List<string>>();
        foreach (var s in sectores) foreach (var e in new[] { ".base", ".aux" })
            foreach (var (u, _) in Insercion.Nodos(File.ReadAllBytes(Path.Combine(dir, s + e)))) { if (!nodosEn.TryGetValue(u, out var l)) nodosEn[u] = l = []; l.Add(s[3..] + e); }
        Console.WriteLine($"nodos {nodosEn.Count}; en mas de un fichero {nodosEn.Count(x => x.Value.Count > 1)}: {string.Join(", ", nodosEn.Where(x => x.Value.Count > 1).GroupBy(x => string.Join("+", x.Value)).Select(g => $"{g.Key} {g.Count()}"))}");
        var m = Insercion.Abrir(dir, sectores); var fuera = Insercion.NodosFuera(dir, sectores, m);
        Console.WriteLine($"elementos con nodos fuera de su fichero: {fuera.Count} de {m.MapItems.Count} {string.Join(", ", fuera.GroupBy(i => i.ItemType).Select(g => $"{g.Key} {g.Count()}"))}");
        static string S(Vector3 p) => $"{(int)MathF.Floor(p.X / 4000):+0000;-0000}{(int)MathF.Floor(p.Z / 4000):+0000;-0000}";
        var casos = m.MapItems.Values.Select(i => (i, n: Validador.Nodos(i).ToList())).Where(t => t.n.Count > 1 && t.n.Select(n => S(n.Position)).Distinct().Count() > 1);
        foreach (var g in casos.GroupBy(t => $"{t.i.ItemType} [{t.i.ItemFile}] nodos en {string.Join(" ", t.n.Take(4).Select(n => (nodosEn.TryGetValue(n.Uid, out var l) ? string.Join("+", l) : "NINGUNO") + (n is Node ? $"(pos {S(n.Position)})" : "(sin resolver)")))}").OrderByDescending(g => g.Count()).Take(14)) Console.WriteLine($"  {g.Count()} x {g.Key}");
    }
}
