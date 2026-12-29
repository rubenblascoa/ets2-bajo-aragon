using TruckLib.ScsMap;

// Materiales de terreno y curvas (puentes, barandillas) mas usados por SCS en unos sectores
static class Suelos
{
    public static void Ver(string carpetaJuego, string[] sectores)
    {
        using var juego = new Juego(carpetaJuego); var dir = Directory.CreateTempSubdirectory("ba11w").FullName;
        foreach (var s in sectores) juego.Sector(s, dir);
        var m = Insercion.Abrir(dir, sectores);
        IEnumerable<string> Mat(IEnumerable<RoadTerrain> t) => t.SelectMany(x => x.QuadData.BrushMaterials.Take(1)).Select(x => x.Name.ToString());
        void Di(string q, IEnumerable<string> l) => Console.WriteLine(q + ": " + string.Join(" ", l.GroupBy(x => x).OrderByDescending(g => g.Count()).Take(25).Select(g => $"{g.Key}={g.Count()}")));
        Di("terreno", Mat(m.MapItems.Values.OfType<Terrain>().SelectMany(t => new[] { t.Left.Terrain, t.Right.Terrain })));
        Di("carretera", Mat(m.MapItems.Values.OfType<Road>().Where(r => r.RoadType == "ibe14").SelectMany(t => new[] { t.Left.Terrain, t.Right.Terrain })));
        Di("vistas", m.MapItems.Values.OfType<Terrain>().Select(t => t.ViewDistance.ToString()));
        Di("veg", m.MapItems.Values.OfType<Road>().Where(r => r.RoadType == "ibe14").SelectMany(r => r.Right.Vegetation).Select(v => $"{v.Name}/{v.Density}/{v.From}-{v.To}"));
        Di("carreteras ibe14", m.MapItems.Values.OfType<Road>().Where(r => r.RoadType == "ibe14").Select(r => $"{r.Right.Look}/{r.Right.Variant}/{r.Right.LeftEdge}/{r.Right.RightEdge}/{r.Resolution}/{r.Right.Terrain.Size}/{r.Material}"));
        Di("curvas", m.MapItems.Values.OfType<Curve>().Select(c => c.Model.ToString()));
    }
}
