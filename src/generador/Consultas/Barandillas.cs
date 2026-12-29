using TruckLib.ScsMap;
// Que barandillas pone SCS en cada tipo de carretera y a que separacion. Uso: ba11 barandillas <juego> <sector>...
static class Barandillas
{
    public static void Ver(string juegoDir, string[] sectores)
    {
        using var juego = new Juego(juegoDir); var dir = Directory.CreateTempSubdirectory("ba11b").FullName; foreach (var s in sectores) juego.Sector(s, dir);
        var m = Insercion.Abrir(dir, sectores);
        foreach (var g in m.MapItems.Values.OfType<Road>().SelectMany(r => new[] { r.Right, r.Left }.SelectMany(l => l.Railings.Models.Select((q, k) => (q, k)).Where(x => x.q.Model.Value != 0)
                     .Select(x => $"{r.RoadType} hueco {x.k} {x.q.Model} separacion {x.q.Offset:F2} invertida {l.Railings.InvertRailing} doble {l.Railings.DoubleSided} centro {l.Railings.CenterPartOnly}")))
                 .GroupBy(x => x).OrderByDescending(g => g.Count())) Console.WriteLine($"{g.Count(),4} {g.Key}");
    }
}
