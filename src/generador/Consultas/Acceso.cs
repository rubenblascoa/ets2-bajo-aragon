using TruckLib.ScsMap;

// Camino mas corto por carreteras y prefabs desde una carretera hasta la primera que sale en el mapa del jugador
static class Acceso
{
    public static void Ver(string mbd, string uid)
    {
        var map = Map.Open(mbd); var ini = map.MapItems[Convert.ToUInt64(uid, 16)];
        static IEnumerable<INode> Nodos(MapItem i) => i switch { Road r => [r.Node, r.ForwardNode], Prefab p => p.Nodes, _ => [] };
        static string T(MapItem i) => i switch
        {
            Road r => $"Road {r.RoadType} {r.Node.Position:F0}->{r.ForwardNode.Position:F0} ui={r.ShowInUiMap} trafico={r.AiVehicles} izq={r.Left.Variant}/{r.Left.Look} der={r.Right.Variant}/{r.Right.Look}",
            Prefab p => $"Prefab {p.Model}/{p.Variant} {p.Nodes[0].Position:F0} ui={p.ShowInUiMap}", _ => "" };
        var ant = new Dictionary<ulong, MapItem> { [ini.Uid] = null }; var cola = new Queue<MapItem>([ini]); int vistos = 0; MapItem fin = null;
        while (cola.Count > 0)
        {
            var x = cola.Dequeue(); vistos++;
            if (x is Road { ShowInUiMap: true }) { fin = x; break; }
            foreach (var n in Nodos(x)) foreach (var o in new[] { n.ForwardItem, n.BackwardItem })
                if (o is Road or Prefab && o is MapItem y && ant.TryAdd(y.Uid, x)) cola.Enqueue(y);
        }
        Console.WriteLine(fin == null ? $"sin salida al mapa del jugador; {vistos} elementos aislados" : $"encontrada tras {vistos}");
        for (var x = fin; x != null; x = ant[x.Uid]) Console.WriteLine($"  {x.Uid:x} " + T(x));
        if (fin == null) foreach (var k in ant.Keys.Take(60)) Console.WriteLine("  " + T(map.MapItems[k]));
    }
}
