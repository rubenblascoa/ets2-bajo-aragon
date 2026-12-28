using System.Globalization;
using System.Numerics;
using TruckLib.ScsMap;

// Todo lo que hay alrededor de un punto: sirve para ver si algo cierra el paso
static class Alrededor
{
    public static void Ver(string mbd, string x, string z, string radio)
    {
        var map = Map.Open(mbd); var c = CultureInfo.InvariantCulture;
        var q = new Vector2(float.Parse(x, c), float.Parse(z, c)); float r = float.Parse(radio, c);
        foreach (var g in map.Nodes.Values.Where(n => Vector2.Distance(new(n.Position.X, n.Position.Z), q) < r).SelectMany(n => new[] { n.ForwardItem, n.BackwardItem }).Where(i => i is MapItem).Distinct().GroupBy(i => i.GetType().Name))
            Console.WriteLine($"{g.Key} {g.Count()}: " + string.Join(" | ", g.Take(14).Select(i => i switch
            {
                Model m => $"{m.Name} {m.Node.Position:0} col={m.Collision}",
                Prefab p => $"{p.Model}/{p.Variant} {p.Nodes[0].Position:0} ui={p.ShowInUiMap}",
                Road o => $"{o.RoadType} {o.Node.Position:0}->{o.ForwardNode.Position:0} ui={o.ShowInUiMap} pared={o.Boundary}",
                Trigger t => string.Join("+", t.Actions.Select(a => a.Name)),
                TrafficArea t => t.Rule.ToString(),
                _ => ((MapItem)i).Uid.ToString("x")
            })));
    }
}
