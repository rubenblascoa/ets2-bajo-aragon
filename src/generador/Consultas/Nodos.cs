using System.Numerics;
using TruckLib.ScsMap;
// Todo lo que hay en un mapa generado a menos de R metros de un punto, por distancia. Uso: ba11 nodos <carpeta map/europe> <x> <z> <R> <sector>...
static class CercaNodos
{
    public static void Ver(string dir, float x, float z, float R, string[] sectores)
    {
        var m = Insercion.Abrir(dir, sectores); var c = new Vector2(x, z);
        float D(INode n) => Vector2.Distance(new(n.Position.X, n.Position.Z), c);
        foreach (var (d, i, n) in m.Nodes.Values.SelectMany(n => new[] { n.ForwardItem, n.BackwardItem }.OfType<MapItem>().Select(i => (D(n), i, n))).Where(t => t.Item1 < R).OrderBy(t => t.Item1))
        {
            var q = i switch { Sign s => $"{s.Model} {s.SignTemplate}", Model o => $"{o.Name} {o.Variant}", Prefab p => $"{p.Model}", Curve k => $"{k.Model}", _ => "" };
            Console.WriteLine(FormattableString.Invariant($"{d:F1};{i.GetType().Name};{q};{n.Position.X:F1};{n.Position.Y:F1};{n.Position.Z:F1};{i.Uid:x}"));
        }
    }
}
