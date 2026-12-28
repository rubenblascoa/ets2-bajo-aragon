using TruckLib.ScsMap;

// Prefabs que SCS usa para pasar de un tipo de carretera a otro
static class Transicion
{
    public static void Ver(string mbd, string a, string b)
    {
        var map = Map.Open(mbd);
        string Tipo(Prefab p, INode n) => ((n.ForwardItem as Road) ?? (n.BackwardItem as Road))?.RoadType.ToString() ?? "-";
        var l = map.MapItems.Values.OfType<Prefab>().Select(p => (p, t: p.Nodes.Select(n => Tipo(p, n)).ToList())).Where(x => x.t.Contains(a) && x.t.Contains(b)).ToList();
        foreach (var g in l.GroupBy(x => $"{x.p.Model}/{x.p.Variant} [{string.Join(",", x.t)}]").OrderByDescending(g => g.Count()).Take(12))
            Console.WriteLine($"{g.Count()} x {g.Key} ej. {g.First().p.Uid:x} {g.First().p.Nodes[0].Position}");
        var dir = map.MapItems.Values.OfType<Road>().Count(r => r.RoadType == a && r.ForwardNode.ForwardItem is Road s && s.RoadType == b || r.RoadType == b && r.ForwardNode.ForwardItem is Road s2 && s2.RoadType == a);
        Console.WriteLine($"uniones directas sin prefab: {dir}");
    }
}
