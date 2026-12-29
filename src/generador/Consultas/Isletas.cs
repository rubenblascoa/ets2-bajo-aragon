using System.Numerics;
using TruckLib.ScsMap;
// Que pone SCS dentro de sus rotondas pequenas. Uso: ba11 isletas <juego> <pieza,pieza> <radio> <sector>...
static class Isletas
{
    public static void Ver(string juegoDir, string piezas, float radio, string[] sectores)
    {
        using var juego = new Juego(juegoDir); var dir = Directory.CreateTempSubdirectory("ba11i").FullName; foreach (var s in sectores) juego.Sector(s, dir);
        var m = Insercion.Abrir(dir, sectores);
        foreach (var p in m.MapItems.Values.OfType<Prefab>().Where(p => piezas.Split(',').Contains(p.Model.ToString())))
        {
            Vector3 c = p.Nodes.Count == 4 ? p.Nodes.Aggregate(Vector3.Zero, (a, n) => a + n.Position) / 4 : (p.Nodes.SelectMany((a, i) => p.Nodes.Skip(i + 1).Select(b => (a, b))).MaxBy(t => Vector3.Distance(t.a.Position, t.b.Position)) is var t2 ? (t2.a.Position + t2.b.Position) / 2 : default);
            Console.WriteLine($"{p.Model} {p.Look}/{p.Variant} partes [{string.Join(",", p.AdditionalParts)}] ({c.X:F0},{c.Z:F0})");
            foreach (var g in m.MapItems.Values.Where(i => i is not (Road or Prefab)).SelectMany(i => Validador.Nodos(i).Take(1).Select(n => (i, d: Vector3.Distance(n.Position, c)))).Where(t => t.d < radio).OrderBy(t => t.d).Take(12))
                Console.WriteLine($"   {g.d:F1} m {g.i.ItemType} {g.i switch { Model o => $"{o.Name}/{o.Look}/{o.Variant}", Sign o => o.Model.ToString(), Curve o => o.Model.ToString(), Buildings o => o.Name.ToString(), _ => "" }}");
        }
    }
}
