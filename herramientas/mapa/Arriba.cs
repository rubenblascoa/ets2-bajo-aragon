using TruckLib.ScsMap;
// De donde se viene: sigue hacia atras una carretera, y lista las entradas de cada prefab
static class Arriba
{
    public static void Ver(string mbd, string uid, string pasos)
    {
        var map = Map.Open(mbd); var x = map.MapItems[Convert.ToUInt64(uid, 16)];
        for (int i = 0; i < int.Parse(pasos) && x != null; i++)
        {
            if (x is Road r) { Console.WriteLine($"Road {r.Uid:x} {r.RoadType} {r.Node.Position:F1} giro {r.Node.Rotation} -> {r.ForwardNode.Position:F1} ui={r.ShowInUiMap} largo {r.Length:F0}"); x = r.Node.BackwardItem as MapItem; }
            else if (x is Prefab p)
            {
                Console.WriteLine($"Prefab {p.Model}/{p.Variant} ui={p.ShowInUiMap}: " + string.Join(" | ", p.Nodes.Select(n => $"{n.Position:F0} {(n.BackwardItem as Road)?.RoadType}->{(n.ForwardItem as Road)?.RoadType}")));
                x = p.Nodes.Select(n => n.BackwardItem).OfType<Road>().OrderByDescending(q => q.Length).FirstOrDefault();
            }
        }
    }
}
