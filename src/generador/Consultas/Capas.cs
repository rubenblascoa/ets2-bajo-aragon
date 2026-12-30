using System.Numerics;
using TruckLib.Models;
// Como reparte un modelo sus capas de textura: juegos de coordenadas, mascara, tangentes, colores y su relacion con los metros. Uso: ba11 capas <juego> <ruta.pmd>...
static class Capas
{
    public static void Ver(string juegoDir, string[] rutas)
    {
        using var j = new Juego(juegoDir);
        foreach (var r in rutas)
        {
            var m = Model.Open(r, j.Con(r)); if (Environment.GetEnvironmentVariable("BA11_SACAR") is { Length: > 0 } d)      // el original y el mismo, guardado por TruckLib: para comparar el formato
            { var n = Path.GetFileNameWithoutExtension(r); foreach (var x in new[] { ".pmd", ".pmg" }) File.WriteAllBytes(Path.Combine(d, n + "_scs" + x), j.Con(r[..^4] + x).Extract(r[..^4] + x)[0]); m.Save(d, n); continue; }
            var M = m.Looks[0].Materials; Console.WriteLine($"== {r}");
            foreach (var p in m.Parts.SelectMany(x => x.Pieces))
            {
                var v = p.Vertices; int k = v[0].TextureCoordinates?.Count ?? 0; var c = v.Select(x => x.Color).ToList();
                Console.WriteLine($"-- {M[(int)p.Material]}: {v.Count} vertices, {p.Triangles.Count} caras; uv {k}, ancho {p.TextureCoordinateWidth}, mascara {p.TextureCoordinateMask:x}, tangentes {v[0].Tangent}; {string.Join(" ", c.GroupBy(x => x).OrderByDescending(g => g.Count()).Take(4).Select(g => $"{g.Key.R},{g.Key.G},{g.Key.B},{g.Key.A}x{g.Count()}"))}");
                for (int q = 0; q < k; q++)
                {   // metros por unidad de textura: longitud 3D entre longitud en uv, por cara
                    var e = p.Triangles.SelectMany(t => new[] { (v[t.A], v[t.B]), (v[t.B], v[t.C]) }).Select(x => (a: (x.Item2.Position - x.Item1.Position).Length(), b: (x.Item2.TextureCoordinates[q] - x.Item1.TextureCoordinates[q]).Length())).Where(x => x.a > .3f && x.b > 1e-5f).Select(x => x.a / x.b).Order().ToList();
                    var U = v.Select(x => x.TextureCoordinates[q]); Console.WriteLine($"     capa {q}: u {U.Min(x => x.X):F2}..{U.Max(x => x.X):F2} v {U.Min(x => x.Y):F2}..{U.Max(x => x.Y):F2}; metros por vuelta {(e.Count > 0 ? $"{e[e.Count / 10]:F2} {e[e.Count / 2]:F2} {e[e.Count * 9 / 10]:F2}" : "-")}");
                }
                foreach (var t in p.Triangles.Take(1)) foreach (var x in new[] { v[t.A], v[t.B], v[t.C] }) Console.WriteLine($"     {x.Position:F2} n {x.Normal:F1} t {x.Tangent:F1} uv {string.Join(" ", (x.TextureCoordinates ?? []).Select(w => w.ToString("F2")))}");
            }
        }
    }
}
