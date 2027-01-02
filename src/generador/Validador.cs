using System.Collections;
using System.Numerics;
using System.Reflection;
using System.Text.RegularExpressions;
using TruckLib.ScsMap;
using TruckLib.Sii;

// Revisa el mod montado antes de empaquetarlo. Solo juzga lo que hemos anadido: lo de SCS se da por bueno.
sealed class Validador
{
    public readonly List<string> Errores = [], Avisos = [];

    static readonly MethodInfo NodosDe = typeof(MapItem).GetMethod("GetItemNodes", BindingFlags.NonPublic | BindingFlags.Instance);
    public static IEnumerable<INode> Nodos(MapItem i) => ((IEnumerable<INode>)NodosDe.Invoke(i, null)).Where(n => n != null);

    public static string Nombre(MapItem i) => i switch
    {
        Road r => r.RoadType.ToString(), Prefab p => p.Model.ToString(), Model m => m.Name.ToString(), Buildings b => b.Name.ToString(),
        Curve k => k.Model.ToString(), CityArea c => c.Name.ToString(), Company e => e.CompanyName.ToString(), TrafficArea t => t.Rule.ToString(), Sign s => s.Model.ToString(),
        Trigger t => string.Join("+", t.Actions.Select(a => a.Name)), Ferry f => f.Port.ToString(), _ => ""
    };

    static string Donde(MapItem i) => Nodos(i).FirstOrDefault() is { } n ? $"en ({n.Position.X:F0}, {n.Position.Y:F0}, {n.Position.Z:F0})" : "sin posicion";
    static bool Vacio(IMapObject o) => o == null || o.Uid == 0;

    // La ciudad lleva sus propios prefijos, siempre con el fichero en una carpeta ba11 (decision 028)
    string carpeta = "";
    string EnDisco(string ruta) => Path.Combine(carpeta, ruta.TrimStart('/').Replace('/', Path.DirectorySeparatorChar));
    bool Propio(string ruta) => ruta.Contains("/ba11/") && File.Exists(EnDisco(ruta));
    static readonly Regex DeCiudad = new(@"^(model_def model\.(alc|als|ml[esgtv]|sil)_|prefab_model prefab\.(alx|mlx)_|sign_model sign\.(ch|cm|cs)_)\w+$");

    // 1. Nodos sueltos y referencias rotas
    public void Enlaces(Map mod, IReadOnlySet<ulong> nodosScs, IReadOnlySet<ulong> elementosScs)
    {
        foreach (var n in mod.Nodes.Values.Where(n => !nodosScs.Contains(n.Uid)))
        {
            if (Vacio(n.ForwardItem) && Vacio(n.BackwardItem)) Errores.Add($"nodo suelto {n.Uid:x} en ({n.Position.X:F0}, {n.Position.Z:F0})");
            foreach (var o in new[] { n.ForwardItem, n.BackwardItem })
                if (!Vacio(o) && !mod.MapItems.ContainsKey(o.Uid)) Errores.Add($"referencia rota: el nodo {n.Uid:x} apunta al elemento {o.Uid:x}, que no existe");
        }
        foreach (var i in mod.MapItems.Values.Where(i => !elementosScs.Contains(i.Uid)))
        {
            var l = Nodos(i).ToList();
            if (l.Count == 0) Errores.Add($"{i.GetType().Name} {i.Uid:x} no tiene nodos");
            foreach (var n in l)
                if (!mod.Nodes.ContainsKey(n.Uid)) Errores.Add($"referencia rota: {i.GetType().Name} {i.Uid:x} usa el nodo {n.Uid:x}, que no existe");
                else if (n.ForwardItem?.Uid != i.Uid && n.BackwardItem?.Uid != i.Uid) Errores.Add($"{i.GetType().Name} {i.Uid:x} usa el nodo {n.Uid:x}, pero el nodo no lo reconoce");
        }
        // Extremos de carretera: si dos casi se tocan, falta unirlos; si no, solo se avisa
        var fines = mod.MapItems.Values.OfType<Road>().Where(r => r.Node is Node && r.ForwardNode is Node)
            .SelectMany(r => new[] { (r, n: r.Node, libre: Vacio(r.Node.BackwardItem)), (r, n: r.ForwardNode, libre: Vacio(r.ForwardNode.ForwardItem)) }).Where(t => t.libre).ToList();
        foreach (var (r, n, _) in fines.Where(t => !elementosScs.Contains(t.r.Uid)))
        {
            var cerca = fines.Where(o => o.n.Uid != n.Uid).Select(o => Vector3.Distance(o.n.Position, n.Position)).DefaultIfEmpty(1e9f).Min();
            if (cerca < 5) Errores.Add($"carreteras sin unir a {cerca:F2} m {Donde(r)}");
            else Avisos.Add($"final de carretera en ({n.Position.X:F0}, {n.Position.Z:F0})");
        }
    }

    // 2. Objetos duplicados: mismo tipo y nombre con todos los nodos a menos de 5 cm
    public void Duplicados(Map mod, IReadOnlySet<ulong> elementosScs)
    {
        static string C(Vector3 v, float d) => $"{MathF.Floor(v.X * 10 + d)},{MathF.Floor(v.Y * 10 + d)},{MathF.Floor(v.Z * 10 + d)}";
        var hechos = new HashSet<(ulong, ulong)>();
        foreach (var d in new[] { 0f, .5f })            // dos rejillas de 10 cm: no se escapan los que caen en un borde
            foreach (var g in mod.MapItems.Values.Select(i => (i, n: Nodos(i).ToList())).Where(t => t.n.Count > 0 && t.n.All(n => n is Node))
                .GroupBy(t => $"{t.i.ItemType}/{Nombre(t.i)}/{string.Join("/", t.n.Select(n => C(n.Position, d)))}").Where(g => g.Count() > 1))
            {
                var l = g.Select(t => t.i).OrderBy(i => i.Uid).ToList();
                if (l.Any(i => !elementosScs.Contains(i.Uid)) && hechos.Add((l[0].Uid, l[1].Uid))) Errores.Add($"duplicado: {l.Count} x {l[0].GetType().Name} {Nombre(l[0])} {Donde(l[0])}");
            }
    }

    // 3. Tokens: que la definicion exista y que su modelo este en el juego base o en Iberia
    readonly Dictionary<string, (HashSet<string> looks, HashSet<string> variantes)> pmd = [];
    public void Tokens(Map mod, IReadOnlySet<ulong> elementosScs, Juego juego, IReadOnlyDictionary<string, string> propias)
    {
        string Def(string clase, string nombre, MapItem i)
        {
            var k = $"{clase} {nombre}";
            if (juego.Unidades.TryGetValue(k, out var b) || propias.TryGetValue(k, out b)) return b;
            Errores.Add($"token inexistente: {k} ({i.GetType().Name} {Donde(i)})"); return null;
        }
        void Aspecto(string ruta, string look, string variante, MapItem i)
        {
            if (ruta == null) return;
            if (!pmd.TryGetValue(ruta, out var v))
            {
                var fs = juego.Con(ruta); var propio = fs == null && Propio(ruta);
                if (fs == null && !propio) { Errores.Add($"modelo que falta en el juego base e Iberia: {ruta} ({Nombre(i)} {Donde(i)}){(juego.EnOtroDlc(ruta) is { } d ? $"; es de {d}" : "")}"); pmd[ruta] = (null, null); return; }
                var m = propio ? TruckLib.Models.Model.Open(EnDisco(ruta)) : TruckLib.Models.Model.Open(ruta, fs);
                HashSet<string> Nombres(IEnumerable l) => l.Cast<object>().Select(o => o.GetType().GetProperty("Name")?.GetValue(o)?.ToString() ?? o.ToString()).ToHashSet();
                pmd[ruta] = v = (Nombres(m.Looks), Nombres(m.Variants));
            }
            if (v.looks == null) return;
            if (look is { Length: > 0 } && !v.looks.Contains(look)) Errores.Add($"aspecto inexistente: {look} en {ruta} {Donde(i)}");
            if (variante is { Length: > 0 } && !v.variantes.Contains(variante)) Errores.Add($"variante inexistente: {variante} en {ruta} {Donde(i)}");
        }
        foreach (var i in mod.MapItems.Values.Where(i => !elementosScs.Contains(i.Uid)).SelectMany(i => i is Compound k ? k.MapItems.Values.Prepend(i) : [i]))
            switch (i)
            {
                case Road r:
                    if (Def("road_look", "road." + r.RoadType, i) is { } b)
                        foreach (var (lado, campo) in new[] { (r.Right, "template_right"), (r.Left, "template_left") })
                        {
                            Aspecto(Juego.Campo(b, campo), lado.Look.ToString(), null, i);
                            foreach (var q in lado.Railings.Models.Where(q => q.Model.Value != 0)) Def("railing_model", "railing." + q.Model, i);
                            foreach (var q in lado.Terrain.QuadData.BrushMaterials) Def("material_def", "terrain_mat." + q.Name, i);
                            foreach (var e in new[] { lado.LeftEdge.ToString(), lado.RightEdge.ToString() }.Where(e => e != "").Distinct()) Def("road_edge", "road_edge." + e, i);
                        }
                    break;
                case Prefab p:
                    if (Def("prefab_model", "prefab." + p.Model, i) is { } pb)
                    {
                        Aspecto(Juego.Campo(pb, "model_desc"), p.Look.ToString(), p.Variant.ToString(), i);
                        if (Juego.Campo(pb, "prefab_desc") is { } pd && !juego.Existe(pd) && !Propio(pd)) Errores.Add($"falta {pd}");
                    }
                    break;
                case Model m: if (Def("model_def", "model." + m.Name, i) is { } mb) Aspecto(Juego.Campo(mb, "model_desc"), m.Look.ToString(), m.Variant.ToString(), i); break;
                case CityArea c: Def("city_data", "city." + c.Name, i); break;
                case Trigger t: foreach (var a in t.Actions) Def("trigger_action", "trig_action." + a.Name, i); break;
                case Curve k: if (Def("curve_model", "curve." + k.Model, i) is { } kb) Aspecto(Juego.Campo(kb, "model_desc"), k.Look.ToString(), null, i); break;
                case Buildings e: Def("building_scheme", "bld_scheme." + e.Name, i); break;
                case Terrain t: foreach (var lado in new[] { t.Left, t.Right }) foreach (var q in lado.Terrain.QuadData.BrushMaterials) Def("material_def", "terrain_mat." + q.Name, i); break;
                case Company c:
                    if (!juego.Unidades.ContainsKey("company_permanent company.permanent." + c.CompanyName)) Errores.Add($"empresa inexistente: {c.CompanyName}");
                    if (!propias.ContainsKey("city_data city." + c.CityName)) Errores.Add($"la empresa {c.CompanyName} apunta a una ciudad que no es nuestra: {c.CityName}");
                    if (c.SpawnPoints.Count == 0) Errores.Add($"la empresa {c.CompanyName} no tiene puntos de carga");
                    break;
                case Sign s: Def("sign_model", "sign." + s.Model, i); break;
                case TrafficArea a: Def("traffic_rule_data", "traffic_rule." + a.Rule, i); break;
                case Compound: break;                                  // los de la ciudad: sus piezas se miran abajo
                case Service or FuelPump or Garage: break;
                case MapOverlay o:
                    if (o.Type != OverlayType.RoadName) Errores.Add($"rotulo del mapa de tipo no previsto: {o.Type} {Donde(o)}");
                    else if (!propias.TryGetValue("overlay_def .overlay", out var nombres) || !nombres.Contains($"\"{o.Look}\"")) Errores.Add($"rotulo del mapa sin declarar: {o.Look} {Donde(o)}");
                    break;
                case MapArea a:
                    if (a.Nodes.Count < 3) Errores.Add($"mancha del mapa con {a.Nodes.Count} puntos {Donde(a)}");
                    if (a.Color >= Zona.ColoresScs && (!propias.ContainsKey("map_data .map.data") || a.Color >= Zona.ColoresScs + System.Text.RegularExpressions.Regex.Matches(propias["map_data .map.data"], @"map_area_color_name\[\]: ""ba11_").Count)) Errores.Add($"mancha del mapa con un color sin declarar: {a.Color} {Donde(a)}");
                    break;
                default: Avisos.Add($"tipo sin comprobacion de tokens: {i.GetType().Name} {Donde(i)}"); break;
            }
    }

    // 4. Ficheros del mod
    public Dictionary<string, string> Ficheros(string mod)
    {
        var propias = new Dictionary<string, string>(); carpeta = mod; var vistos = new HashSet<string>();
        if (File.Exists(Path.Combine(mod, "map", "europe.mbd"))) Errores.Add("el mod lleva europe.mbd: sustituiria la cabecera de Europa");
        var man = Path.Combine(mod, "manifest.sii");
        if (!File.Exists(man)) { Errores.Add("falta manifest.sii"); return propias; }
        var t = File.ReadAllText(man);
        foreach (var c in new[] { "icon", "description_file" })
            if (Juego.Campo(t, c) is not { } f) Errores.Add($"manifest.sii sin {c}"); else if (!File.Exists(Path.Combine(mod, f))) Errores.Add($"manifest.sii apunta a {f}, que no existe");
        foreach (var f in Directory.GetFiles(mod, "*.sii", SearchOption.AllDirectories))
        {
            var nombre = Path.GetRelativePath(mod, f); var x = File.ReadAllText(f);
            try { SiiFile.Load(x); } catch (Exception e) { Errores.Add($"{nombre}: sintaxis: {e.Message}"); }
            var u = new Dictionary<string, string>(); Juego.Extraer(x, u);
            foreach (var (k, v) in u)
            {
                if (!propias.TryAdd(k, v)) Errores.Add($"{nombre}: unidad repetida {k}");
                if (!k.Contains("ba11") && k is not ("overlay_def .overlay" or "map_data .map.data") && !DeCiudad.IsMatch(k)) Errores.Add($"{nombre}: {k} no lleva el prefijo ba11");
                foreach (Match r in Regex.Matches(v, "\"(/[^\"|]*/ba11/[^\"|]+)\"")) if (vistos.Add(r.Groups[1].Value) && !File.Exists(EnDisco(r.Groups[1].Value))) Errores.Add($"{nombre}: {k} usa {r.Groups[1].Value}, que no esta en el mod");
                if (k == "overlay_def .overlay")
                    foreach (Match r in Regex.Matches(v, "road_names\\[\\]:\\s*\"([^\"]+)\""))
                    {
                        if (!r.Groups[1].Value.StartsWith("ba11_")) Errores.Add($"{nombre}: el rotulo {r.Groups[1].Value} no lleva el prefijo ba11");
                        foreach (var e in new[] { "mat", "tobj", "dds" }) if (!File.Exists(Path.Combine(mod, "material", "ui", "map", "road", $"road_{r.Groups[1].Value}.{e}"))) Errores.Add($"{nombre}: falta road_{r.Groups[1].Value}.{e}");
                    }
                if (k.StartsWith("city_data "))
                    foreach (var o in new[] { "map_x_offsets", "map_y_offsets" })
                        if (Regex.Count(v, $@"^\s*{o}\[\]", RegexOptions.Multiline) != 8) Errores.Add($"{nombre}: {k} necesita 8 {o}; sin ellos el juego se cierra");
            }
        }
        return propias;
    }

    public static int Ejecutar(string carpetaJuego, string mod)
    {
        var v = new Validador(); using var juego = new Juego(carpetaJuego);
        var propias = v.Ficheros(mod);
        var dir = Path.Combine(mod, "map", "europe");
        var sectores = Directory.GetFiles(dir, "*.base").Select(Path.GetFileNameWithoutExtension).ToList();
        var orig = Directory.CreateTempSubdirectory("ba11o").FullName;
        foreach (var s in sectores) try { juego.Sector(s, orig); } catch (FileNotFoundException) { }      // sector nuevo
        var a = Insercion.Abrir(orig, [.. sectores]); var b = Insercion.Abrir(dir, [.. sectores]);
        if (Insercion.FueraDeLimites(dir, [.. sectores]).Count is var fl && fl > Insercion.FueraDeLimites(orig, [.. sectores]).Count) v.Errores.Add($"{fl} nodos fuera de los limites del .desc de su sector (el juego se cierra al acercarse)");
        foreach (var i in Insercion.NodosFuera(dir, [.. sectores], b)) v.Errores.Add($"{i.ItemType} {i.Uid:x}: tiene nodos fuera de su fichero (el juego se cierra al cargarlo)");
        var (ns, es) = (a.Nodes.Keys.ToHashSet(), a.MapItems.Keys.ToHashSet());
        foreach (var u in es.Except(b.MapItems.Keys)) v.Errores.Add($"se ha perdido el elemento de SCS {u:x}");
        foreach (var u in ns.Except(b.Nodes.Keys)) v.Errores.Add($"se ha perdido el nodo de SCS {u:x}");
        v.Enlaces(b, ns, es); v.Duplicados(b, es); v.Tokens(b, es, juego, propias);
        foreach (var i in Muros.Estorban(b.MapItems.Values.Where(i => !es.Contains(i.Uid)))) v.Errores.Add($"muro invisible en la calzada: {i.ItemType} {Donde(i)}");
        foreach (var i in b.MapItems.Values.Where(i => !es.Contains(i.Uid)))
            if (!Comun.CajaBuena(i)) v.Errores.Add($"sin caja de visibilidad, el juego no lo dibuja: {i.ItemType} {Donde(i)}");
        foreach (var x in v.Avisos) Console.WriteLine("  aviso: " + x);
        foreach (var x in v.Errores) Console.WriteLine("  ERROR: " + x);
        Console.WriteLine($"validados {b.MapItems.Count - es.Count} elementos nuestros en {sectores.Count} sectores: {v.Errores.Count} errores, {v.Avisos.Count} avisos");
        return v.Errores.Count == 0 ? 0 : 1;
    }
}
