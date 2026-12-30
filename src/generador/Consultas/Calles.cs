using System.Numerics;
using TruckLib.ScsMap;
// Que pone SCS en las calles de cada ciudad y cuanto: objetos por km de calle. Uso: ba11 calles <carpeta de sectores> [ciudad]   (sin ciudad, compara todas; con ella, el detalle)
static class Calles
{
    public static void Ver(string dir, string ciudad)
    {
        var sec = Directory.GetFiles(dir, "sec*.base").Select(f => Path.GetFileNameWithoutExtension(f)).ToArray();
        var res = new List<(string c, float km, Dictionary<string, int> n, List<(string t, float d)> l)>();
        // por bloques de sectores vecinos: abrir todos a la vez no cabe en memoria
        foreach (var g in sec.Chunk(24))
        {
            var it = Insercion.Abrir(dir, g).MapItems.Values.ToList();
            foreach (var a in it.OfType<CityArea>().GroupBy(a => a.Name.ToString()).Where(a => ciudad == null || a.Key == ciudad))
            {
                bool Dentro(Vector3 q) => a.Any(z => q.X > z.Node.Position.X && q.X < z.Node.Position.X + z.Width && q.Z > z.Node.Position.Z && q.Z < z.Node.Position.Z + z.Height || Math.Abs(q.X - z.Node.Position.X) < z.Width / 2 && Math.Abs(q.Z - z.Node.Position.Z) < z.Height / 2);
                var rs = it.OfType<Road>().Where(r => Dentro(r.Node.Position)).ToList(); if (rs.Count == 0) continue;
                var eje = rs.SelectMany(r => { var p = r.Node.Position; var q = r.ForwardNode.Position; int k = Math.Max(1, (int)((q - p).Length() / 5)); return Enumerable.Range(0, k + 1).Select(i => Vector3.Lerp(p, q, i / (float)k)); }).ToLookup(p => ((int)MathF.Floor(p.X / 40), (int)MathF.Floor(p.Z / 40)));
                float D(Vector3 p) { int x = (int)MathF.Floor(p.X / 40), z = (int)MathF.Floor(p.Z / 40); float m = 99; for (int i = -1; i < 2; i++) for (int j = -1; j < 2; j++) foreach (var q in eje[(x + i, z + j)]) m = Math.Min(m, new Vector2(p.X - q.X, p.Z - q.Z).Length()); return m; }
                var L = new List<(string, float)>();
                foreach (var i in it) switch (i)
                {
                    case Model m when Dentro(m.Node.Position): L.Add(("M " + m.Name, D(m.Node.Position))); break;
                    case Sign s when Dentro(s.Node.Position): L.Add(("S " + s.Model, D(s.Node.Position))); break;
                    case Curve c when Dentro(c.Node.Position): L.Add(("C " + c.Model, D(c.Node.Position))); break;
                    case Buildings b when Dentro(b.Node.Position): L.Add(("B " + b.Name, D(b.Node.Position))); break;
                    case Mover v when Dentro(v.Nodes[0].Position): L.Add(("V " + v.Model, D(v.Nodes[0].Position))); break;
                    case Compound c when Dentro(c.Node.Position): foreach (var m in c.MapItems.Values.OfType<Model>()) L.Add(("M " + m.Name, D(m.Node.Position))); foreach (var m in c.MapItems.Values.OfType<Curve>()) L.Add(("C " + m.Model, D(m.Node.Position))); break;
                }
                res.Add((a.Key, rs.Sum(r => r.Length) / 1000, L.GroupBy(x => x.Item1[..1]).ToDictionary(x => x.Key, x => x.Count(y => y.Item2 < 40)), L));
            }
        }
        if (ciudad == null) { foreach (var r in res.OrderByDescending(r => r.n.Values.Sum() / r.km).Take(30)) Console.WriteLine($"{r.c,-14} {r.km:F1} km  {r.n.Values.Sum() / r.km:F0}/km  {string.Join(" ", r.n.OrderBy(x => x.Key).Select(x => $"{x.Key}{x.Value / r.km:F0}"))}  modelos distintos {r.l.Select(x => x.t).Distinct().Count()}"); return; }
        var T = res.SelectMany(r => r.l).ToList(); var km = res.Sum(r => r.km);
        Console.WriteLine($"{ciudad}: {km:F1} km de calle, {T.Count} objetos");
        foreach (var g in T.Where(x => x.d < 40).GroupBy(x => x.t).OrderByDescending(g => g.Count()).Take(160)) { var o = g.Select(x => x.d).Order().ToList(); Console.WriteLine($"{g.Key} {g.Count()} ({g.Count() / km:F1}/km) a {o[o.Count / 10]:F0}-{o[o.Count * 9 / 10]:F0} m"); }
    }
}
