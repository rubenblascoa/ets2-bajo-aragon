using TruckLib.ScsMap;
// Modelos de esquina de cada boca de las piezas, tal como las pone SCS. Uso: ba11 esquinas <juego> <pieza,pieza> <sector>...
static class Esquinas
{
    public static void Ver(string juegoDir, string piezas, string[] sectores)
    {
        using var juego = new Juego(juegoDir); var dir = Directory.CreateTempSubdirectory("ba11q").FullName; foreach (var s in sectores) juego.Sector(s, dir);
        foreach (var g in Insercion.Abrir(dir, sectores).MapItems.Values.OfType<Prefab>().Where(p => piezas.Split(',').Contains(p.Model.ToString())).GroupBy(p => $"{p.Model} origen {p.Origin} aspecto {p.Look}/{p.Variant}: " + string.Join(" ", p.PrefabNodes.Take(p.Nodes.Count).Select(n => $"{n.Model}/{n.Look}/{n.Variant}"))).OrderBy(g => g.Key)) Console.WriteLine($"{g.Count()} x {g.Key}");
    }
}
