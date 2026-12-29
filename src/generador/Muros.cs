using System.Numerics;
using TruckLib.ScsMap;
// El juego levanta un muro invisible en el borde de cada terreno y de cada carretera que tenga Boundary. Si ese muro atraviesa otra calzada, el camion se queda clavado.
static class Muros
{
    const float MediaCalzada = 6.25f, Holgura = 5;      // ibe14 y margen para el ancho de un trailer
    record Tramo(Vector3 A, Vector3 B, MapItem De);

    // Terrenos con muro y carreteras cuyo muro corta otra calzada o el paso por una pieza
    public static List<MapItem> Estorban(IEnumerable<MapItem> nuestros)
    {
        var L = nuestros.ToList(); var ejes = new List<Tramo>();
        foreach (var r in L.OfType<Road>()) ejes.Add(new(r.Node.Position, r.ForwardNode.Position, r));
        foreach (var p in L.OfType<Prefab>()) { var c = p.Nodes.Aggregate(Vector3.Zero, (s, n) => s + n.Position) / p.Nodes.Count; foreach (var n in p.Nodes) ejes.Add(new(c, n.Position, p)); }
        var malos = L.OfType<Terrain>().Where(t => t.Boundary).Cast<MapItem>().ToList();
        foreach (var r in L.OfType<Road>().Where(r => r.Boundary))
        {
            Vector3 a = r.Node.Position, b = r.ForwardNode.Position; float lejos = MediaCalzada + MathF.Max(r.Right.Terrain.Size, r.Left.Terrain.Size);
            var cerca = ejes.Where(e => e.De != r && Vector3.Distance((e.A + e.B) / 2, (a + b) / 2) < 120).ToList(); bool corta = false;
            for (int k = 0; k <= 8 && !corta; k++)
            {
                var (p, d) = Curva(a, b, r.Node.Rotation, r.ForwardNode.Rotation, k / 8f); var n = Vector3.Normalize(new Vector3(-d.Z, 0, d.X));
                foreach (var s in new[] { 1, -1 }) { var q = p + n * s * lejos; corta |= cerca.Any(e => Lejos(q, e.A, e.B) < MediaCalzada + Holgura); }
            }
            if (corta) malos.Add(r);
        }
        return malos;
    }
    // La misma curva de Hermite que dibuja el juego entre los dos nodos
    static (Vector3 p, Vector3 d) Curva(Vector3 a, Vector3 b, Quaternion ra, Quaternion rb, float t)
    {
        float l = Vector3.Distance(a, b); Vector3 ta = Vector3.Transform(-Vector3.UnitZ, ra) * l, tb = Vector3.Transform(-Vector3.UnitZ, rb) * l; float t2 = t * t, t3 = t2 * t;
        return ((2 * t3 - 3 * t2 + 1) * a + (t3 - 2 * t2 + t) * ta + (-2 * t3 + 3 * t2) * b + (t3 - t2) * tb, (6 * t2 - 6 * t) * a + (3 * t2 - 4 * t + 1) * ta + (-6 * t2 + 6 * t) * b + (3 * t2 - 2 * t) * tb);
    }
    static float Lejos(Vector3 q, Vector3 a, Vector3 b) { Vector2 Q = new(q.X, q.Z), A = new(a.X, a.Z), D = new Vector2(b.X, b.Z) - A; return Vector2.Distance(Q, A + D * Math.Clamp(Vector2.Dot(Q - A, D) / MathF.Max(D.LengthSquared(), .01f), 0, 1)); }
}
