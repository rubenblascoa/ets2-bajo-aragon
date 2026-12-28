using TruckLib.ScsMap;

// Como coloca SCS una pieza: nodos, giros y carreteras vecinas con su aspecto
static class Pieza
{
    public static void Ver(string mbd, string modelo)
    {
        foreach (var p in Map.Open(mbd).MapItems.Values.OfType<Prefab>().Where(p => p.Model == modelo))
        {
            Console.WriteLine($"{p.Uid:x} variante {p.Variant} aspecto {p.Look} origen {p.Origin}");
            for (int i = 0; i < p.Nodes.Count; i++)
            {
                var n = p.Nodes[i]; var r = (n.BackwardItem as Road) ?? (n.ForwardItem as Road);
                Console.WriteLine($"  nodo {i} {n.Position} giro {n.Rotation} pieza={(n.ForwardItem == p ? "delante" : "detras")} | {r?.RoadType} izq {r?.Left.Look}/{r?.Left.Variant}/{r?.Left.LeftEdge}/{r?.Left.RightEdge} der {r?.Right.Look}/{r?.Right.Variant}/{r?.Right.LeftEdge}/{r?.Right.RightEdge} la pieza va al {(r?.ForwardNode == n ? "final" : "principio")}");
            }
        }
    }
}
