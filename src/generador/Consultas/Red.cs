using System.Globalization;
using System.Numerics;
using TruckLib.ScsMap;

// Exporta a CSV la red de carreteras del juego dentro de un rectangulo: tipo,x1,z1,x2,z2,uid
static class Red
{
    public static void Exportar(string mbd, string csv, float x0, float x1, float z0, float z1)
    {
        var map = Map.Open(mbd);
        bool En(Vector3 p) => p.X > x0 && p.X < x1 && p.Z > z0 && p.Z < z1;
        var c = CultureInfo.InvariantCulture;
        var filas = map.MapItems.Values.OfType<Road>().Where(r => En(r.Node.Position))
            .Select(r => string.Join(",", r.RoadType, r.Node.Position.X.ToString("0.0", c), r.Node.Position.Z.ToString("0.0", c), r.ForwardNode.Position.X.ToString("0.0", c), r.ForwardNode.Position.Z.ToString("0.0", c), r.ShowInUiMap, r.Uid.ToString("x16")))
            .Concat(map.MapItems.Values.OfType<Prefab>().Where(p => En(p.Nodes[0].Position)).Select(p => string.Join(",", "prefab:" + p.Model, p.Nodes[0].Position.X.ToString("0.0", c), p.Nodes[0].Position.Z.ToString("0.0", c), p.Nodes[^1].Position.X.ToString("0.0", c), p.Nodes[^1].Position.Z.ToString("0.0", c), "", p.Uid.ToString("x16"))));
        File.WriteAllLines(csv, filas);
        Console.WriteLine(File.ReadLines(csv).Count() + " filas");
    }
}
