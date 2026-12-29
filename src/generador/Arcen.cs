using System.Numerics;
using System.Text.Json;
using TruckLib.ScsMap;

// Lo que hace que una carretera parezca una nacional: linea central segun la curva, lineas de borde, arcen, quitamiedos e hitos de arista.
// Modelos vistos en el juego con BA11_SIN=muestra: quitamiedos dlc_ibe_3 a 5,5 m (como SCS) e hitos ibe_143.
static class Arcen
{
    const float Borde = 4.55f, RadioContinua = 260, RadioBionda = 170, Desnivel = 1.3f;
    static Vector3 Dir(INode n) => Vector3.Transform(-Vector3.UnitZ, n.Rotation);
    static Vector3 Derecha(Vector3 d) => Vector3.Normalize(new(-d.Z, 0, d.X));
    // angulo con signo entre los dos extremos: positivo, curva a la derecha
    static float Giro(Road r) { Vector3 a = Dir(r.Node), b = Dir(r.ForwardNode); return MathF.Atan2(a.X * b.Z - a.Z * b.X, a.X * b.X + a.Z * b.Z); }

    public static void Poner(Map m, IEnumerable<(string via, string de, string a, List<Road> trozos)> vias, JsonElement enlaces, Func<string, string, bool> urbano, Func<string, string, bool> farolas)
    {
        int lineas = 0, biondas = 0, continuas = 0;
        foreach (var (v, e) in vias.Zip(enlaces.EnumerateArray()))
        {
            if (v.de != e.GetProperty("de").GetString() || v.a != e.GetProperty("a").GetString()) throw new InvalidDataException("los tramos no van en el mismo orden");
            var R = v.trozos; int n = R.Count; bool nacional = v.via.StartsWith("N-"), calle = urbano(v.de, v.a) || !(nacional || v.via.StartsWith("A-") || v.via.StartsWith("TE-"));
            var T = e.GetProperty("trozos").EnumerateArray().ToList(); var g = R.Select(Giro).ToArray(); var radio = R.Select((r, i) => r.Length / MathF.Max(MathF.Abs(g[i]), 1e-4f)).ToArray();
            // centro: continua en curva y junto a los cruces, preaviso antes, discontinua en recta
            var cont = Enumerable.Range(0, n).Select(i => radio[i] < RadioContinua || n > 3 && (i == 0 || i == n - 1)).ToArray();
            for (int i = 0; i < n && !calle; i++) { R[i].Right.Variant = cont[i] ? "single" : i > 0 && cont[i - 1] || i < n - 1 && cont[i + 1] ? "warn" : "broken"; if (cont[i]) continuas++; }
            if (farolas(v.de, v.a)) for (int i = 0; i < n; i++) if (!T[i].GetProperty("aire").GetBoolean())
                foreach (var l in new[] { R[i].Right, R[i].Left }) { l.Models[0].Name = "ibe_0u004"; l.Models[0].Distance = 28; l.Models[0].Offset = 7.6f; l.Models[0].Shift = l == R[i].Left; }      // farolas alternadas, como las pone SCS
            if (calle) continue;
            if (nacional && Zona.Sin("arcen15")) foreach (var r in R) r.Right.LeftEdge = r.Right.RightEdge = "ibe_sh_asp";      // se funde con la hierba: Ruben lo vio como pasto en la carretera
            foreach (int lado in new[] { 1, -1 })
            {
                Curve c = null;
                foreach (var r in R)
                {   // misma curva que la carretera, desplazada: mismos rumbos en los nodos
                    Vector3 P(INode q) => q.Position + Derecha(Dir(q)) * Borde * lado + Vector3.UnitY * .015f;
                    c = c == null ? Curve.Add(m, P(r.Node), P(r.ForwardNode), "ibe_14013") : c.Append(P(r.ForwardNode));
                    c.CenterPartVariation = "single"; c.Look = "default"; c.ViewDistance = 300; c.RandomSeed = 1; lineas++;
                    foreach (var (nodo, de) in new[] { (c.Node, r.Node), (c.ForwardNode, r.ForwardNode) }) { nodo.FreeRotation = true; nodo.Rotation = de.Rotation; }
                }
                var cae = T.Select((t, i) => !t.GetProperty("aire").GetBoolean() && (Cae(t.GetProperty(lado > 0 ? "der" : "izq")) || radio[i] < RadioBionda && g[i] * lado < 0)).ToArray();
                for (int i = 1; i < n - 1; i++) if (!cae[i] && cae[i - 1] && cae[i + 1]) cae[i] = true;                        // sin huecos de un solo trozo
                for (int i = 0; i < n; i++)
                {
                    var l = lado > 0 ? R[i].Right : R[i].Left; if (T[i].GetProperty("aire").GetBoolean()) continue;
                    bool bionda = cae[i] && i > 0 && i < n - 1 && (cae[i - 1] || cae[i + 1]);
                    if (bionda) { l.Railings.Models[0].Model = "dlc_ibe_3"; l.Railings.Models[0].Offset = 5.5f; biondas++; }
                    else if (nacional) { l.Models[0].Name = "ibe_143"; l.Models[0].Distance = 20; l.Models[0].Offset = 6.6f; }
                }
            }
        }
        Console.WriteLine($"arcenes: {lineas} lineas de borde, {biondas} quitamiedos, {continuas} trozos con continua");
    }

    // el terreno a 11 m del borde queda bastante por debajo del que toca la calzada
    static bool Cae(JsonElement v) => v.EnumerateArray().Any(c => c[0][1].GetSingle() - c[4][1].GetSingle() > Desnivel);
}
