using TruckLib.ScsMap;
// Carteles con texto que usa SCS en unos sectores: plantilla, tableros y atributos cambiados. Uso: ba11 carteles <juego> <filtro> <sector>...
static class Carteles
{
    public static void Ver(string juegoDir, string filtro, string[] sectores)
    {
        using var juego = new Juego(juegoDir); var dir = Directory.CreateTempSubdirectory("ba11c").FullName; foreach (var s in sectores) juego.Sector(s, dir);
        var L = Insercion.Abrir(dir, sectores).MapItems.Values.OfType<TruckLib.ScsMap.Sign>().Where(s => !string.IsNullOrEmpty(s.SignTemplate)).ToList();
        Console.WriteLine($"{L.Count} con plantilla"); foreach (var g in L.GroupBy(s => $"{s.Model} {s.SignTemplate}").OrderByDescending(g => g.Count()).Take(40)) Console.WriteLine($"{g.Count(),4} {g.Key}");
        foreach (var s in L.Where(s => $"{s.Model} {s.SignTemplate}".Contains(filtro)).Take(12))
        {
            Console.WriteLine($"== {s.Model} look {s.Look} variante {s.Variant} plantilla {s.SignTemplate} {s.Node.Position:F0} tableros {string.Join(" | ", s.SignBoards.Select(b => $"{b.Road}/{b.City1}/{b.City2}"))}");
            foreach (var o in s.SignOverrides) Console.WriteLine($"   id {o.Id} area {o.AreaName}: {string.Join(", ", o.Attributes.Select(a => $"{a.Index}={a.GetType().GetProperty("Value").GetValue(a)} ({a.GetType().Name})"))}");
        }
    }
}
