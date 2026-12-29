using System.Globalization;
using TruckLib.Models.Ppd;

// Fichero, nodos (sitio y rumbo) y puntos utiles de una lista de prefabs
static class Geometria
{
    public static void Ver(string carpetaJuego, string lista)
    {
        CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
        using var juego = new Juego(carpetaJuego);
        foreach (var m in lista.Split(','))
        {
            if (!juego.Unidades.TryGetValue("prefab_model prefab." + m, out var b)) { Console.WriteLine($"{m}: NO EXISTE en base + Iberia"); continue; }
            var ruta = Juego.Campo(b, "prefab_desc"); var fs = juego.Con(ruta);
            if (fs == null) { Console.WriteLine($"{m}: {ruta} no esta"); continue; }
            var d = PrefabDescriptor.Open(ruta, fs);
            Console.WriteLine($"{m} {ruta} semaforos {d.Semaphores.Count} puntos {string.Join(" ", d.SpawnPoints.GroupBy(s => s.Type).Select(g => $"{g.Key}x{g.Count()}"))}");
            foreach (var n in d.Nodes) Console.WriteLine($"    ({n.Position.X:F1},{n.Position.Y:F1},{n.Position.Z:F1}) dir ({n.Direction.X:F2},{n.Direction.Z:F2})");
        }
    }
}
