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
    static readonly string[] Suelo = ["dlc_it_32", "ibe_09"];         // hierba seca y, en las cuestas, tierra

    // BA11_SIN=losetas,relieve,brocha: quita partes para buscar la causa de un cierre del juego (solo pruebas)
    public static bool Sin(string que) => (Environment.GetEnvironmentVariable("BA11_SIN") ?? "").Split(',').Contains(que);

    static Vector3 V(JsonElement e) => new(e[0].GetSingle(), e[1].GetSingle(), e[2].GetSingle());
    static Quaternion Giro(Vector3 v) => Quaternion.CreateFromYawPitchRoll(MathF.Atan2(-v.X, -v.Z), MathF.Asin(v.Y / v.Length()), 0);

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
            (p.Variant, p.Look) = Aspecto.TryGetValue(tok, out var a) ? a : ("default", "1_ibe");
            foreach (var n in p.PrefabNodes) n.Terrain.Size = 0;
            if (Esquinas.TryGetValue(tok, out var esq)) for (int k = 0; k < esq.Length; k++) (p.PrefabNodes[k].Model, p.PrefabNodes[k].Look, p.PrefabNodes[k].Variant) = (esq[k], "1_ibe", "default");
            for (int k = 0; k < nodos.Length; k++)
                if (Vector3.Distance(p.Nodes[k].Position, nodos[(p.Origin + k) % nodos.Length]) > .3f) throw new InvalidDataException($"{nombre}: orden de nodos equivocado con origen {p.Origin}");
            foreach (var c in p.SlaveItems.OfType<Company>())
            {
                c.CompanyName = "casa_olivera"; c.CityName = "ba11_alcaniz";
                // como SCS: primero los puntos de carga (LoadPoint), luego facil, medio y dificil, y sin limite de largo
                var l = c.SpawnPoints.ToList(); foreach (var q in l) { if (q.Type == CompanySpawnPointType.Trailer) q.Type = CompanySpawnPointType.LoadPoint; q.TrailerLength = 0; }
                l = [.. l.OrderBy(q => q.Type == CompanySpawnPointType.LoadPoint ? 0 : (int)q.Type)];
                for (int k = 0; k < l.Count; k++) c.SpawnPoints[k] = l[k];
            }
            if (Sin("servicios")) foreach (var x in p.SlaveItems.ToList()) m.Delete((MapItem)x);
            piezas[nombre] = (p, nodos);
        }
    }

    public void Carreteras(Prefab salida)
    {
        Piezas(); var giros = new List<(INode n, Vector3 d)>(); int distintas = 0;
        foreach (var e in j.GetProperty("enlaces").EnumerateArray())
        {
            string via = e.GetProperty("via").GetString(), de = e.GetProperty("de").GetString(), a = e.GetProperty("a").GetString();
            if (Sin($"{de}-{a}")) continue;
            var P = e.GetProperty("nodos").EnumerateArray().Select(V).ToList(); var D = e.GetProperty("rumbos").EnumerateArray().Select(V).ToList(); var T = e.GetProperty("trozos").EnumerateArray().ToList();
            var l = new List<Road>();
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
                var r = l[i]; r.Right.Look = "1_ibe"; r.Right.Variant = "broken"; r.Right.LeftEdge = r.Right.RightEdge = "ibe_sh_15";
                r.Resolution = RoadResolution.Normal; r.Recalculate(); bool aire = T[i].GetProperty("aire").GetBoolean();
                foreach (var (t, lado) in new[] { (r.Right.Terrain, "der"), (r.Left.Terrain, "izq") })
                {
                    t.Noise = TerrainNoise.Percent0; t.QuadData.BrushMaterials = [new(Suelo[0])]; t.Size = aire && !Sin("aire") ? 0 : 17; t.CalculateQuadGrid(r.Resolution, r.Length);
                    if (aire || Sin("relieve")) continue;
                    var v = T[i].GetProperty(lado); var nn = T[i].GetProperty("n" + lado); int cols = v.GetArrayLength() - 1;
                    if (t.QuadData.Cols != cols || t.QuadData.Rows != 6) { distintas++; Console.WriteLine($"rejilla distinta en {via} {de}-{a}: {t.QuadData.Cols}x{t.QuadData.Rows}, calculada {cols}x6, largo {r.Length}"); continue; }
                    for (int c = 0; c <= cols; c++) for (int k = 0; k < 6; k++)
                    { t.QuadData.Offsets.Add(new() { X = (ushort)c, Y = (ushort)(k + 1), Data = V(v[c][k]) }); t.QuadData.Normals.Add(new() { X = (ushort)c, Y = (ushort)(k + 1), Data = V(nn[c][k]) }); }
                }
                for (float t = 0; t < 1; t += .25f) Eje.Add(Vector3.Lerp(r.Node.Position, r.ForwardNode.Position, t));
            }
            Vias.Add((via, de, a, l));
        }
        Console.WriteLine($"red: {piezas.Count} piezas y {Vias.Sum(v => v.trozos.Count)} carreteras en {Vias.Count} tramos; rejillas distintas {distintas}");
    }

    // el orden de los nodos cambia con el origen: se busca por posicion
    static INode Nodo((Prefab p, Vector3[] nodos) q, int i) => q.p.Nodes.MinBy(n => Vector3.Distance(n.Position, q.nodos[i]));
    public float Altura(float x, float z) => Eje.MinBy(e => Vector2.Distance(new(e.X, e.Z), new(x, z))).Y;

    public void Terreno(string fichero)
    {
        if (Sin("losetas")) return;
        using var b = new BinaryReader(File.OpenRead(fichero)); int n = b.ReadInt32();
        for (int k = 0; k < n; k++)
        {
            float x = b.ReadSingle(), y = b.ReadSingle(), z = b.ReadSingle(); b.ReadSingle(); int largo = b.ReadInt32(), paso = b.ReadInt32(), filas = b.ReadInt32(), cols = b.ReadInt32();
            // los dos nodos a la misma altura: el largo queda exacto y la rejilla tambien; la forma la dan los vertices
            float ancho = filas == 9 ? 47 : 207; var t = Terrain.Add(m, new(x, y, z), new(x, y, z - largo), Suelo[0], ancho, ancho);
            t.StepSize = paso == 4 ? StepSize.Meters4 : StepSize.Meters16; t.AdaptiveTessellation = paso == 32; t.ViewDistance = (ushort)(paso == 4 ? 600 : paso == 16 ? 950 : 1500); t.Recalculate();
            var lados = new[] { t.Right.Terrain, t.Left.Terrain }; Vector3 lo = new(1e9f), hi = new(-1e9f), o = t.Node.Position;
            foreach (var s in lados)
            {
                s.Noise = TerrainNoise.Percent0; s.QuadData.BrushMaterials = [new(Suelo[0]), new(Suelo[1])];
                if (s.QuadData.Cols != cols || s.QuadData.Rows != filas) throw new InvalidDataException($"loseta de {largo} m: rejilla {s.QuadData.Cols}x{s.QuadData.Rows}, calculada {cols}x{filas}");
                for (int c = 0; c <= cols; c++) for (int f = 0; f <= filas; f++)
                {
                    Vector3 v = new(b.ReadSingle(), b.ReadSingle(), b.ReadSingle()), nn = new(b.ReadSingle(), b.ReadSingle(), b.ReadSingle());
                    s.QuadData.Offsets.Add(new() { X = (ushort)c, Y = (ushort)f, Data = v }); s.QuadData.Normals.Add(new() { X = (ushort)c, Y = (ushort)f, Data = nn });
                    lo = Vector3.Min(lo, o + v); hi = Vector3.Max(hi, o + v);
                }
            }
            foreach (var s in lados) for (int c = 0; c < cols; c++) for (int f = 0; f < filas; f++)
            { var q = new TerrainQuad { MainMaterial = (TruckLib.Nibble)b.ReadByte() }; s.QuadData.Quads[f * cols + c] = q; }
            if (Sin("vertices")) foreach (var s in lados) { s.QuadData.Offsets.Clear(); s.QuadData.Normals.Clear(); }
            if (Sin("brocha")) foreach (var s in lados) for (int q = 0; q < s.QuadData.Quads.Count; q++) s.QuadData.Quads[q] = new TerrainQuad();
            Comun.Caja(t, lo, hi);
        }
        Console.WriteLine($"terreno: {n} losetas");
    }
}
