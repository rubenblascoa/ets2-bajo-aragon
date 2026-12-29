using System.Reflection;
using TruckLib.ScsMap;
// Elementos de rotulo del mapa (nombres de carretera, aparcamientos): tipo, imagen y marcas en crudo. Uso: ba11 rotulos <juego> <sector>...
static class Rotulos
{
    static readonly PropertyInfo Kdop = typeof(MapItem).GetProperty("Kdop", BindingFlags.NonPublic | BindingFlags.Instance);
    const BindingFlags T = BindingFlags.NonPublic | BindingFlags.Public | BindingFlags.Instance;
    static FieldInfo CampoMarcas(object k) => k.GetType().GetField("Flags", T);
    // el FlagField de TruckLib guarda los 32 bits en su unico campo uint
    public static uint Marcas(MapItem o) { var k = Kdop.GetValue(o); var f = CampoMarcas(k).GetValue(k); return (uint)f.GetType().GetFields(T).First(c => c.FieldType == typeof(uint)).GetValue(f); }

    public static void Poner(MapOverlay o, uint marcas)
    {
        var k = Kdop.GetValue(o); var c = CampoMarcas(k); var f = c.GetValue(k); f.GetType().GetFields(T).First(x => x.FieldType == typeof(uint)).SetValue(f, marcas); c.SetValue(k, f);
        if (Marcas(o) != marcas) throw new InvalidOperationException("no se han podido poner las marcas del rotulo");
    }

    public static void Ver(string juegoDir, string[] sectores)
    {
        using var juego = new Juego(juegoDir); var dir = Directory.CreateTempSubdirectory("ba11r").FullName; foreach (var s in sectores) juego.Sector(s, dir);
        foreach (var g in Insercion.Abrir(dir, sectores).MapItems.Values.OfType<MapOverlay>().GroupBy(Marcas).OrderByDescending(g => g.Count()))
            Console.WriteLine($"{g.Count(),4} marcas {g.Key:x8} tipo {g.First().Type}: {string.Join(" ", g.Select(o => o.Look.ToString()).Distinct().Take(8))}");
    }
}
