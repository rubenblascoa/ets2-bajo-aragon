using System.Numerics;
using TruckLib.ScsMap;

// Que esquina de una pieza toca a que boca y a que lado, y con que borde de carretera la combina SCS. Uso: ba11 remates <carpeta> <pieza,pieza> <sector>...
static class Remates
{
    public static void Ver(string dir, string piezas, string[] sectores)
    {
        var P = Insercion.Abrir(dir, sectores).MapItems.Values.OfType<Prefab>().Where(p => piezas.Split(',').Contains(p.Model.ToString())).ToList();
        foreach (var g in P.GroupBy(p => p.Model.ToString()))
        {
            var pares = new Dictionary<(int esq, int boca, string lado), (int si, int no)>(); var combi = new Dictionary<string, int>();
            foreach (var p in g)
            {
                int N = p.Nodes.Count; if (p.PrefabNodes.Select(c => c.Variant.ToString().StartsWith("sw")).Distinct().Count() < 2) continue;      // solo las que mezclan acera y arcen
                for (int i = 0; i < N; i++)
                {
                    var n = p.Nodes[i]; if (new[] { n.ForwardItem, n.BackwardItem }.OfType<Road>().FirstOrDefault() is not { } r) continue;
                    bool sale = r.Node == n;                                                            // la carretera empieza en la pieza
                    var (der, izq) = sale ? (r.Right.RightEdge, r.Left.RightEdge) : (r.Left.RightEdge, r.Right.RightEdge);       // vistos al alejarse de la pieza
                    int boca = (i + p.Origin) % N;                                                      // numero de boca de la definicion
                    foreach (var (borde, lado) in new[] { (der, "der"), (izq, "izq") })
                        for (int k = 0; k < p.PrefabNodes.Count(); k++)
                        {
                            if (borde.ToString() == "") continue; var c = p.PrefabNodes[k]; bool a = c.Variant.ToString().StartsWith("sw"), b = borde.ToString().Contains("_sw_"); if (c.Model.ToString() == "") continue;
                            var q = pares.GetValueOrDefault((k, boca, lado)); if (a == b) q.si++; else q.no++; pares[(k, boca, lado)] = q;
                            if (a || b) { var t = $"{k}<{boca}{lado}> {c.Model}/{c.Variant} con {borde}"; combi[t] = combi.GetValueOrDefault(t) + 1; }
                        }
                }
            }
            Console.WriteLine($"## {g.Key}: {g.Count()} piezas");
            foreach (var e in pares.GroupBy(x => x.Key.esq).OrderBy(x => x.Key)) Console.WriteLine($"  esquina {e.Key}: " + string.Join("  ", e.OrderByDescending(x => x.Value.si / (double)(x.Value.si + x.Value.no)).Take(5).Select(x => $"boca {x.Key.boca} {x.Key.lado} {x.Value.si}/{x.Value.si + x.Value.no}")));
            var buenas = pares.GroupBy(x => x.Key.esq).SelectMany(e => e.OrderByDescending(x => x.Value.si / (double)(x.Value.si + x.Value.no)).Take(2).Select(x => $"{x.Key.esq}<{x.Key.boca}{x.Key.lado}>")).ToHashSet();
            foreach (var (t, n) in combi.Where(x => buenas.Contains(x.Key.Split(' ')[0])).OrderByDescending(x => x.Value).Take(14)) Console.WriteLine($"     {n} x {t}");
        }
    }
}
