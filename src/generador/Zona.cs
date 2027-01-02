using System.Numerics;
using System.Text.Json;
using TruckLib.Models.Ppd;
using TruckLib.ScsMap;

// Coloca en el mapa la red calculada por scripts/red: piezas (cruces, gasolinera, empresa), carreteras y losetas de terreno.
// Aqui no se decide nada: posiciones, rumbos y alturas vienen hechos de salida/relieve.json y salida/relieve.bin.
sealed class Zona(Map m, Juego juego, string red)
{
    readonly JsonElement j = JsonDocument.Parse(File.ReadAllText(red)).RootElement;
    readonly Dictionary<string, (Prefab p, Vector3[] nodos)> piezas = [];
    public readonly List<Vector3> Eje = [];
    public readonly List<(string via, string de, string a, List<Road> trozos)> Vias = [];
    static readonly Dictionary<string, (string variante, string look)> Aspecto = new() { ["ibe276"] = ("mirosol_sp", "current"), ["ibe250"] = ("ib_casa_oliv", "default") };
    // modelo de esquina de cada boca, por el orden de la definicion (corner0, corner1...); SCS usa estos mismos sea cual sea el origen
    static readonly Dictionary<string, string[]> Esquinas = new() { ["ibe85"] = ["ibe233", "ibe233", "ibe233", "ibe233"], ["ibe86"] = ["ibe242", "ibe242", "ibe242", "ibe242"], ["ibe87"] = ["ibe233", "ibe233", "ibe236"], ["ibe88"] = ["ibe239", "ibe242", "ibe242"] };
    static readonly Dictionary<string, string[]> EsquinasAcera = new() { ["ibe85"] = ["ibe235", "ibe235", "ibe235", "ibe235"], ["ibe86"] = ["ibe244", "ibe244", "ibe244", "ibe244"], ["ibe87"] = ["ibe235", "ibe235", "ibe238"], ["ibe88"] = ["ibe241", "ibe244", "ibe247"] };
    bool ConAcera(string pieza, int boca) => j.GetProperty("enlaces").EnumerateArray().Any(e => (e.GetProperty("de").GetString() == pieza && e.GetProperty("nodo_de").GetInt32() == boca || e.GetProperty("a").GetString() == pieza && e.GetProperty("nodo_a").GetInt32() == boca) && Aceras.Contains((e.GetProperty("de").GetString(), e.GetProperty("a").GetString())));
    // suelo y vegetacion de cada clase de uso (scripts/red/usos.py); los indices de los vertices apuntan aqui
    (string suelo, (string tok, float dens)[] veg)[] Clases => clases ??= [.. j.GetProperty("clases").EnumerateArray().Select(c => (c[0].GetString(), c[1].EnumerateArray().Select(v => (v[0].GetString(), v[1].GetSingle())).ToArray()))];
    (string, (string, float)[])[] clases;

    // Un lado de terreno solo lleva los suelos que usa: se renumeran. q: suelo, segundo suelo, opacidad (bit 7: sin vegetacion)
    // Las clases con 12 mas llevan el mismo dibujo pero son asfalto para las ruedas (CiudadReal.Firmes)
    string Suelo(int c) => c < 12 ? Clases[c].suelo : $"ba11_s{c - 12}";
    public void Suelos(TerrainQuadData d, byte[] q)
    {
        var usa = new List<byte>(); byte I(byte c) { int k = usa.FindIndex(u => Suelo(u) == Suelo(c)); if (k < 0) { k = usa.Count; usa.Add(c); } return (byte)k; }
        var L = new List<TerrainQuad>();
        for (int i = 0; i < q.Length; i += 3)
        {
            int op = q[i + 2] & 15; byte a = I(q[i]), b = op == 0 ? a : I(q[i + 1]);
            L.Add(new TerrainQuad { MainMaterial = (TruckLib.Nibble)a, BlendMaterial = (TruckLib.Nibble)b, Opacity = (TruckLib.Nibble)(a == b ? 0 : op), Vegetation = (q[i + 2] & 128) != 0 ? QuadVegetation.NoVegetation : QuadVegetation.Normal });
        }
        if (usa.Count > 15) throw new InvalidDataException($"demasiados suelos en un lado: {usa.Count}");
        d.BrushMaterials = [.. usa.Select(u => new Material(Suelo(u)))]; if (L.Count != d.Cols * d.Rows) throw new InvalidDataException($"cuadros {L.Count}, rejilla {d.Cols}x{d.Rows}"); d.Quads = L;
    }

    void Vegetacion(RoadVegetation[] v, int clase, float desde, float hasta)
    {
        if (clase >= Clases.Length || Sin("vegetacion")) return; int k = 0;
        foreach (var (tok, dens) in Clases[clase].veg.Take(v.Length)) { v[k].Name = tok; v[k].Density = dens; v[k].From = desde; v[k].To = hasta; v[k].Scale = VegetationScale.Percent80to120; k++; }
    }

    // BA11_SIN=losetas,relieve,brocha: quita partes para buscar la causa de un cierre del juego (solo pruebas)
    public static bool Sin(string que) => (Environment.GetEnvironmentVariable("BA11_SIN") ?? "").Split(',').Contains(que);

    static Vector3 V(JsonElement e) => new(e[0].GetSingle(), e[1].GetSingle(), e[2].GetSingle());
    static Quaternion Giro(Vector3 v) => Quaternion.CreateFromYawPitchRoll(MathF.Atan2(-v.X, -v.Z), MathF.Asin(v.Y / v.Length()), 0);

    readonly HashSet<(string, string)> Aceras = [.. JsonDocument.Parse(File.ReadAllText("data/tramo_vestido.json")).RootElement.GetProperty("acera").EnumerateArray().Select(a => (a[0].GetString(), a[1].GetString()))];

    readonly HashSet<(string, string)> Farolas = [.. JsonDocument.Parse(File.ReadAllText("data/tramo_vestido.json")).RootElement.TryGetProperty("farolas_via", out var fv) ? fv.EnumerateArray().Select(a => (a[0].GetString(), a[1].GetString())) : []];

    void Piezas()
    {
        foreach (var e in j.GetProperty("piezas").EnumerateArray())
        {
            string tok = e.GetProperty("pieza").GetString(), nombre = e.GetProperty("nombre").GetString(); if (Sin(nombre)) continue; float y = e.GetProperty("y").GetSingle();
            var nodos = e.GetProperty("nodos").EnumerateArray().Select(n => new Vector3(n[0].GetSingle(), y, n[1].GetSingle())).ToArray();
            var ruta = Juego.Campo(juego.Unidades["prefab_model prefab." + tok], "prefab_desc");
            // TruckLib orienta la pieza por el rumbo de entrada de su nodo 0
            var p = Prefab.Add(m, nodos[0], tok, PrefabDescriptor.Open(ruta, juego.Con(ruta)), Giro(new(e.GetProperty("entra")[0].GetSingle(), 0, e.GetProperty("entra")[1].GetSingle())));
            for (int i = 0; i < nodos.Length; i++)
                if (Vector3.Distance(p.Nodes[i].Position with { Y = y }, nodos[i]) > .3f) throw new InvalidDataException($"{nombre}: el nodo {i} queda en {p.Nodes[i].Position} y se esperaba {nodos[i]}");
            if (e.GetProperty("origen").GetInt32() is var o and > 0) p.ChangeOrigin((ushort)o);
            if (Environment.GetEnvironmentVariable("BA11_CLON")?.Split('=') is [var cual, var clon] && cual == nombre) p.Model = clon;       // experimento de piezas propias (ba11 clon)
            (p.Variant, p.Look) = Aspecto.TryGetValue(tok, out var a) ? a : ("default", "1_ibe");
            foreach (var n in p.PrefabNodes) n.Terrain.Size = 0;
            if (Esquinas.TryGetValue(tok, out var esq)) for (int k = 0; k < esq.Length; k++)
            {   // visto en los cruces de SCS (ba11 remates): la esquina k toca el lado izquierdo de la boca k y el derecho de la k-1
                bool acera = ConAcera(nombre, k) || ConAcera(nombre, (k + esq.Length - 1) % esq.Length);
                (p.PrefabNodes[k].Model, p.PrefabNodes[k].Look, p.PrefabNodes[k].Variant) = acera ? (EsquinasAcera[tok][k], "1_ibe", "sw_a") : (esq[k], "1_ibe", "default");
            }
            for (int k = 0; k < nodos.Length; k++)
                if (Vector3.Distance(p.Nodes[k].Position, nodos[(p.Origin + k) % nodos.Length]) > .3f) throw new InvalidDataException($"{nombre}: orden de nodos equivocado con origen {p.Origin}");
            foreach (var c in p.SlaveItems.OfType<Company>())
            {
                c.CompanyName = "casa_olivera"; c.CityName = nombre == "cantavieja" ? "ba11_cantav" : "ba11_alcaniz";
                // como SCS: primero los puntos de carga (LoadPoint), luego facil, medio y dificil, y sin limite de largo
                var l = c.SpawnPoints.ToList(); foreach (var q in l) { if (q.Type == CompanySpawnPointType.Trailer) q.Type = CompanySpawnPointType.LoadPoint; q.TrailerLength = 0; }
                l = [.. l.OrderBy(q => q.Type == CompanySpawnPointType.LoadPoint ? 0 : (int)q.Type)];
                for (int k = 0; k < l.Count; k++) c.SpawnPoints[k] = l[k];
            }
            if (Sin("servicios")) foreach (var x in p.SlaveItems.ToList()) m.Delete((MapItem)x);
            piezas[nombre] = (p, nodos);
        }
    }

    // Cuneta de 17 m a un lado de una carretera, con las alturas y los suelos de relieve.py
    bool Franja(Road r, RoadTerrain t, string lado, JsonElement T)
    {
        bool aire = T.GetProperty("aire").GetBoolean(); t.Noise = TerrainNoise.Percent0; t.QuadData.BrushMaterials = [new(Clases[0].suelo)]; t.Size = aire && !Sin("aire") ? 0 : 17; t.CalculateQuadGrid(r.Resolution, r.Length);
        if (aire || Sin("relieve")) return false;
        var v = T.GetProperty(lado); var nn = T.GetProperty("n" + lado); int cols = v.GetArrayLength() - 1;
        if (t.QuadData.Cols != cols || t.QuadData.Rows != 6) { Console.WriteLine($"rejilla distinta en {r.RoadType}: {t.QuadData.Cols}x{t.QuadData.Rows}, calculada {cols}x6, largo {r.Length}"); return false; }
        for (int c = 0; c <= cols; c++) for (int k = 0; k < 6; k++)
        { t.QuadData.Offsets.Add(new() { X = (ushort)c, Y = (ushort)(k + 1), Data = V(v[c][k]) }); t.QuadData.Normals.Add(new() { X = (ushort)c, Y = (ushort)(k + 1), Data = V(nn[c][k]) }); }
        Suelos(t.QuadData, [.. T.GetProperty("m" + lado).EnumerateArray().SelectMany(q => q.EnumerateArray().Select(b => b.GetByte()))]);
        return true;
    }

    // Vestido de una autovia ibe6, con los valores mas usados por SCS: quitamiedos, farolas y lineas
    public static void VestirAutovia(Road r)
    {
        foreach (var l in new[] { r.Right, r.Left })
        { l.Variant = "broken"; l.Railings.Models[0].Model = "dlc_ibe_3"; l.Railings.Models[0].Offset = 8; l.Models[0].Name = "ibe_0u004"; l.Models[0].Offset = 16; l.Models[0].Distance = 40; }
    }

    // Lineas de borde de las dos calzadas, a 2,9 y 10,9 m del eje como en las autovias de SCS
    public void LineasAutovia(IEnumerable<Road> vias)
    {
        int n = 0;
        foreach (var r in vias) foreach (float lado in new[] { -10.9f, -2.9f, 2.9f, 10.9f })
        {
            int k = Math.Max(1, (int)MathF.Round(r.Length / 25)); Curve c = null;
            (Vector3 p, Vector3 d) En(int i) { var q = r.InterpolateCurve((float)i / k); var d = Vector3.Normalize(Vector3.Transform(-Vector3.UnitZ, q.Rotation)); return (q.Position + Vector3.Normalize(new(-d.Z, 0, d.X)) * lado + Vector3.UnitY * .015f, d); }
            for (int i = 1; i <= k; i++)
            {
                c = c == null ? Curve.Add(m, En(0).p, En(1).p, "ibe_14013") : c.Append(En(i).p); c.CenterPartVariation = "single"; c.Look = "default"; c.ViewDistance = 300; c.RandomSeed = 1; n++;
                foreach (var (nodo, d) in new[] { (c.Node, En(i - 1).d), (c.ForwardNode, En(i).d) }) { nodo.FreeRotation = true; nodo.Rotation = Giro(d); }
            }
        }
        Console.WriteLine($"autovia de enlace: {n} trozos de linea de borde");
    }

    // Autovia que une la de SCS con la bifurcacion: trozos de 40 m con su cuneta, cosidos al terreno
    public List<Road> Autovia(Prefab bifurcacion, Road modelo)
    {
        var e = j.GetProperty("empalme"); var P = e.GetProperty("nodos").EnumerateArray().Select(V).ToList(); var T = e.GetProperty("trozos").EnumerateArray().ToList(); var L = new List<Road>();
        for (int i = P.Count - 2; i >= 0; i--) L.Insert(0, L.Count == 0 ? bifurcacion.AppendRoad(0, P[i], modelo.RoadType) : L[0].Prepend(P[i]));
        foreach (var (r, t) in L.Zip(T))
        {
            foreach (var (n, v) in new[] { (r.Left, modelo.Left), (r.Right, modelo.Right) }) { n.Look = v.Look; n.LeftEdge = v.LeftEdge; n.RightEdge = v.RightEdge; }
            r.CenterMaterial = modelo.CenterMaterial; r.Resolution = RoadResolution.Normal; r.Recalculate(); VestirAutovia(r);
            if (!Franja(r, r.Right.Terrain, "der", t) | !Franja(r, r.Left.Terrain, "izq", t)) throw new InvalidDataException("cuneta de la autovia de enlace");
        }
        return L;
    }

    public void Carreteras(Prefab salida)
    {
        Piezas(); var giros = new List<(INode n, Vector3 d)>(); int distintas = 0;
        foreach (var e in j.GetProperty("enlaces").EnumerateArray())
        {
            string via = e.GetProperty("via").GetString(), de = e.GetProperty("de").GetString(), a = e.GetProperty("a").GetString();
            if (Sin($"{de}-{a}")) continue;
            var P = e.GetProperty("nodos").EnumerateArray().Select(V).ToList(); var D = e.GetProperty("rumbos").EnumerateArray().Select(V).ToList(); var T = e.GetProperty("trozos").EnumerateArray().ToList();
            var l = new List<Road>(); bool acera = Aceras.Contains((de, a));
            if (de == "zaragoza") l.Add(salida.AppendRoad(1, P[1], "ibe14"));
            else if (piezas.TryGetValue(de, out var q)) { var n = Nodo(q, e.GetProperty("nodo_de").GetInt32()); l.Add(q.p.AppendRoad((ushort)q.p.Nodes.IndexOf(n), P[1], "ibe14")); }
            else l.Add(Road.Add(m, P[0], P[1], "ibe14"));
            for (int i = 2; i < P.Count; i++) l.Add(l[^1].Append(P[i], "ibe14"));
            if (piezas.TryGetValue(a, out var f)) Nodo(f, e.GetProperty("nodo_a").GetInt32()).Merge(l[^1].ForwardNode);
            for (int i = 0; i < l.Count; i++) { giros.Add((l[i].Node, D[i])); if (i == l.Count - 1) giros.Add((l[i].ForwardNode, D[^1])); }
            foreach (var (n, d) in giros) { n.FreeRotation = true; n.Rotation = Giro(d); }
            giros.Clear();
            for (int i = 0; i < l.Count; i++)
            {
                var r = l[i]; r.Left.Look = r.Right.Look = acera ? "2_ibe" : "1_ibe"; r.Right.Variant = "broken"; r.Right.LeftEdge = r.Right.RightEdge = acera && !T[i].GetProperty("aire").GetBoolean() ? "ibe_sw_3m_a" : T[i].GetProperty("aire").GetBoolean() ? "ibe_sh_asp" : "ibe_sh_15";
                if (de == "zaragoza" && Sin("muestra")) Muestra(r, i);
                r.Resolution = RoadResolution.Normal; r.Recalculate(); bool aire = T[i].GetProperty("aire").GetBoolean();
                foreach (var (t, lado) in new[] { (r.Right.Terrain, "der"), (r.Left.Terrain, "izq") })
                {
                    if (!Franja(r, t, lado, T[i])) { if (!aire && !Sin("relieve")) distintas++; continue; }
                    if (acera && (i + (lado == "der" ? 0 : 1)) % 2 == 0) { var ar = (lado == "der" ? r.Right : r.Left).Vegetation[0]; ar.Name = "v2_66i"; ar.Density = 800; ar.From = 1; ar.To = 2.2f; ar.Scale = VegetationScale.Percent50to80; }     // arbolado de calle: una carretera si y otra no, alternando lado
                    if (!acera) Vegetacion((lado == "der" ? r.Right : r.Left).Vegetation, T[i].GetProperty("v" + lado).GetInt32(), 8, 17);
                }
                for (float t = 0; t < 1; t += .25f) Eje.Add(Vector3.Lerp(r.Node.Position, r.ForwardNode.Position, t));
            }
            Vias.Add((via, de, a, l));
        }
        Console.WriteLine($"red: {piezas.Count} piezas y {Vias.Sum(v => v.trozos.Count)} carreteras en {Vias.Count} tramos; rejillas distintas {distintas}");
    }

    // Tendidos, masias y pacas (salida/paisaje.json, lo calcula relieve.py)
    public void Paisaje(string fichero)
    {
        var v = JsonDocument.Parse(File.ReadAllText(fichero)).RootElement; int postes = 0, objetos = 0;
        foreach (var l in v.GetProperty("tendidos").EnumerateArray())
        {
            var P = l.EnumerateArray().Select(V).ToList(); Curve c = null;
            for (int i = 1; i < P.Count; i++) { c = c == null ? Curve.Add(m, P[0], P[1], "ibe_0z001") : c.Append(P[i]); c.CenterPartVariation = "default"; c.Look = "default"; c.FirstPart = "start1"; c.LastPart = "end1"; c.FixedStep = 30; c.ViewDistance = 600; c.RandomSeed = 1; postes++; }
        }
        foreach (var o in v.GetProperty("objetos").EnumerateArray())
        {
            var q = Model.Add(m, new(o[1].GetSingle(), o[2].GetSingle(), o[3].GetSingle()), o[0].GetString(), o[0].GetString() is "ibe_1l013" or "ibe_1l015" ? "roofed" : "default", "default"); q.Node.Rotation = Quaternion.CreateFromAxisAngle(Vector3.UnitY, o[4].GetSingle()); q.ViewDistance = 500; objetos++;
        }
        Terrain rio = null; int agua = 0; var A = v.GetProperty("agua").EnumerateArray().Select(V).ToList();
        for (int i = 1; i < A.Count; i++)
        {
            if (Vector2.Distance(new(A[i].X, A[i].Z), new(A[i - 1].X, A[i - 1].Z)) > 60) { rio = null; continue; }      // dentro de la ciudad el agua va en su malla
            // como el unico rio de SCS en la zona: material 182, paso 16. Las orillas tapan lo que sobra de ancho
            rio = rio == null || A[i].Y != A[i - 1].Y ? Terrain.Add(m, A[i - 1] with { Y = A[i].Y }, A[i], "182", 20, 20) : rio.Append(A[i], "182", 20, 20); rio.StepSize = StepSize.Meters16; rio.Left.Terrain.Noise = rio.Right.Terrain.Noise = TerrainNoise.Percent0; rio.Boundary = false; rio.TerrainShadows = false; rio.ViewDistance = 700; agua++;
        }
        foreach (var t in m.MapItems.Values.OfType<Terrain>().Where(t => t.Right.Terrain.QuadData.BrushMaterials.Any(b => b.Name.ToString() == "182"))) Comun.Caja(t, 24);      // sin caja el juego no lo dibuja
        Console.WriteLine($"rio: {agua} tramos de agua"); Console.WriteLine($"paisaje: {postes} vanos de tendido y {objetos} objetos");
    }

    // Nombres de calles, poligonos y entradas en el mapa del juego (data/rotulos.json). Las marcas dicen con que zoom se esconden
    // Color de las carreteras de cada zona en el mapa del juego, y sus nombres (scripts/red/zonas.py). Van encima de la carretera
    public const int ColoresScs = 4;
    public void Manchas(string fichero)
    {
        int n = 0;
        foreach (var z in JsonDocument.Parse(File.ReadAllText(fichero)).RootElement.GetProperty("zonas").EnumerateArray())
        {   // cada mancha a su altura: dos nodos en el mismo sitio darian el mismo identificador
            float y = 1 + n % 997 * .05f; var a = MapArea.Add(m, [.. z.GetProperty("puntos").EnumerateArray().Select(q => new Vector3(q[0].GetSingle(), y, q[1].GetSingle()))], MapAreaType.Visual);
            a.Color = (uint)(ColoresScs + z.GetProperty("color").GetInt32()); a.DrawOver = true; a.DrawOutline = false; n++;
        }
        Console.WriteLine($"cintas de color y letras en el mapa: {n}");
    }
    // Copia de def/map_data.sii del juego con nuestros colores al final de la lista. Se escribe al montar: no va a git
    public static void Colores(byte[] scs, string fichero, string mod)
    {
        var t = System.Text.Encoding.UTF8.GetString(scs); var hay = System.Text.RegularExpressions.Regex.Matches(t, @"map_area_discovered_color\[\]:[^\n]*\n"); if (hay.Count != ColoresScs) throw new InvalidDataException($"map_data.sii: {hay.Count} colores de zona, se esperaban {ColoresScs}");
        var s = new System.Text.StringBuilder(); int k = 0;
        foreach (var c in JsonDocument.Parse(File.ReadAllText(fichero)).RootElement.GetProperty("colores").EnumerateArray())
        {   // el juego los escribe como alfa, azul, verde, rojo; sin descubrir, el mismo tono mas apagado
            int[] v = [.. c.EnumerateArray().Select(q => q.GetInt32())]; string H(Func<int, int> f) => $"0xFF{f(v[2]):X2}{f(v[1]):X2}{f(v[0]):X2}";
            s.Append($"\n\tmap_area_color_name[]: \"ba11_{k++}\"\n\tmap_area_color[]: {H(q => (q * 55 + 80 * 45) / 100)}\n\tmap_area_discovered_color[]: {H(q => q)}\n");
        }
        int fin = hay[^1].Index + hay[^1].Length; File.WriteAllText(Path.Combine(Directory.CreateDirectory(Path.Combine(mod, "def")).FullName, "map_data.sii"), t[..fin] + s + t[fin..], new System.Text.UTF8Encoding(false));
    }
    public void Nombres(string fichero)
    {
        int n = 0;
        foreach (var r in JsonDocument.Parse(File.ReadAllText(fichero)).RootElement.EnumerateArray())
        {
            float x = r.GetProperty("x").GetSingle(), z = r.GetProperty("z").GetSingle(); var o = MapOverlay.Add(m, new(x, Altura(x, z), z), OverlayType.RoadName); o.Look = r.GetProperty("look").GetString();
            Rotulos.Poner(o, r.GetProperty("marcas").GetUInt32()); n++;
        }
        Console.WriteLine($"nombres en el mapa: {n}");
    }

    public void Arcenes() { if (!Sin("muestra") && !Sin("arcen")) Arcen.Poner(m, Vias, j.GetProperty("enlaces"), (de, a) => Aceras.Contains((de, a)), (de, a) => Farolas.Contains((de, a))); }

    // Muestrario para elegir a la vista (BA11_SIN=muestra): cada carretera con otra linea, otro arcen, quitamiedos e hitos a otra distancia
    static void Muestra(Road r, int i)
    {
        string[] V = ["broken", "single", "default", "warn", "city", "double"]; r.Right.Variant = V[i % 6]; r.Right.LeftEdge = r.Right.RightEdge = i / 6 % 2 == 0 ? "ibe_sh_asp" : "ibe_sh_15"; r.Right.Look = i < 12 ? "1_ibe" : i < 24 ? "2_ibe" : "3_ibe";
        r.Right.Railings.Models[0].Model = "dlc_ibe_3"; r.Right.Railings.Models[0].Offset = i % 2 == 0 ? 5.5f : 6.25f;
        r.Left.Models[0].Name = "ibe_143"; r.Left.Models[0].Distance = 15; r.Left.Models[0].Offset = i % 3 == 0 ? 0 : i % 3 == 1 ? 1 : 6;
    }

    // el orden de los nodos cambia con el origen: se busca por posicion
    static INode Nodo((Prefab p, Vector3[] nodos) q, int i) => q.p.Nodes.MinBy(n => Vector3.Distance(n.Position, q.nodos[i]));
    public float Altura(float x, float z)
    {
        Vector2 q = new(x, z); float mejor = 1e9f, y = 0; foreach (var r in Vias.SelectMany(v => v.trozos))
        {   // proyeccion sobre la cuerda de cada carretera (rectas de 40 m como mucho)
            Vector3 a = r.Node.Position, b = r.ForwardNode.Position; Vector2 p = new(a.X, a.Z), d = new Vector2(b.X, b.Z) - p; float t = Math.Clamp(Vector2.Dot(q - p, d) / d.LengthSquared(), 0, 1), l = Vector2.Distance(q, p + d * t);
            if (l < mejor) (mejor, y) = (l, a.Y + (b.Y - a.Y) * t);
        }
        return y;
    }

    // Carretera normal del juego con barandilla y tablero, para los puentes de la ciudad
    public static void Puente(Road r)
    {
        r.RoadType = "ibe14"; r.Left.Look = r.Right.Look = "1_ibe"; r.Left.Variant = r.Right.Variant = "broken"; r.Left.LeftEdge = r.Left.RightEdge = "ibe_sh_asp"; r.Right.LeftEdge = r.Right.RightEdge = "ibe_sh_asp";
        foreach (var l in new[] { r.Left, r.Right }) { l.Railings.Models[0].Model = Pretil; l.Railings.Models[0].Offset = 6.25f; l.Railings.Models[1].Model = Tablero; l.Railings.DoubleSided = true; }
    }

    // Isletas, barandillas, cortes, limites de velocidad con sus senales y radares
    public void Detalles(string velocidades)
    {
        foreach (var e in j.GetProperty("piezas").EnumerateArray().Where(e => e.GetProperty("tipo").GetString() is "R3" or "R4"))
        {   // las rotondas de Iberia vienen sin isleta: SCS la pone aparte con este modelo
            var c = e.GetProperty("centro"); Model.Add(m, new(c[0].GetSingle(), e.GetProperty("y").GetSingle(), c[1].GetSingle()), "ibe_14001", "large", "1_ibe").ViewDistance = 400;
        }
        var enlaces = j.GetProperty("enlaces").EnumerateArray().Select((e, i) => (via: e.GetProperty("via").GetString(), de: e.GetProperty("de").GetString(), a: e.GetProperty("a").GetString(), P: e.GetProperty("nodos").EnumerateArray().Select(V).ToList(), D: e.GetProperty("rumbos").EnumerateArray().Select(V).ToList(), T: e.GetProperty("trozos").EnumerateArray().Select(t => t.GetProperty("aire").GetBoolean()).ToList(), trozos: Vias[i].trozos)).ToList();
        foreach (var e in enlaces) for (int i = 0; i < e.T.Count; i++) if (e.T[i])
            foreach (var l in new[] { e.trozos[i].Left, e.trozos[i].Right }) { l.Railings.Models[0].Model = Pretil; l.Railings.Models[0].Offset = 6.25f; l.Railings.Models[1].Model = Tablero; l.Railings.DoubleSided = true; }       // separacion y doble cara, como SCS en ibe14
        int avisos = 0;
        foreach (var e in enlaces.Where(e => e.a == "corte" || e.de == "corte").Select(e => e.a == "corte" ? e : e with { P = Enumerable.Reverse(e.P).ToList(), D = Enumerable.Reverse(e.D).Select(d => -d).ToList() }))
        {   // corte: bloques de hormigon a la vista, muro invisible detras y senal de prohibido en cada sentido de entrada
            Vector3 f = e.P[^1], d = Vector3.Normalize(e.D[^1] with { Y = 0 }), n = Derecha(d);
            Buildings.Add(m, f - d * 3 - n * 6, f - d * 3 + n * 6, "dlc_ibe_4"); Buildings.Add(m, f - d * 1.5f - n * 6.25f, f - d * 1.5f + n * 6.25f, "scheme29");
            Poste(f - d * 5 + n * 5, d, "ibe_72");
            // aviso desde el cruce: calle sin salida; y obras 70 m antes del corte, para que nadie se lo encuentre de golpe
            void Aviso(float metros, bool desdeElFinal, string modelo)
            {
                var (P, D) = desdeElFinal ? (Enumerable.Reverse(e.P).ToList(), Enumerable.Reverse(e.D).ToList()) : (e.P, e.D); float s = 0;
                for (int i = 1; i < P.Count; i++)
                {
                    float l = Vector3.Distance(P[i - 1], P[i]); if (s + l < metros) { s += l; continue; }
                    float u = (metros - s) / l; var dir = Vector3.Normalize(Vector3.Lerp(D[i - 1], D[i], u) with { Y = 0 }); Poste(Vector3.Lerp(P[i - 1], P[i], u) + Derecha(dir) * 7.2f, dir, modelo); avisos++; return;
                }
            }
            Aviso(20, false, "ibe_0"); if (e.P.Zip(e.P.Skip(1), Vector3.Distance).Sum() > 150) Aviso(70, true, "ibe_43");
        }
        int areas = 0, senales = 0; var v = JsonDocument.Parse(File.ReadAllText(velocidades)).RootElement; var tramos = v.GetProperty("tramos").EnumerateArray().ToList();
        var distintos = new Dictionary<string, HashSet<int>>();        // limites que se juntan en cada cruce
        foreach (var t in tramos) foreach (var q in new[] { "de", "a" }) { var k = t.GetProperty(q).GetString(); if (!distintos.TryGetValue(k, out var h)) distintos[k] = h = []; h.Add(t.GetProperty("real").GetInt32()); }
        foreach (var q in v.GetProperty("ciudad").EnumerateObject()) if (distintos.TryGetValue(q.Name, out var h)) h.Add(q.Value.GetInt32());       // al salir de la ciudad se deja su limite
        foreach (var t in tramos)
        {
            var e = enlaces.Single(e => e.via == t.GetProperty("via").GetString() && e.de == t.GetProperty("de").GetString() && e.a == t.GetProperty("a").GetString());
            int a = t.GetProperty("i0").GetInt32(), b = t.GetProperty("i1").GetInt32(), real = t.GetProperty("real").GetInt32(); var sentido = t.GetProperty("sentido").GetString(); int fin = e.P.Count - 1;
            if (t.GetProperty("regla").GetString() is { } regla)
                for (int i = a; i < b; i += 5)
                {   // pasillo de 7,5 m a cada lado del eje, en partes de 5 carreteras; en los extremos entra en la pieza del cruce
                    int k = Math.Min(i + 5, b); var idx = Enumerable.Range(i, k - i + 1).ToList(); float dcha = sentido == "vuelta" ? 0 : 7.5f, izda = sentido == "ida" ? 0 : 7.5f;
                    Vector3 Q(int x) => e.P[x] + (x == 0 && e.de is not ("zaragoza" or "corte") ? -1 : x == fin && e.a != "corte" ? 1 : 0) * e.D[x] * 14 - (x == i ? e.D[x] * .5f : default);     // medio metro de solape: dos nodos en el mismo sitio darian el mismo identificador
                    TrafficArea.Add(m, [.. idx.Select(x => Q(x) + Derecha(e.D[x]) * dcha), .. idx.AsEnumerable().Reverse().Select(x => Q(x) - Derecha(e.D[x]) * izda)], regla); areas++;
                }
            // la senal va en el mismo nodo donde cambia el limite; tras un cruce solo hace falta si se juntan limites distintos
            var modelo = Limite[real];
            bool deIda = sentido == "ambos" && tramos.Any(o => o.GetProperty("sentido").GetString() == "ida" && o.GetProperty("i0").GetInt32() == a && o.GetProperty("de").GetString() == e.de && o.GetProperty("a").GetString() == e.a && o.GetProperty("via").GetString() == e.via);
            if (!deIda && sentido != "vuelta" && (a > 0 || distintos[e.de].Count > 1 || e.de == "zaragoza")) { Poste(e.P[a] + (a == 0 ? e.D[a] * 8 : default) + Derecha(e.D[a]) * 6.4f, e.D[a], modelo); senales++; }
            // donde empieza un limite de un solo sentido, manda su senal y no la general
            bool tapada = sentido == "ambos" && tramos.Any(o => o.GetProperty("sentido").GetString() == "vuelta" && o.GetProperty("i1").GetInt32() == b && o.GetProperty("de").GetString() == e.de && o.GetProperty("a").GetString() == e.a && o.GetProperty("via").GetString() == e.via);
            if (!tapada && sentido != "ida" && e.a != "corte" | b < fin && (b < fin || distintos[e.a].Count > 1)) { Poste(e.P[b] - (b == fin ? e.D[b] * 8 : default) - Derecha(e.D[b]) * 6.4f, -e.D[b], modelo); senales++; }
            // al acabar un limite de un solo sentido, vuelve el general
            if (sentido == "ida" && b < fin) { Poste(e.P[b] + Derecha(e.D[b]) * 6.4f, e.D[b], Limite[90]); senales++; }
            if (sentido == "vuelta" && a > 0) { Poste(e.P[a] - Derecha(e.D[a]) * 6.4f, -e.D[a], Limite[90]); senales++; }
        }
        foreach (var r in v.GetProperty("radares").EnumerateArray())
        {
            var e = enlaces.Single(e => e.via == r.GetProperty("via").GetString() && e.de == r.GetProperty("de").GetString() && e.a == r.GetProperty("a").GetString()); int i = r.GetProperty("nodo").GetInt32();
            var d = r.GetProperty("sentido").GetString() == "vuelta" ? -e.D[i] : e.D[i]; Poste(e.P[i] + Derecha(d) * 7.2f, d, "ibe_2m002");
            // la cabina no multa por si sola: lo hace un disparador en su carril. La condicion va en km/h y hace falta: sin ella multa tambien por debajo del limite. Infraccion 3 = "speeding (camera)" en def/police_data.sii
            var multas = r.TryGetProperty("multas", out var mu) ? mu.EnumerateArray().Select(q => (q[0].GetString(), q[1].GetSingle(), q[2].GetSingle())).ToList() : [($"speed {Math.Min(r.GetProperty("limite").GetInt32(), 80) + 7} 500", 3f, 0f)];
            foreach (var (condicion, infraccion, metros) in multas)
            {
                var o = e.P[i] + d * metros; var t = Trigger.Add(m, [o, o + Derecha(d) * 5.5f, o + Derecha(d) * 5.5f + d * 4, o + d * 4]);
                t.Actions.Add(new TriggerAction { Name = "check_and", Type = ActionType.Condition, StringParams = [condicion] });
                t.Actions.Add(new TriggerAction { Name = "offence", Type = ActionType.Default, NumParams = [infraccion] });
            }
        }
        Console.WriteLine($"limites: {areas} areas y {senales} senales; radares {v.GetProperty("radares").GetArrayLength()}; cortes {enlaces.Count(e => e.a == "corte" || e.de == "corte")} con {avisos} avisos");
    }

    const string Pretil = "dlc_ibe_1", Tablero = "dlc_ibe_11";      // railing_bridge_01_es_ibe e ibe_road_1_deep
    static readonly Dictionary<int, string> Limite = new() { [30] = "ibe_49", [40] = "ibe_51", [50] = "ibe_105", [60] = "ibe_52", [70] = "ibe_50", [80] = "ibe_106", [90] = "ibe_108" };
    static Vector3 Derecha(Vector3 d) => Vector3.Normalize(new(-d.Z, 0, d.X));
    // SCS gira la senal igual que el sentido de la marcha de quien la lee
    // Entrada de poblacion para quien va de "de" hacia "a", y fin de poblacion enfrente para quien sale. Plantillas de Iberia; solo se cambia el nombre.
    void Poblacion(string nombre, string de, string a, float fraccion)
    {
        var v = Vias.First(v => v.de == de && v.a == a); var r = v.trozos[(int)(fraccion * v.trozos.Count)]; Vector3 p = r.Node.Position, d = Vector3.Normalize((r.ForwardNode.Position - p) with { Y = 0 }), n = Derecha(d);
        foreach (var (lado, modelo, plantilla) in new[] { (1, "ibe_2k008", "iberia_69"), (-1, "ibe_2k009", "iberia_68") })
        {
            var s = TruckLib.ScsMap.Sign.Add(m, p + n * 7.6f * lado, modelo, "sign_templ." + plantilla); s.Node.Rotation = Quaternion.CreateFromAxisAngle(Vector3.UnitY, MathF.Atan2(-d.X * lado, -d.Z * lado)); s.ViewDistance = 500;
            var o = new SignOverride { Id = 1139408896, AreaName = "ml1" };
            foreach (var (i, t) in new[] { (0u, nombre), (1u, "/font/sign/es_sr.font") }) o.Attributes.Add(new SignOverrideAttribute<string> { Index = i, Value = t });
            s.SignOverrides.Add(o);
        }
    }
    public static void Limitar(Map m, Vector3 p, Vector3 d, int limite) { var s = TruckLib.ScsMap.Sign.Add(m, p, Limite[limite]); s.Node.Rotation = Giro(d); s.ViewDistance = 400; Comun.Caja(s, 40); }
    void Poste(Vector3 p, Vector3 d, string modelo) { var s = TruckLib.ScsMap.Sign.Add(m, p, modelo); s.Node.Rotation = Quaternion.CreateFromAxisAngle(Vector3.UnitY, MathF.Atan2(-d.X, -d.Z)); s.ViewDistance = 400; }

    // Solo para mirar modelos: los deja flotando en cuadricula y se fotografian con scripts/catalogo.sh (BA11_CATALOGO = lista)
    public void Catalogo()
    {
        if (Environment.GetEnvironmentVariable("BA11_CATALOGO") is not { Length: > 0 } f) return; int i = 0;
        foreach (var l in File.ReadAllLines(f)) { var c = l.Split(';'); Model.Add(m, new(-50900 + i % 10 * 120, 300, 44300 + i / 10 * 200), c[0], c[1], c[2]).ViewDistance = 1200; i++; }
    }

    // Prueba de los modelos propios de la replica: los posa en el sitio que diga la lista (BA11_REPLICA = token;x;y;z;radio por linea)
    public void Replica()
    {
        if (Environment.GetEnvironmentVariable("BA11_REPLICA") is not { Length: > 0 } f) return; int n = 0; float F(string s) => float.Parse(s, System.Globalization.CultureInfo.InvariantCulture);
        foreach (var l in File.ReadAllLines(f)) { var c = l.Split(';'); var p = new Vector3(F(c[1]), F(c[2]), F(c[3])); var o = Model.Add(m, p, c[0], "default", "default"); o.ViewDistance = 1400; Comun.Caja(o, F(c[4]) + 10); n++; }
        Console.WriteLine($"replica: {n} modelos propios");
    }

    public void QuitarMuros(params MapItem[] ciudad)      // se repite al poner la ciudad: sus calles tambien cuentan
    {
        var L = Muros.Estorban([.. ciudad, .. Vias.SelectMany(v => v.trozos), .. piezas.Values.Select(q => q.p)]).OfType<Road>().ToList(); foreach (var r in L) r.Boundary = false;
        Console.WriteLine($"muros laterales quitados porque cortaban otra calzada: {L.Count} de {Vias.Sum(v => v.trozos.Count)} carreteras");
    }

    // Tramo de muestra: edificios, farolas y castillo ya colocados por scripts/tramo/vestir.py
    public void Vestir(string fichero)
    {
        var v = JsonDocument.Parse(File.ReadAllText(fichero)).RootElement; var alturas = j.GetProperty("alturas_edificios").EnumerateArray().Select(a => a.GetSingle()).ToList(); int i = 0;
        foreach (var e in v.GetProperty("edificios").EnumerateArray())
        {
            var o = Model.Add(m, new(e.GetProperty("x").GetSingle(), alturas[i++] + .05f, e.GetProperty("z").GetSingle()), e.GetProperty("modelo").GetString(), e.GetProperty("variante").GetString(), e.GetProperty("aspecto").GetString());
            o.Node.Rotation = Quaternion.CreateFromAxisAngle(Vector3.UnitY, e.GetProperty("giro").GetSingle()); o.ViewDistance = (ushort)e.GetProperty("vista").GetInt32(); 
            if (e.GetProperty("s").GetSingle() < 0)      // el cerro se ve desde tan lejos como el castillo: si no, de lejos el castillo flota
                foreach (var t in m.MapItems.Values.OfType<Terrain>())
                { var ca = Comun.LeerCaja(t); var pc = o.Node.Position; if (ca.Minimums[0] < pc.X + 80 && ca.Maximums[0] > pc.X - 80 && ca.Minimums[2] < pc.Z + 80 && ca.Maximums[2] > pc.Z - 80) t.ViewDistance = Math.Max(t.ViewDistance, o.ViewDistance); }
        }
        foreach (var f in v.GetProperty("farolas").EnumerateArray())
        {
            float x = f.GetProperty("x").GetSingle(), z = f.GetProperty("z").GetSingle(); var h = f.GetProperty("hacia"); Poste(new(x, Altura(x, z) + .1f, z), new(h[0].GetSingle(), 0, h[1].GetSingle()), "ibe_0u004");
        }
        float F(JsonElement e, string k) => e.GetProperty(k).GetSingle(); Vector3 H(JsonElement e) => new(e.GetProperty("rumbo")[0].GetSingle(), 0, e.GetProperty("rumbo")[1].GetSingle());
        foreach (var o in v.GetProperty("objetos").EnumerateArray())
        {
            Vector3 p = new(F(o, "x"), Altura(F(o, "x"), F(o, "z")) + (o.TryGetProperty("alto", out var al) ? al.GetSingle() : .1f), F(o, "z")); var d = H(o); var mo = o.GetProperty("modelo").GetString();
            if (o.GetProperty("clase").GetString() == "senal") { Poste(p, d, mo); continue; }
            var q = Model.Add(m, p, mo, o.GetProperty("variante").GetString(), o.GetProperty("aspecto").GetString()); q.Node.Rotation = Quaternion.CreateFromAxisAngle(Vector3.UnitY, MathF.Atan2(-d.X, -d.Z)); q.ViewDistance = 300;
        }
        foreach (var c in v.GetProperty("curvas").EnumerateArray())
        {
            float alto = F(c, "alto"); var P = c.GetProperty("puntos").EnumerateArray().Select(q => new Vector3(q[0].GetSingle(), Altura(q[0].GetSingle(), q[1].GetSingle()) + alto, q[1].GetSingle())).ToList();
            var k = Curve.Add(m, P[0], P[1], c.GetProperty("modelo").GetString()); k.CenterPartVariation = c.GetProperty("variante").GetString(); k.Look = c.GetProperty("aspecto").GetString(); k.ViewDistance = 300; k.RandomSeed = (uint)(P[0].X * -7 + P[0].Z); 
            for (int n = 2; n < P.Count; n++) k = k.Append(P[n]);
        }
        foreach (var c in JsonDocument.Parse(File.ReadAllText("data/carteles.json")).RootElement.EnumerateArray())
        {
            var s = TruckLib.ScsMap.Sign.Add(m, new(F(c, "x"), Altura(F(c, "x"), F(c, "z")), F(c, "z")), "ibe_14004", "sign_templ." + c.GetProperty("plantilla").GetString()); var d = H(c);
            s.Node.Rotation = Quaternion.CreateFromAxisAngle(Vector3.UnitY, MathF.Atan2(-d.X, -d.Z)); s.ViewDistance = 500;
        }
        foreach (var l in File.ReadAllLines("data/poblaciones.csv").Skip(1).Where(l => l.Length > 0)) { var c = l.Split(';'); Poblacion(c[0], c[1], c[2], float.Parse(c[3], System.Globalization.CultureInfo.InvariantCulture)); }
        Console.WriteLine($"tramo vestido: {i} edificios y {v.GetProperty("farolas").GetArrayLength()} farolas, {v.GetProperty("objetos").GetArrayLength()} objetos, {v.GetProperty("curvas").GetArrayLength()} curvas, {JsonDocument.Parse(File.ReadAllText("data/carteles.json")).RootElement.GetArrayLength()} carteles");
    }

    public void Terreno(string fichero)
    {
        if (Sin("losetas")) return;
        using var b = new BinaryReader(File.OpenRead(fichero)); int n = b.ReadInt32(), orillas = 0;
        for (int k = 0; k < n; k++)
        {
            float x = b.ReadSingle(), y = b.ReadSingle(), z = b.ReadSingle(); b.ReadSingle(); int largo = b.ReadInt32(), paso = b.ReadInt32(), filas = b.ReadInt32(), cols = b.ReadInt32();
            // los dos nodos a la misma altura: el largo queda exacto y la rejilla tambien; la forma la dan los vertices
            float ancho = filas == 9 ? 47 : 207; var t = Terrain.Add(m, new(x, y, z), new(x, y, z - largo), Clases[0].suelo, ancho, ancho);
            t.StepSize = paso == 4 ? StepSize.Meters4 : StepSize.Meters16; t.AdaptiveTessellation = paso == 32; t.Boundary = false;       /* si no, cada borde de loseta es un muro invisible y el camion se queda clavado en la carretera */ bool orilla = MathF.Max(MathF.Abs(x + 50605), MathF.Abs(z - 49150)) < 1000; if (orilla) orillas++;      // alrededor de La Estanca no hay relieve que tape: si la loseta deja de verse, se ve el cielo
            t.ViewDistance = (ushort)(orilla ? 2100 : paso == 4 ? 600 : paso == 16 ? 950 : 1500); t.Recalculate();
            var lados = new[] { t.Right.Terrain, t.Left.Terrain }; Vector3 lo = new(1e9f), hi = new(-1e9f), o = t.Node.Position;
            foreach (var s in lados)
            {
                s.Noise = TerrainNoise.Percent0; 
                if (s.QuadData.Cols != cols || s.QuadData.Rows != filas) throw new InvalidDataException($"loseta de {largo} m: rejilla {s.QuadData.Cols}x{s.QuadData.Rows}, calculada {cols}x{filas}");
                for (int c = 0; c <= cols; c++) for (int f = 0; f <= filas; f++)
                {
                    Vector3 v = new(b.ReadSingle(), b.ReadSingle(), b.ReadSingle()), nn = new(b.ReadSingle(), b.ReadSingle(), b.ReadSingle());
                    s.QuadData.Offsets.Add(new() { X = (ushort)c, Y = (ushort)f, Data = v }); s.QuadData.Normals.Add(new() { X = (ushort)c, Y = (ushort)f, Data = nn });
                    lo = Vector3.Min(lo, o + v); hi = Vector3.Max(hi, o + v);
                }
            }
            foreach (var (s, lado) in new[] { (t.Right, 0), (t.Left, 1) }) { Suelos(s.Terrain.QuadData, b.ReadBytes(filas * cols * 3)); Vegetacion(s.Vegetation, b.ReadByte(), 0, ancho); }
            if (Sin("vertices")) foreach (var s in lados) { s.QuadData.Offsets.Clear(); s.QuadData.Normals.Clear(); }
            if (Sin("brocha")) foreach (var s in lados) for (int q = 0; q < s.QuadData.Quads.Count; q++) s.QuadData.Quads[q] = new TerrainQuad();
            Comun.Caja(t, lo, hi);
        }
        Console.WriteLine($"terreno: {n} losetas, {orillas} con vista larga por La Estanca");
    }
}
