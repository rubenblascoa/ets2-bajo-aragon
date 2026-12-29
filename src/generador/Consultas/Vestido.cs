using TruckLib.ScsMap;
// Como viste SCS un tipo de carretera: suelo, ruido, vegetacion lateral y detalle. Uso: ba11 vestido <juego> <tipo> <sector>...
static class Vestido
{
    public static void Ver(string juegoDir, string tipo, string[] sectores)
    {
        using var juego = new Juego(juegoDir); var dir = Directory.CreateTempSubdirectory("ba11v").FullName; foreach (var s in sectores) juego.Sector(s, dir);
        var m = Insercion.Abrir(dir, sectores); var R = m.MapItems.Values.OfType<Road>().Where(r => r.RoadType.ToString() == tipo).ToList(); var L = R.SelectMany(r => new[] { r.Right, r.Left }).ToList();
        void G(string t, IEnumerable<string> x) { Console.WriteLine($"-- {t}"); foreach (var g in x.GroupBy(a => a).OrderByDescending(g => g.Count()).Take(18)) Console.WriteLine($"{g.Count(),5} {g.Key}"); }
        Console.WriteLine($"{R.Count} carreteras {tipo}");
        G("suelo", L.SelectMany(l => l.Terrain.QuadData.BrushMaterials.Select(b => b.Name.ToString())));
        G("materiales por lado", L.Select(l => l.Terrain.QuadData.BrushMaterials.Count.ToString())); G("ruido", L.Select(l => l.Terrain.Noise.ToString())); G("ancho", L.Select(l => l.Terrain.Size.ToString("F0")));
        G("perfil", L.Select(l => $"{l.Terrain.Profile} {l.Terrain.Coefficient:F1}")); G("aspecto", L.Select(l => l.Look.ToString())); G("bordes", L.Select(l => $"{l.LeftEdge}/{l.RightEdge}"));
        G("vegetacion", L.SelectMany(l => l.Vegetation.Where(v => v.Name.Value != 0).Select(v => v.Name.ToString()))); G("densidad y distancias", L.SelectMany(l => l.Vegetation.Where(v => v.Name.Value != 0).Select(v => $"dens {v.Density:F0} de {v.From} a {v.To}")));
        G("modelos laterales", L.SelectMany(l => l.Models.Where(v => v.Name.Value != 0).Select(v => $"{v.Name} cada {v.Distance:F0} a {v.Offset:F1}")));
    }
}
