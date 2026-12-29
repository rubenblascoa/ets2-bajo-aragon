using TruckLib.ScsMap;
// Con que ajustes usa SCS sus carreteras invisibles. Uso: ba11 invisibles <carpeta del mapa> <tipo,tipo> <sector>...
static class Invisibles
{
    public static void Ver(string dir, string tipos, string[] sectores)
    {
        var T = tipos.Split(','); foreach (var g in Insercion.Abrir(dir, sectores).MapItems.Values.OfType<Road>().Where(r => T.Contains(r.RoadType.ToString()))
            .GroupBy(r => $"{r.RoadType} der {r.Right.Look}/{r.Right.Variant}/{r.Right.LeftEdge}/{r.Right.RightEdge} izq {r.Left.Look}/{r.Left.Variant} terr {r.Right.Terrain.Size}/{r.Left.Terrain.Size} mat {r.Material} borde {r.Boundary} col {r.Collision} mapa {r.ShowInUiMap} gps {r.GpsAvoid} ia {r.AiVehicles} res {r.Resolution} vista {r.ViewDistance}").OrderByDescending(g => g.Count()).Take(12)) Console.WriteLine($"{g.Count(),4} {g.Key}");
    }
}
