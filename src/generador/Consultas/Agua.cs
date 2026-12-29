using TruckLib.ScsMap;
// Como hace SCS el agua: terrenos con material de agua, tamaño, paso y vista. Uso: ba11 agua <juego> <sector>...
static class Agua
{
    static readonly HashSet<string> Mat = ["7", "7_str", "8", "88", "93", "164", "165", "166", "167", "182", "188", "dlc_balt_47"];
    public static void Ver(string juegoDir, string[] sectores)
    {
        using var juego = new Juego(juegoDir); var dir = Directory.CreateTempSubdirectory("ba11a").FullName; foreach (var s in sectores) juego.Sector(s, dir);
        var L = Insercion.Abrir(dir, sectores).MapItems.Values.OfType<Terrain>().Where(t => t.Right.Terrain.QuadData.BrushMaterials.Concat(t.Left.Terrain.QuadData.BrushMaterials).Any(b => Mat.Contains(b.Name.ToString()))).ToList();
        foreach (var g in L.GroupBy(t => $"{string.Join("+", t.Right.Terrain.QuadData.BrushMaterials.Select(b => b.Name))} paso {t.StepSize} reflejo {t.WaterReflection} colision {t.Collision} borde {t.Boundary} adapt {t.AdaptiveTessellation} sombra {t.TerrainShadows} detalle {t.Right.DetailVegetation}").OrderByDescending(g => g.Count()).Take(14))
        { var t = g.First(); Console.WriteLine($"{g.Count(),4} {g.Key} | ej. ancho {t.Right.Terrain.Size}/{t.Left.Terrain.Size} largo {t.Length:F0} vista {t.ViewDistance} ruido {t.Right.Terrain.Noise} en {t.Node.Position}"); }
        Console.WriteLine($"{L.Count} terrenos con agua");
    }
}
