using System.Numerics;
using System.Text.Json;
using TruckLib.ScsMap;

// Todo lo que tiene SCS en unos sectores, en JSON, para que los scripts de la red y del relieve no lo pisen.
// Uso: ba11 volcar <juego> <salida.json> <sector>...
static class Volcar
{
    public static void Ver(string carpetaJuego, string salida, string[] sectores)
    {
        using var juego = new Juego(carpetaJuego); var dir = Directory.CreateTempSubdirectory("ba11w").FullName;
        foreach (var s in sectores) juego.Sector(s, dir);
        var m = Insercion.Abrir(dir, sectores);
        float[] V(Vector3 v) => [v.X, v.Y, v.Z];
        var l = m.MapItems.Values.Select(i => new
        {
            tipo = i.ItemType.ToString(), nombre = Validador.Nombre(i), uid = i.Uid.ToString("x"),
            nodos = Validador.Nodos(i).Where(n => n is Node).Select(n => V(n.Position)).ToArray(),
            ancho = i switch { Road r => [r.Left.Terrain.Size, r.Right.Terrain.Size], Terrain t => [t.Left.Terrain.Size, t.Right.Terrain.Size], _ => Array.Empty<float>() },
            curva = i is Road c ? Enumerable.Range(0, (int)(c.Length / 8) + 2).Select(k => V(c.InterpolateCurve(k / (float)((int)(c.Length / 8) + 1)).Position)).ToArray() : [],     // la curva real, no la recta entre nodos
            escala = i is Model mo ? V(mo.Scale) : []
        }).ToList();
        File.WriteAllText(salida, JsonSerializer.Serialize(l));
        Console.WriteLine($"{l.Count} elementos: " + string.Join(", ", l.GroupBy(x => x.tipo).OrderByDescending(g => g.Count()).Select(g => $"{g.Key} {g.Count()}")));
    }
}
