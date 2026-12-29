using TruckLib.ScsMap;
// Como mezcla SCS dos suelos en un cuadro, que lado lleva la acera, a que distancia van las farolas y que terrenos llevan vegetacion. Uso: ba11 mezcla <juego> <tipo> <sector>...
static class Mezcla
{
    public static void Ver(string juegoDir, string tipo, string[] sectores)
    {
        using var juego = new Juego(juegoDir); var dir = Directory.CreateTempSubdirectory("ba11z").FullName; foreach (var s in sectores) juego.Sector(s, dir);
        foreach (var r in new[] { "ibe_shoulder_15", "ibe_sidewalk_15", "ibe_sh_asphalt_15", "ibe_curb_15", "ibe_shoulder_damaged", "ibe_shoulder_dirt_15" })
        {
            var ruta = $"/road_template/ibe/{r}.pmd"; if (juego.Con(ruta) is not { } fs) { Console.WriteLine($"{r}: no esta"); continue; }
            var mo = TruckLib.Models.Model.Open(ruta, fs); var v = mo.Parts.SelectMany(p => p.Pieces).SelectMany(p => p.Vertices).Select(q => q.Position).ToList();
            Console.WriteLine($"{r}: x {v.Min(q => q.X):F2} a {v.Max(q => q.X):F2}, y {v.Min(q => q.Y):F2} a {v.Max(q => q.Y):F2}, z {v.Min(q => q.Z):F2} a {v.Max(q => q.Z):F2}; aspectos {string.Join(",", mo.Looks.Select(l => l.Name))}; variantes {string.Join(",", mo.Variants.Select(l => l.Name))}");
        }
        var m = Insercion.Abrir(dir, sectores); void G(string t, IEnumerable<string> x, int n = 14) { Console.WriteLine($"-- {t}"); foreach (var g in x.GroupBy(a => a).OrderByDescending(g => g.Count()).Take(n)) Console.WriteLine($"{g.Count(),6} {g.Key}"); }
        var R = m.MapItems.Values.OfType<Road>().Where(r => r.RoadType.ToString() == tipo).ToList();
        var lados = R.SelectMany(r => new[] { (r.Right, "der"), (r.Left, "izq") }).ToList();
        G("aceras", lados.Where(l => $"{l.Item1.LeftEdge}{l.Item1.RightEdge}".Contains("_sw_")).Select(l => $"{l.Item2}: LeftEdge {l.Item1.LeftEdge} RightEdge {l.Item1.RightEdge}"));
        G("suelo junto a acera", lados.Where(l => $"{l.Item1.LeftEdge}{l.Item1.RightEdge}".Contains("_sw_")).SelectMany(l => l.Item1.Terrain.QuadData.BrushMaterials.Select(b => b.Name.ToString())));
        var Q = lados.SelectMany(l => l.Item1.Terrain.QuadData.Quads.Select(q => (q, n: l.Item1.Terrain.QuadData.BrushMaterials.Count))).Where(q => q.n > 1).ToList();
        G("opacidad", Q.Select(q => $"{(int)q.q.Opacity} {(q.q.MainMaterial == q.q.BlendMaterial ? "mismo" : "mezcla")}"), 40);
        G("franja de vegetacion", lados.SelectMany(l => l.Item1.Vegetation.Where(v => v.Name.Value != 0).Select(v => $"{v.Name} dens {v.Density:F0} de {v.From:F0} a {v.To:F0} alta {v.HighPolyDistance} escala {v.Scale}")), 24);
        var T = m.MapItems.Values.OfType<Terrain>().ToList(); var tl = T.SelectMany(t => new[] { t.Right, t.Left }).ToList();
        G("suelos de Terrain", tl.SelectMany(l => l.Terrain.QuadData.BrushMaterials.Select(b => b.Name.ToString())), 30); G("vegetacion de Terrain", tl.SelectMany(l => l.Vegetation.Where(v => v.Name.Value != 0).Select(v => $"{v.Name} dens {v.Density:F0} de {v.From:F0} a {v.To:F0}")), 30);
        G("ruido de Terrain", tl.Select(l => $"{l.Terrain.Noise} {l.Terrain.Transition} detalle {l.DetailVegetation}"));
        var F = m.MapItems.Values.OfType<TruckLib.ScsMap.Sign>().Where(s => s.Model.ToString().StartsWith("ibe_0u00")).ToList();
        G("farolas", F.Select(f => { var r = R.MinBy(q => System.Numerics.Vector3.Distance((q.Node.Position + q.ForwardNode.Position) / 2, f.Node.Position)); float d = Enumerable.Range(0, 21).Min(i => System.Numerics.Vector3.Distance(System.Numerics.Vector3.Lerp(r.Node.Position, r.ForwardNode.Position, i / 20f), f.Node.Position)); return $"{f.Model} a {(d > 15 ? ">15" : $"{d:F0}")}"; }), 24);
        G("curvas", m.MapItems.Values.OfType<Curve>().Select(c => c.Model.ToString()), 40);
    }
}
