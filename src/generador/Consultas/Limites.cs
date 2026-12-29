using System.Numerics; using System.Text.Json;
using TruckLib.ScsMap;
// Compara el limite real de cada carretera con el que aplica el mapa YA GENERADO y con la ultima senal que ve el conductor.
// Lee los sectores del mod, no los datos con los que se hicieron. Uso: ba11 limites <mod> <relieve.json> <velocidades.json> [informe.csv]
static class Limites
{
    public static int Comparar(string mod, string relieve, string velocidades, string informe)
    {
        var dir = Path.Combine(mod, "map", "europe"); var m = Insercion.Abrir(dir, Generador.Sectores);
        var areas = m.MapItems.Values.OfType<TrafficArea>().Where(a => a.Rule.ToString().StartsWith("limit_")).Select(a => (v: int.Parse(a.Rule.ToString()[6..]), p: a.Nodes.Select(n => new Vector2(n.Position.X, n.Position.Z)).ToArray())).ToList();
        var placas = new Dictionary<string, int> { ["ibe_49"] = 30, ["ibe_51"] = 40, ["ibe_105"] = 50, ["ibe_52"] = 60, ["ibe_50"] = 70, ["ibe_106"] = 80, ["ibe_108"] = 90 };
        var senales = m.MapItems.Values.OfType<Sign>().Where(s => placas.ContainsKey(s.Model.ToString())).Select(s => (v: placas[s.Model.ToString()], p: new Vector2(s.Node.Position.X, s.Node.Position.Z), d: Vector3.Transform(-Vector3.UnitZ, s.Node.Rotation))).ToList();
        var enl = JsonDocument.Parse(File.ReadAllText(relieve)).RootElement.GetProperty("enlaces").EnumerateArray().ToList();
        int n = 0, mal = 0, malSenal = 0; var L = new List<string> { "via;de;a;carretera;sentido;real;juego;senal;x;z" };
        foreach (var g in JsonDocument.Parse(File.ReadAllText(velocidades)).RootElement.GetProperty("tramos").EnumerateArray().GroupBy(t => (via: t.GetProperty("via").GetString(), de: t.GetProperty("de").GetString(), a: t.GetProperty("a").GetString())))
        {
            var P = enl.Single(e => e.GetProperty("via").GetString() == g.Key.via && e.GetProperty("de").GetString() == g.Key.de && e.GetProperty("a").GetString() == g.Key.a).GetProperty("nodos").EnumerateArray().Select(p => new Vector2(p[0].GetSingle(), p[2].GetSingle())).ToList();
            foreach (var ida in new[] { true, false })
            {
                int? senal = null; int previo = g.Key.de == "zaragoza" && ida ? 0 : -1;
                foreach (var i in ida ? Enumerable.Range(0, P.Count - 1) : Enumerable.Range(0, P.Count - 1).Reverse())
                {
                    Vector2 a = ida ? P[i] : P[i + 1], b = ida ? P[i + 1] : P[i], d = Vector2.Normalize(b - a), q = (a + b) / 2 + new Vector2(-d.Y, d.X) * 1.9f;      // centro del carril derecho
                    int real = 0; foreach (var t in g) { var s = t.GetProperty("sentido").GetString(); if (i >= t.GetProperty("i0").GetInt32() && i < t.GetProperty("i1").GetInt32() && (s == "ambos" || s == (ida ? "ida" : "vuelta"))) real = t.GetProperty("real").GetInt32(); }
                    var dentro = areas.Where(x => Dentro(x.p, q)).Select(x => x.v).ToList(); int juego = dentro.Count > 0 ? dentro.Min() : 90;
                    // senales de este tramo, a la derecha y mirando a quien circula
                    foreach (var s in senales) { var r = s.p - a; float l = Vector2.Dot(r, d), t = Vector2.Dot(r, new(-d.Y, d.X)); if (l > -4 && l < Vector2.Distance(a, b) - 4 && t > 4 && t < 9 && Vector2.Dot(new(s.d.X, s.d.Z), d) > .8f) senal = s.v; }
                    n++; if (real != juego) mal++; if (senal is { } z ? z != real : previo >= 0 && previo != real) { malSenal++; if (senal == null) Console.WriteLine($"  cambia a {real} sin senal: {g.Key.via} {g.Key.de}-{g.Key.a} carretera {i}"); } previo = real;
                    L.Add($"{g.Key.via};{g.Key.de};{g.Key.a};{i};{(ida ? "ida" : "vuelta")};{real};{juego};{senal};{q.X:F0};{q.Y:F0}");
                }
            }
        }
        if (informe != null) File.WriteAllLines(informe, L);
        foreach (var l in L.Skip(1).Select(l => l.Split(';')).Where(c => c[5] != c[6] || c[7] != "" && c[7] != c[5]).Take(25)) Console.WriteLine("  " + string.Join(" ", c0(l)));
        Console.WriteLine($"limites: {n} carreteras y sentidos; distintos del juego {mal}; distintos de la senal {malSenal}");
        return mal + malSenal;
        static IEnumerable<string> c0(string[] c) => [c[0], c[1], c[2], "carretera " + c[3], c[4], "real " + c[5], "juego " + c[6], "senal " + c[7]];
    }
    static bool Dentro(Vector2[] p, Vector2 q) { bool r = false; for (int i = 0, j = p.Length - 1; i < p.Length; j = i++) if (p[i].Y > q.Y != p[j].Y > q.Y && q.X < (p[j].X - p[i].X) * (q.Y - p[i].Y) / (p[j].Y - p[i].Y) + p[i].X) r = !r; return r; }
}
