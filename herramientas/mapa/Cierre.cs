using System.Globalization;
using System.Numerics;
using TruckLib.ScsMap;

// Objetos con choque que caen sobre la calzada de una cadena de puntos (x z x z ...), a menos de "ancho" metros del eje
static class Cierre
{
    public static void Ver(string mbd, string ancho, string[] v)
    {
        var c = CultureInfo.InvariantCulture; float r = float.Parse(ancho, c);
        var q = Enumerable.Range(0, v.Length / 2).Select(i => new Vector2(float.Parse(v[2 * i], c), float.Parse(v[2 * i + 1], c))).ToList();
        float Dist(Vector2 p) => Enumerable.Range(0, q.Count - 1).Min(i => { var d = q[i + 1] - q[i]; var t = Math.Clamp(Vector2.Dot(p - q[i], d) / d.LengthSquared(), 0, 1); return Vector2.Distance(p, q[i] + d * t); });
        float Seg(Vector2 a, Vector2 b) => Enumerable.Range(0, 21).Min(i => Dist(Vector2.Lerp(a, b, i / 20f)));
        static Vector2 P(INode n) => new(n.Position.X, n.Position.Z);
        var map = Map.Open(mbd);
        foreach (var i in map.MapItems.Values)
        {
            var (d, t) = i switch
            {
                Model m => (Dist(P(m.Node)), $"{m.Name}/{m.Variant} {m.Node.Position:F0} choque={m.Collision}"),
                Curve k => (Seg(P(k.Node), P(k.ForwardNode)), $"{k.Model} {k.Node.Position:F0}->{k.ForwardNode.Position:F0} choque={k.Collision}"),
                Buildings b => (Seg(P(b.Node), P(b.ForwardNode)), $"{b.Name} {b.Node.Position:F0}->{b.ForwardNode.Position:F0} choque={b.Collision}"),
                Trigger g => (g.Nodes.Min(n => Dist(P(n))), "acciones " + string.Join("+", g.Actions.Select(a => a.Name))),
                Compound or CutPlane or TrafficArea => (i is Compound o ? Dist(P(o.Node)) : ((dynamic)i).Nodes is IEnumerable<INode> ns ? ns.Min(n => Dist(P(n))) : 9e9f, i is TrafficArea a ? a.Rule.ToString() : ""),
                _ => (9e9f, "")
            };
            if (d < r) Console.WriteLine($"{i.GetType().Name} {i.Uid:x} a {d:F1} m: {t}");
        }
    }
}
