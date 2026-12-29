using TruckLib.ScsMap;
// Nodos repetidos en dos ficheros: que cambia entre las dos copias. Uso: ba11 dobles <juego|carpeta> <sector>...
static class Dobles
{
    public static void Ver(string dir, string[] sectores)
    {
        if (File.Exists(Path.Combine(dir, "base.scs"))) { using var juego = new Juego(dir); dir = Directory.CreateTempSubdirectory("ba11d").FullName; foreach (var s in sectores) juego.Sector(s, dir); }
        var m = Insercion.Abrir(dir, sectores); var t = new Dictionary<ulong, List<(string f, byte[] b)>>();
        foreach (var s in sectores) foreach (var e in new[] { ".base", ".aux" }) foreach (var b in Insercion.NodosCrudos(File.ReadAllBytes(Path.Combine(dir, s + e)))) { var u = BitConverter.ToUInt64(b); if (!t.TryGetValue(u, out var l)) t[u] = l = []; l.Add((s[3..] + e, b)); }
        foreach (var s in sectores) Console.WriteLine($"{s} limites {string.Join(" ", Insercion.Limites(File.ReadAllBytes(Path.Combine(dir, s + ".desc"))))}");
        var ff = Insercion.FueraDeLimites(dir, sectores); Console.WriteLine($"nodos fuera de los limites: {ff.Count} {string.Join(", ", ff.Take(12).Select(x => $"{x.sector} {x.metros:F1} m"))}");
        string It(ulong u) => u == 0 ? "0" : m.MapItems.TryGetValue(u, out var i) ? i.ItemType.ToString() : "?";
        foreach (var (u, l) in t.Where(x => x.Value.Count > 1))
        {
            int z = BitConverter.ToInt32(l[0].b, 16) / 256, x = BitConverter.ToInt32(l[0].b, 8) / 256;
            Console.WriteLine($"{u:x} ({x},{z}) " + string.Join("  ||  ", l.Select(q => $"{q.f} ant={It(BitConverter.ToUInt64(q.b, 36))} sig={It(BitConverter.ToUInt64(q.b, 44))} marcas={BitConverter.ToUInt32(q.b, 52):x}")) + (l[0].b.AsSpan(0, 36).SequenceEqual(l[1].b.AsSpan(0, 36)) ? "" : "  POSICION O GIRO DISTINTOS"));
        }
    }
}
