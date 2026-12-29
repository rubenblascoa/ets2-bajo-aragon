using TruckLib.Models;
// Despiece de un modelo del juego: aspectos, materiales, variantes, piezas, vertices y colisiones. Sirve de patron para los modelos propios.
// Uso: ba11 despiece <juego> <ruta.pmd>...
static class Despiece
{
    static string Texto(Juego j, string r) { var fs = j.Con(r); return fs == null ? null : System.Text.Encoding.Latin1.GetString(fs.Extract(r)[0]); }
    public static void Ver(string juegoDir, string[] rutas)
    {
        using var j = new Juego(juegoDir); var vistos = new HashSet<string>();
        foreach (var r in rutas)
        {
            var m = Model.Open(r, j.Con(r)); var dir = r[..r.LastIndexOf('/')];
            Console.WriteLine($"## {r} caja {m.BoundingBox.Start} {m.BoundingBox.End} huesos {m.Skeleton.Count}; variantes {string.Join(" | ", m.Variants.Select(v => v.Name + ":" + string.Join(",", v.Attributes.Select(a => $"{a.Tag}={a.Value}"))))}");
            foreach (var e in new[] { ".pmc", ".pma", ".ppd" }) if (j.Existe(r[..^4] + e)) Console.WriteLine($"  tiene {e} ({j.Con(r[..^4] + e).Extract(r[..^4] + e)[0].Length} bytes)");
            foreach (var p in m.Parts) foreach (var z in p.Pieces)
                { var v = z.Vertices[0]; Console.WriteLine($"  parte {p.Name} (loc {p.Locators.Count}) pieza mat {z.Material} v{z.Vertices.Count} t{z.Triangles.Count} tan {z.UseTangents} sec {z.UseSecondaryColor} uv {z.UseTextureCoordinates} ancho {z.TextureCoordinateWidth} mascara {z.TextureCoordinateMask:x} huesos {z.UseBoneIndexes} color {v.Color} uvs {string.Join(" ", v.TextureCoordinates ?? [])}"); }
            foreach (var l in m.Looks)
            {
                Console.WriteLine($"  aspecto {l.Name}: {string.Join(" ", l.Materials)}");
                foreach (var x in l.Materials)
                {
                    var q = x.StartsWith('/') ? x : dir + "/" + x; if (!q.EndsWith(".mat")) q += ".mat"; if (!vistos.Add(q)) continue;
                    var t = Texto(j, q); Console.WriteLine($"--- {q}\n{t ?? "no esta"}");
                    if (t != null) foreach (System.Text.RegularExpressions.Match k in System.Text.RegularExpressions.Regex.Matches(t, "\"([^\"]+\\.tobj)\""))
                    { var w = k.Groups[1].Value; w = w.StartsWith('/') ? w : q[..q.LastIndexOf('/')] + "/" + w; if (!vistos.Add(w)) continue; var fs = j.Con(w); if (fs == null) { Console.WriteLine($"   {w}: no esta"); continue; } try { var o = Tobj.Load(fs.Extract(w)[0]); Console.WriteLine($"   {w}: {o.Type} {string.Join(",", o.TexturePaths)} {o.AddrU} {o.AddrV} mip {o.MipFilter} comp {o.Compress} color {o.ColorSpace} bias {o.Bias}"); } catch (Exception e) { Console.WriteLine($"   {w}: {e.Message}"); } }
                }
            }
        }
    }
}
