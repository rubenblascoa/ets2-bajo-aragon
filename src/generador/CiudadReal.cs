using BlinkerType = TruckLib.Models.Ppd.BlinkerType;
using System.Globalization;
using System.Numerics;
using System.Text;
using System.Text.Json;
using TruckLib;
using TruckLib.Models.Ppd;
using TruckLib.ScsMap;

// Alcañiz a tamaño real: cruces propios (GPS y trafico), carreteras invisibles, suelo que sostiene las ruedas y modelos.
// Datos: data/ciudad_1a1.json (donde y con que giro va) y salida/replica (scripts/replica). Las piezas se ven por la malla del suelo, no por el cruce.
class CiudadReal
{
    readonly JsonElement red; readonly float cos, sin, tx, tz, baja; readonly Quaternion giro; readonly string dir;
    const float Unico = 1.7f;                                        // el juego no deja centrar el carril en el eje: en sentido unico se corre el eje a la izquierda
    static float N(JsonElement e) => e.GetSingle();
    // El circuito de MotorLand es otra instancia, con su carpeta (salida/circuito, scripts/circuito): mismos metros y giro que la ciudad, otro terreno y otro borde
    readonly bool circuito; readonly string sufijo, salidas; float[,] lejos; float lx, ly, ancho;
    float Fuera(float e, float n) { if (!circuito) return Borde(e, n); int i = (int)MathF.Round((e - lx) / 4), j = (int)MathF.Round((n - ly) / 4); return i < 0 || j < 0 || i >= lejos.GetLength(1) || j >= lejos.GetLength(0) ? 9999 : 1300 + lejos[j, i] - ancho; }
    public CiudadReal(string dir)
    {
        circuito = File.Exists(Path.Combine(dir, "distancia.bin")); sufijo = circuito ? "_circuito" : ""; salidas = circuito ? "data/salida_circuito.json" : "data/salidas_ciudad.json";
        if (circuito) { using var r = new BinaryReader(File.OpenRead(Path.Combine(dir, "distancia.bin"))); int ny = r.ReadInt32(), nx = r.ReadInt32(); lx = r.ReadSingle(); ly = r.ReadSingle(); ancho = r.ReadSingle(); lejos = new float[ny, nx]; for (int j = 0; j < ny; j++) for (int i = 0; i < nx; i++) lejos[j, i] = r.ReadSingle(); }
        this.dir = dir; red = JsonDocument.Parse(File.ReadAllText(Path.Combine(dir, "red_ciudad.json"))).RootElement; var c = JsonDocument.Parse(File.ReadAllText("data/ciudad_1a1.json")).RootElement;
        double g = c.GetProperty("giro").GetDouble() * Math.PI / 180; cos = (float)Math.Cos(g); sin = (float)Math.Sin(g); tx = N(c.GetProperty("x")); tz = N(c.GetProperty("z")); baja = N(c.GetProperty("baja")); giro = Quaternion.CreateFromAxisAngle(Vector3.UnitY, (float)-g);
    }
    // de metros reales (este, norte) a la direccion y al punto del juego
    Vector3 Dir(float e, float n) => new(cos * e + sin * n, 0, sin * e - cos * n);
    Vector3 Dir(JsonElement d) => Dir(N(d[0]), N(d[1]));
    Vector3 Pun(JsonElement p) => Dir(N(p[0]), N(p[1])) + new Vector3(tx, N(p[2]) - baja, tz);
    static Quaternion Rumbo(Vector3 d) => Quaternion.CreateFromAxisAngle(Vector3.UnitY, MathF.Atan2(-d.X, -d.Z));
    static int[] Ocho(IEnumerable<int> v, int n) { var a = v.ToList(); if (a.Count > n) throw new InvalidDataException($"{a.Count} lineas donde caben {n}"); while (a.Count < n) a.Add(-1); return [.. a]; }

    readonly Dictionary<(string, int), Vector3> corre = [];           // bocas de calles de sentido unico
    static Vector3 Izq(Vector3 d) => new Vector3(d.Z, 0, -d.X) * Unico;
    void Corridas()
    {
        if (corre.Count == 0) foreach (var v in red.GetProperty("vias").EnumerateArray().Where(v => v.GetProperty("un").GetInt32() > 0))
        {
            var D = v.GetProperty("d").EnumerateArray().Select(Dir).ToList();
            if (v.GetProperty("a").GetString() is { } a) corre[(a, v.GetProperty("na").GetInt32())] = Izq(D[0]); if (v.GetProperty("b").GetString() is { } b) corre[(b, v.GetProperty("nb").GetInt32())] = Izq(D[^1]);
        }
    }

    // Puntos de repostaje que cuelgan de un cruce (scripts/replica/gasolineras.py): van en el fichero de la pieza y en el mapa
    List<JsonElement> gasolineras; int repostar;
    List<(Vector3 p, Vector3 d)> Surtidores(string t) => (gasolineras ??= [.. JsonDocument.Parse(File.ReadAllText(Path.Combine(dir, "gasolineras.json"))).RootElement.EnumerateArray()])
        .Where(g => g.GetProperty("pieza").GetString() == t).Select(g => (Pun(g.GetProperty("p")), Dir(g.GetProperty("d")))).ToList();
    // Talleres, garaje, aparcamiento y empresas (scripts/replica/servicios.py): igual que el repostaje, cuelgan del cruce mas cercano
    record Punto(string servicio, string empresa, SpawnPointType tipo, string pieza, Vector3 p, Vector3 d);
    List<Punto> puntos; List<Punto> Servicios(string t) => (puntos ??= [.. JsonDocument.Parse(File.ReadAllText(Path.Combine(dir, "servicios.json"))).RootElement.EnumerateArray().Select(g => new Punto(g.GetProperty("servicio").GetString(), g.GetProperty("empresa").GetString(),
        Enum.Parse<SpawnPointType>(g.GetProperty("tipo").GetString()), g.GetProperty("pieza").GetString(), Pun(g.GetProperty("p")), Dir(g.GetProperty("d"))))]).Where(q => q.pieza == t).ToList();
    const string Lugar = "ba11_alcaniz";
    void Colocar(Map m, Prefab p, string t)
    {
        var L = Servicios(t); if (L.Count == 0) return; var libres = L.ToList(); var emp = L[0].empresa;
        void Pon(INode n, params SpawnPointType[] que) { var q = libres.First(x => que.Contains(x.tipo)); libres.Remove(q); n.Position = q.p; n.Rotation = Rumbo(q.d); }
        foreach (var i in p.SlaveItems.Select(s => m.MapItems[s.Uid]).ToList()) switch (i)
        {
            case Company c:
                c.CompanyName = emp; c.CityName = Lugar; Pon(c.Node, SpawnPointType.CompanyPoint);
                var S = c.SpawnPoints.ToList(); foreach (var q in S) { Pon(q.Node, q.Type switch { CompanySpawnPointType.UnloadEasy => SpawnPointType.UnloadEasy, CompanySpawnPointType.UnloadMedium => SpawnPointType.UnloadMedium, CompanySpawnPointType.UnloadHard => SpawnPointType.UnloadHard, _ => SpawnPointType.Trailer }); if (q.Type == CompanySpawnPointType.Trailer) q.Type = CompanySpawnPointType.LoadPoint; q.TrailerLength = 0; }
                S = [.. S.OrderBy(q => q.Type == CompanySpawnPointType.LoadPoint ? 0 : (int)q.Type)]; for (int k = 0; k < S.Count; k++) c.SpawnPoints[k] = S[k]; break;      // en el orden de SCS
            case Garage g: g.CityName = Lugar; Pon(g.Node, g.IsBuyPoint ? SpawnPointType.BuyPoint : SpawnPointType.GaragePoint); foreach (var n in g.TrailerSpawnPoints) Pon(n, SpawnPointType.TrailerSpawn); break;
            case FuelPump f:                                          // SCS pone un Service normal, no el FuelPump de TruckLib (ba11 servicios)
                var o = L.First(x => x.tipo == SpawnPointType.GasStation); libres.Remove(o); m.Delete(f); var s = PrefabSlaveItem.Add<Service>(m, p, o.p); s.ServiceType = ServiceType.GasStation; s.Node.Rotation = Rumbo(o.d); s.Node.ForwardItem = s; break;
            case Service v: Pon(v.Node, v.ServiceType switch { ServiceType.Parking => SpawnPointType.Parking, ServiceType.ServiceStation => SpawnPointType.ServiceStation, _ => throw new InvalidDataException($"servicio sin prever: {v.ServiceType}") }); break;
        }
        if (libres.Count > 0) throw new InvalidDataException($"{t}: puntos sin colocar: {string.Join(", ", libres.Select(q => q.tipo))}"); Console.WriteLine($"{(circuito ? "circuito" : "ciudad")}: {L[0].servicio} en {t}, {L.Count} puntos");
    }
    public PrefabDescriptor Pieza(JsonElement z)
    {
        var o = Pun(z.GetProperty("centro")); var d = new PrefabDescriptor(); var C = z.GetProperty("curvas").EnumerateArray().ToList(); var B = z.GetProperty("nodos").EnumerateArray().ToList();
        int[] L(JsonElement c, string k) => [.. c.GetProperty(k).EnumerateArray().Select(x => x.GetInt32())]; string T(int i) => C[i].GetProperty("t").GetString(); int K(int i) => C[i].GetProperty("k") is { ValueKind: JsonValueKind.Number } k ? k.GetInt32() : -1;
        for (int i = 0; i < B.Count; i++)
        {
            var n = new ControlNode { Position = Pun(B[i].GetProperty("p")) - o + corre.GetValueOrDefault((z.GetProperty("t").GetString(), i)), Direction = Dir(B[i].GetProperty("d")), TerrainPoints = [] };
            n.InputLines = Ocho(Enumerable.Range(0, C.Count).Where(c => T(c) == "e" && K(c) == i), 8); n.OutputLines = Ocho(Enumerable.Range(0, C.Count).Where(c => T(c) == "s" && K(c) == i), 8); d.Nodes.Add(n);
        }
        for (int i = 0; i < C.Count; i++)
        {
            var c = C[i]; int[] sig = L(c, "sig"), ant = L(c, "ant"); int luz = c.GetProperty("luz").GetInt32();
            var v = new NavCurve { Name = $"l{i}", StartPosition = Pun(c.GetProperty("p")) - o, EndPosition = Pun(c.GetProperty("q")) - o, StartRotation = Rumbo(Dir(c.GetProperty("dp"))), EndRotation = Rumbo(Dir(c.GetProperty("dq"))), Length = N(c.GetProperty("L")), NextLines = Ocho(sig, 4), PreviousLines = Ocho(ant, 4),
                CountNext = (uint)sig.Length, CountPrevious = (uint)ant.Length, SemaphoreId = -1, NewData1Id = (uint)(T(i) == "e" ? B.Count + K(i) : Math.Max(0, K(i))), AllowedVehicles = AllowedVehicles.AllVehicles, Blinker = luz == 3 ? BlinkerType.RightBlinker : luz == 4 ? BlinkerType.LeftBlinker : BlinkerType.NoBlinker, PriorityModifier = (Nibble)(byte)c.GetProperty("prio").GetInt32() };
            v.LeadsToNodes = ((byte)c.GetProperty("a").GetInt32(), 1, (byte)c.GetProperty("de").GetInt32(), 1); d.NavCurves.Add(v);
        }
        foreach (var x in z.GetProperty("cortes").EnumerateArray()) d.Intersections.Add(new Intersection { CurveId = x[0].GetUInt32(), Position = N(x[1]), Radius = N(x[2]), Flags = new FlagField(x[3].GetUInt32()) });
        // dibujo en el mapa: cada boca unida al centro; un punto admite 6 vecinos
        int nb = B.Count, centros = (nb + 3) / 5; int[] Seis(IEnumerable<int> v) { var a = v.ToList(); while (a.Count < 6) a.Add(0); return [.. a]; }
        for (int i = 0; i < nb; i++) d.MapPoints.Add(new MapPoint { Position = d.Nodes[i].Position, Neighbours = Seis([nb + Math.Min(i / 5, centros - 1)]), RoadSize = RoadSize.OneLane, Outline = true });
        for (int k = 0; k < centros; k++) d.MapPoints.Add(new MapPoint { Position = new(k * .5f, 0, 0), Neighbours = Seis(Enumerable.Range(0, nb).Where(i => Math.Min(i / 5, centros - 1) == k).Concat(k > 0 ? [nb + k - 1] : []).Concat(k < centros - 1 ? [nb + k + 1] : [])), RoadSize = RoadSize.OneLane, Outline = true, ExtValue = 255 });
        foreach (var g in Surtidores(z.GetProperty("t").GetString())) d.SpawnPoints.Add(new SpawnPoint { Position = g.p - o, Rotation = Rumbo(g.d), Type = SpawnPointType.GasStation });
        foreach (var q in Servicios(z.GetProperty("t").GetString())) d.SpawnPoints.Add(new SpawnPoint { Position = q.p - o, Rotation = Rumbo(-q.d), Type = q.tipo });      // en el fichero, media vuelta respecto al mapa (PrefabCreator de TruckLib)
        d.Unknown.AddRange(Nudos(d)); return d;
    }

    // Tabla del GPS: un nudo por boca y otro por cada linea que se bifurca. Cada enlace: destino, metros y lineas que recorre (8 como mucho)
    public static List<uint[]> Nudos(PrefabDescriptor d)
    {
        int nb = d.Nodes.Count; var C = d.NavCurves; int S(int c) => C[c].NextLines.Count(x => x >= 0); 
        var sale = new Dictionary<int, int>(); for (int i = 0; i < nb; i++) foreach (var x in d.Nodes[i].OutputLines) if (x >= 0) sale[x] = i;
        var ia = Enumerable.Range(0, C.Count).Where(c => S(c) > 1).ToList(); var R = new List<uint[]>();
        (int a, float l, List<int> c) Sigue(int c)
        {
            var v = new List<int>(); float l = 0;
            while (true) { v.Add(c); l += C[c].Length; if (sale.TryGetValue(c, out var b)) return (b, l, v); if (ia.IndexOf(c) is var k and >= 0) return (nb + k, l, v); if (v.Count == 8) { ia.Add(c); return (nb + ia.Count - 1, l, v); } if (S(c) == 0) return (-1, l, v); c = C[c].NextLines.First(x => x >= 0); }
        }
        for (int n = 0; n < nb + ia.Count; n++)
        {
            var E = (n < nb ? d.Nodes[n].InputLines.Where(x => x >= 0) : C[ia[n - nb]].NextLines.Where(x => x >= 0))
                .Select(Sigue).Where(x => x.a >= 0).ToList(); if (E.Count > 8) throw new InvalidDataException("mas de 8 enlaces en un nudo del GPS");
            using var m = new MemoryStream(); using var w = new BinaryWriter(m); w.Write((byte)(n < nb ? 0 : 1)); w.Write((ushort)(n < nb ? n : ia[n - nb])); w.Write((byte)E.Count);
            for (int k = 0; k < 8; k++) { var (a, l, c) = k < E.Count ? E[k] : (65535, float.MaxValue, []); w.Write((ushort)a); w.Write(l); w.Write((byte)c.Count); for (int q = 0; q < 8; q++) w.Write((ushort)(q < c.Count ? c[q] : 65535)); }
            w.Flush(); var b = m.ToArray(); R.Add([.. Enumerable.Range(0, b.Length / 4).Select(i => BitConverter.ToUInt32(b, i * 4))]);
        }
        return R;
    }

    // Mi tabla del GPS contra la que trae cada pieza del juego. Uso: ba11 nudos <juego>
    public static void Comprobar(string juegoDir)
    {
        using var j = new Juego(juegoDir); int bien = 0, total = 0, fallo = 0; var mal = new List<string>();
        static string Ver(List<uint[]> L, int nb) => string.Join("\n", L.Select(u => { var r = new BinaryReader(new MemoryStream([.. u.SelectMany(BitConverter.GetBytes)])); int t = r.ReadByte(), e = r.ReadUInt16(), n = r.ReadByte(); return $"{t}/{e}:" + string.Join(" ", Enumerable.Range(0, n).Select(_ => { int a = r.ReadUInt16(); r.ReadSingle(); int c = r.ReadByte(); return (a < nb ? $"boca{a}" : $"linea{BitConverter.ToUInt16([.. BitConverter.GetBytes(L[a][0]).Skip(1).Take(2)])}") + "[" + string.Join(",", Enumerable.Range(0, 8).Select(_ => r.ReadUInt16()).ToArray().Take(c)) + "]"; }).Order()); }).Order());
        foreach (var ppd in j.Unidades.Where(u => u.Key.StartsWith("prefab_model ")).Select(u => Juego.Campo(u.Value, "prefab_desc")).Where(r => r != null && r.Contains("/cross") && j.Existe(r)).Distinct())
        {
            PrefabDescriptor d; try { d = PrefabDescriptor.Open(ppd, j.Con(ppd)); } catch { continue; } if (d.Version != 24 || d.Unknown.Count == 0) continue; total++;
            try { if (Ver(Nudos(d), d.Nodes.Count) == Ver(d.Unknown, d.Nodes.Count)) bien++; else mal.Add(ppd); } catch (Exception x) { fallo++; if (fallo < 3) Console.WriteLine($"{ppd}: {x.GetType().Name} {x.Message} {x.StackTrace.Split((char)10)[0]}"); }
        }
        Console.WriteLine($"tabla del GPS en cruces del juego: {bien} iguales de {total}; {fallo} sin calcular; distintas p. ej. {string.Join(" ", mal.Take(3))}");
    }

    // Ficheros del mod: descriptores, un modelo minimo escondido bajo el suelo y las definiciones de cruces y carreteras
    // Un suelo de asfalto por cada clase de campo: el material del juego, tal cual, con otra sustancia. Se saca del juego de quien compila; no va en el repositorio
    static void Firmes(string juegoDir, string mod)
    {
        using var j = new Juego(juegoDir); var K = JsonDocument.Parse(File.ReadAllText("salida/relieve.json")).RootElement.GetProperty("clases"); var w = Directory.CreateDirectory(Path.Combine(mod, "material", "terrain", "ba11")).FullName; var def = new StringBuilder("SiiNunit\n{\n"); int n = 0;
        foreach (var c in K.EnumerateArray())
        {
            var b = j.Unidades["material_def terrain_mat." + c[0].GetString()]; var ruta = Juego.Campo(b, "path"); var t = Encoding.UTF8.GetString(j.Con(ruta).Extract(ruta)[0]); var s = System.Text.RegularExpressions.Regex.Replace(t, "substance\\s*:\\s*\"[^\"]*\"", "substance : \"road\"");
            if (!s.Contains("substance : \"road\"")) throw new InvalidDataException($"{ruta}: no declara sustancia"); if (System.Text.RegularExpressions.Regex.IsMatch(s, "source\\s*:\\s*\"[^/]")) throw new InvalidDataException($"{ruta}: textura con ruta relativa");
            File.WriteAllText(Path.Combine(w, $"s{n}.mat"), s, new UTF8Encoding(false)); var col = System.Text.RegularExpressions.Regex.Match(b, "color:\\s*(\\([^)]*\\))"); def.Append($"material_def : terrain_mat.ba11_s{n}\n{{\n\tpath: \"/material/terrain/ba11/s{n}.mat\"\n{(col.Success ? $"\tcolor: {col.Groups[1].Value}\n" : "")}\tname: \"ba11 firme {n}\"\n}}\n\n"); n++;
        }
        // El agua de La Estanca: la de lago del juego con el verde azulado de la ortofoto; la 182 es agua turbia y se ve marron
        var bl = j.Unidades["material_def terrain_mat.167"]; var ra = Juego.Campo(bl, "path"); var ag = Encoding.UTF8.GetString(j.Con(ra).Extract(ra)[0]);
        foreach (var (campo, color) in new[] { ("water_near_color", "{ 0.012 , 0.048 , 0.046 }"), ("water_horizon_color", "{ 0.10 , 0.20 , 0.30 }") }) { var r = new System.Text.RegularExpressions.Regex(campo + "\\s*:\\s*\\{[^}]*\\}"); if (r.Count(ag) != 1) throw new InvalidDataException($"{ra}: falta {campo}"); ag = r.Replace(ag, $"{campo} : {color}"); }
        File.WriteAllText(Path.Combine(w, "agua.mat"), ag, new UTF8Encoding(false)); def.Append("material_def : terrain_mat.ba11_agua\n{\n\tpath: \"/material/terrain/ba11/agua.mat\"\n\tname: \"ba11 agua\"\n}\n\n");
        File.WriteAllText(Path.Combine(Directory.CreateDirectory(Path.Combine(mod, "def", "world")).FullName, "terrain_material.ba11.sii"), def.Append("}\n").ToString(), new UTF8Encoding(false)); Console.WriteLine($"ciudad: {n} suelos de asfalto para las ruedas");
    }
    public void Ficheros(string juegoDir, string mod)
    {
        if (!circuito) Firmes(juegoDir, mod);
        Servicios(""); int ne = 0; foreach (var c in puntos.Where(q => q.tipo == SpawnPointType.CompanyPoint))      // alta de cada empresa: sin esto no salen cargas
        { var f = Directory.CreateDirectory(Path.Combine(mod, "def", "company", c.empresa, "editor")).FullName; File.WriteAllText(Path.Combine(f, Lugar + ".sii"), $"SiiNunit\n{{\ncompany_def : .ba11_{(circuito ? "c" : "e")}{++ne} {{\n\tcity: {Lugar}\n\tprefab: {c.pieza}\n}}\n}}\n", new UTF8Encoding(false)); }
        Corridas(); var p2 = Directory.CreateDirectory(Path.Combine(mod, "prefab2", "ba11")).FullName; var def = new StringBuilder("SiiNunit\n{\n"); int n = 0;
        foreach (var z in red.GetProperty("piezas").EnumerateArray())
        {
            var t = z.GetProperty("t").GetString(); var d = Pieza(z); File.WriteAllBytes(Path.Combine(p2, t + ".ppd"), Descriptor.Escribir(d)); n++;
            var v = PrefabDescriptor.Load(File.ReadAllBytes(Path.Combine(p2, t + ".ppd"))); if (v.NavCurves.Count != d.NavCurves.Count || v.Nodes.Count != d.Nodes.Count || v.Unknown.Count != d.Unknown.Count) throw new InvalidDataException($"{t}: al releer no coincide");
            def.Append($"prefab_model : prefab.{t}\n{{\n\tname: \"{t}\"\n\tmodel_desc: \"/prefab2/ba11/vacio.pmd\"\n\tprefab_desc: \"/prefab2/ba11/{t}.ppd\"\n\tcategory: \"\"\n}}\n\n");
        }
        Modelos.Vacio(juegoDir, p2, "vacio"); var w = Directory.CreateDirectory(Path.Combine(mod, "def", "world")).FullName; var u8 = new UTF8Encoding(false); File.WriteAllText(Path.Combine(w, $"prefab.ba11{sufijo}.sii"), def.Append("}\n").ToString(), u8);
        var ch = new StringBuilder("SiiNunit\n{\n"); foreach (var x in JsonDocument.Parse(File.ReadAllText(Path.Combine(dir, "choque.json"))).RootElement.EnumerateArray())
        { var t = x.GetProperty("t").GetString(); ch.Append($"sign_model : sign.{t}\n{{\n\tsign_name: \"ba11 choque {t}\"\n\tmodel_desc: \"/model/sign/navigation/stand/stand_invisible_single.pmd\"\n\tmodel_coll: \"/model/ba11/{t}.pmc\"\n\tlook_name: \"default\"\n\tcategory: \"signs/es\"\n\tdynamic: false\n\tmass: 200\n\troad_model: false\n\tinstanced: false\n}}\n\n"); }
        File.WriteAllText(Path.Combine(w, $"sign.ba11_choque{sufijo}.sii"), ch.Append("}\n").ToString(), u8);
        if (circuito) { Console.WriteLine($"circuito: {n} cruces propios escritos y releidos"); return; }      // arboles y carreteras, los mismos que la ciudad
        var ab = Path.Combine(dir, "arboles.json"); if (File.Exists(ab))
        {   // la definicion apunta a los arboles del juego; de lejos usa su dibujo plano
            using var j = new Juego(juegoDir); var s = new StringBuilder("SiiNunit\n{\n"); foreach (var x in JsonDocument.Parse(File.ReadAllText(ab)).RootElement.GetProperty("modelos").EnumerateObject())
            {
                var v = x.Value.EnumerateArray().Select(q => q.GetString()).ToArray(); foreach (var q in v) if (!j.Existe(q)) throw new FileNotFoundException(q);
                s.Append($"model_def : model.{x.Name}\n{{\n\tmodel_desc: \"{v[0]}\"\n\tname: \"{x.Name}\"\n\tdynamic_lod_desc: 2\n\tdynamic_lod_dist: 2\n\tdynamic_lod_desc[0]: \"{v[1]}\"\n\tdynamic_lod_dist[0]: 40\n\tdynamic_lod_desc[1]: \"{v[2]}\"\n\tdynamic_lod_dist[1]: 110\n}}\n\n");
            }
            File.WriteAllText(Path.Combine(w, "model.ba11_arboles.sii"), s.Append("}\n").ToString(), u8);
        }
        // carreteras invisibles con el carril donde toca: el del juego va a 2,25 m del eje
        def = new("SiiNunit\n{\n"); foreach (var (t, o, dos) in new[] { ("ba11_v3", .45f, true), ("ba11_v0", 1.35f, true), ("ba11_v1", 1.7f, true), ("ba11_v2", Unico, false) })
            def.Append(string.Create(CultureInfo.InvariantCulture, $"road_look : road.{t}\n{{\n\tname: \"{t}\"\n\ttemplate_right: \"/road_template/blke/invis_road.pmd\"\n\tshoulder_space_left: -1.0\n\tshoulder_space_right: -1.0\n{(dos ? $"\tlanes_left[]: traffic_lane.slow_road\n\tlane_offsets_left[]: ({o - 2.25f:F2}, 0.0)\n" : "")}\tlanes_right[]: traffic_lane.slow_road\n\tlane_offsets_right[]: ({o - 2.25f:F2}, 0.0)\n\tinvisible: true\n}}\n\n"));
        File.WriteAllText(Path.Combine(w, "road_look.ba11.sii"), def.Append("}\n").ToString(), u8); Console.WriteLine($"{(circuito ? "circuito" : "ciudad")}: {n} cruces propios escritos y releidos");
    }

    /// <summary>Puntos del eje de todas sus calles, para apartar las montañas de fondo.</summary>
    public IEnumerable<Vector3> Ejes => red.GetProperty("vias").EnumerateArray().SelectMany(v => v.GetProperty("p").EnumerateArray()).Select(Pun);
    public void Poner(Map m, string juegoDir, Zona zona)
    {
        var P = new Dictionary<string, Prefab>(); int nr = 0, np = 0; float peor = 0; var Calles = new List<List<Road>>(); Corridas(); var antes = m.Nodes.Values.ToHashSet();
        foreach (var z in red.GetProperty("piezas").EnumerateArray())
        {
            var t = z.GetProperty("t").GetString(); var d = Pieza(z); var o = Pun(z.GetProperty("centro"));
            var gas = Surtidores(t);
            var p = Prefab.Add(m, o + d.Nodes[0].Position, t, d, Rumbo(d.Nodes[0].Direction)); p.Variant = "default"; p.Look = "default"; p.Boundary = false;
            Colocar(m, p, t); var serv = Servicios(t).Count > 0 ? [] : p.SlaveItems.Select(s => m.MapItems[s.Uid]).OfType<Service>().ToList(); if (serv.Count != gas.Count) throw new InvalidDataException($"{t}: {gas.Count} surtidores y {serv.Count} puntos de repostaje");
            for (int i = 0; i < gas.Count; i++) { serv[i].Node.Position = gas[i].p; serv[i].Node.Rotation = Rumbo(gas[i].d); repostar++; }
            // TruckLib solo gira bien las piezas cuya primera boca mira al este: aqui se pone cada boca en su punto y su rumbo
            for (int i = 0; i < d.Nodes.Count; i++) { p.Nodes[i].Position = o + d.Nodes[i].Position; p.Nodes[i].FreeRotation = true; p.Nodes[i].Rotation = Rumbo(d.Nodes[i].Direction); }
            for (int i = 0; i < d.Nodes.Count; i++) peor = Math.Max(peor, Vector3.Distance(p.Nodes[i].Position, o + d.Nodes[i].Position)); foreach (var n in p.PrefabNodes) n.Terrain.Size = 0; P[t] = p;
        }
        foreach (var v in red.GetProperty("vias").EnumerateArray())
        {
            var Q = v.GetProperty("p").EnumerateArray().Select(Pun).ToList(); var D = v.GetProperty("d").EnumerateArray().Select(Dir).ToList(); if (v.GetProperty("un").GetInt32() > 0) for (int i = 0; i < Q.Count; i++) Q[i] += Izq(D[i]); string a = v.GetProperty("a").GetString(), b = v.GetProperty("b").GetString(); int un = v.GetProperty("un").GetInt32();
            if (un < 0) throw new InvalidDataException("calle de sentido unico puesta al reves"); var tipo = un > 0 ? "ba11_v2" : N(v.GetProperty("o")) < 1f ? "ba11_v3" : N(v.GetProperty("o")) < 1.5f ? "ba11_v0" : "ba11_v1"; var l = new List<Road>();
            l.Add(a != null ? P[a].AppendRoad(v.GetProperty("na").GetUInt16(), Q[1], tipo) : Road.Add(m, Q[0], Q[1], tipo)); for (int i = 2; i < Q.Count; i++) l.Add(l[^1].Append(Q[i], tipo));
            foreach (var (c, q) in new[] { (a, Q[0]), (b, Q[^1]) }) if (c != null) peor = Math.Max(peor, P[c].Nodes.Min(n => Vector3.Distance(n.Position, q)));
            if (b != null) P[b].Nodes[v.GetProperty("nb").GetInt32()].Merge(l[^1].ForwardNode);
            for (int i = 0; i < Q.Count; i++)
            {
                var n = i < l.Count ? l[i].Node : l[^1].ForwardNode; bool boca = i == 0 && a != null || i == Q.Count - 1 && b != null; var s = Q[Math.Min(i + 1, Q.Count - 1)] - Q[Math.Max(i - 1, 0)]; float cuesta = boca ? 0 : MathF.Atan2(s.Y, new Vector2(s.X, s.Z).Length());
                n.FreeRotation = true; n.Rotation = Quaternion.CreateFromYawPitchRoll(MathF.Atan2(-D[i].X, -D[i].Z), cuesta, 0);
            }
            var aire = v.GetProperty("aire").EnumerateArray().Select(q => q.GetBoolean()).ToList(); if (aire.Count != l.Count) throw new InvalidDataException("puentes: no casan los tramos");
            for (int i = 0; i < l.Count; i++)
            {
                var r = l[i]; r.Right.Look = "default"; r.Right.Variant = "no_lanes"; r.Boundary = false; r.ShowInUiMap = true; r.AiVehicles = v.GetProperty("hw").GetString() != "raceway"; r.Resolution = RoadResolution.Normal;
                if (aire[i]) { if (un != 0) throw new InvalidDataException("puente de sentido unico: sin hacer"); Zona.Puente(r); np++; }
                r.Recalculate(); r.Left.Terrain.Size = r.Right.Terrain.Size = 0; nr++;
            }
            Calles.Add(l);
        }
        // las 8 salidas: la calle y la carretera de fuera comparten nodo. Manda el rumbo de fuera, que ya lleva su cuesta
        int unidas = 0, limites = 0; var L50 = JsonDocument.Parse(File.ReadAllText("data/velocidades.json")).RootElement.GetProperty("ciudad");
        foreach (var s in JsonDocument.Parse(File.ReadAllText(salidas)).RootElement.EnumerateObject())
        {
            var l = Calles[s.Value.GetProperty("calle").GetInt32()]; bool ini = s.Value.GetProperty("punta").GetString() == "a"; var mio = ini ? l[0].Node : l[^1].ForwardNode; var otro = antes.MinBy(n => Vector3.Distance(n.Position, mio.Position)); float d = Vector3.Distance(otro.Position, mio.Position);
            if (d > .3f) { if (Zona.Sin("salidas")) continue; throw new InvalidDataException($"{s.Name}: la carretera de fuera queda a {d:F2} m de la calle ({mio.Position} y {otro.Position})"); }
            var r = otro.Rotation; otro.Merge(mio); otro.FreeRotation = true; otro.Rotation = r; (ini ? l[0] : l[^1]).Recalculate(); unidas++;
            if (!circuito && L50.GetProperty(s.Name).GetInt32() is var lim && lim < 90) { var f = s.Value.GetProperty("fuera"); var h = -new Vector3(N(f[0]), 0, N(f[1])); Zona.Limitar(m, otro.Position + h * 6 + new Vector3(-h.Z, 0, h.X) * 6.4f, h, lim); }
        }
        // 50 en las calles; las travesias de la N-232 y la N-211 siguen a 90. Pasillos de hasta 5 trozos, como fuera
        var lims = JsonDocument.Parse(File.ReadAllText(Path.Combine(dir, "limites.json"))).RootElement.EnumerateArray().Select(x => x.ValueKind == JsonValueKind.Null ? 50 : x.GetInt32()).ToList();      // scripts/replica/senales.py: el mismo limite que la señal
        int cv = 0; foreach (var v in red.GetProperty("vias").EnumerateArray())
        {
            var l = Calles[cv++]; if (v.GetProperty("hw").GetString() is var hw && (hw.StartsWith("trunk") || hw == "raceway")) continue; float w = MathF.Max(3.5f, N(v.GetProperty("w")) / 2 + .5f), der = v.GetProperty("un").GetInt32() > 0 ? Unico : 0; var X = l.Select(r => r.Node).Append(l[^1].ForwardNode).Select(n => (p: n.Position, d: Vector3.Normalize(Vector3.Transform(-Vector3.UnitZ, n.Rotation) with { Y = 0 }))).ToList();
            for (int i = 0; i < X.Count - 1; i += 5)
            {
                int k = Math.Min(i + 5, X.Count - 1); var q = X.GetRange(i, k - i + 1).Select((x, j) => (p: x.p + x.d * (j == 0 && i == 0 ? -9 : j == 0 ? -.5f : i + j == X.Count - 1 ? 9 : 0), n: new Vector3(-x.d.Z, 0, x.d.X))).ToList();
                var z = TrafficArea.Add(m, [.. q.Select(x => x.p + x.n * (der + w)), .. q.AsEnumerable().Reverse().Select(x => x.p + x.n * (der - w))], $"limit_{lims[cv - 1]}"); Comun.Caja(z, 120); limites++;
            }
        }
        Console.WriteLine($"{(circuito ? "circuito" : "ciudad")}: {unidas} salidas unidas a las carreteras; {limites} pasillos con su limite; {repostar} puntos de repostaje");
        if (peor > .05f) throw new InvalidDataException($"una boca de cruce queda a {peor:F2} m de su sitio");
        int nm = 0, fuera = 0; foreach (var f in new[] { "colocacion.json", "suelo.json" }) foreach (var q in JsonDocument.Parse(File.ReadAllText(Path.Combine(dir, f))).RootElement.EnumerateArray())
        {
            if (Fuera(N(q.GetProperty("x")), -N(q.GetProperty("z"))) > (f == "suelo.json" ? 1400 : 1295)) { fuera++; continue; }
            var o = Model.Add(m, Dir(N(q.GetProperty("x")), -N(q.GetProperty("z"))) + new Vector3(tx, N(q.GetProperty("y")) - baja, tz), q.GetProperty("t").GetString(), "default", "default"); o.Node.Rotation = giro; o.ViewDistance = 1400; Comun.Caja(o, N(q.GetProperty("r")) + 10); nm++;
        }
        // choque de fachadas y troncos: el juego solo usa el .pmc de las senales, asi que va en senales invisibles, una por cuadro de 64 m
        int nc = 0; foreach (var q in JsonDocument.Parse(File.ReadAllText(Path.Combine(dir, "choque.json"))).RootElement.EnumerateArray())
        { var o = TruckLib.ScsMap.Sign.Add(m, Dir(N(q.GetProperty("x")), N(q.GetProperty("y"))) + new Vector3(tx, N(q.GetProperty("z")) - baja, tz), q.GetProperty("t").GetString(), ""); o.Node.Rotation = giro; Comun.Caja(o, N(q.GetProperty("r")) + 5); nc++; }
        Console.WriteLine($"{(circuito ? "circuito" : "ciudad")}: {nc} cuadros con choque");
        Console.WriteLine($"{(circuito ? "circuito" : "ciudad")}: {P.Count} cruces propios (error de encaje {peor * 1000:F0} mm), {nr} carreteras ({np} en puentes) y {nm} modelos"); Terreno(m, zona); zona.QuitarMuros([.. m.MapItems.Values.OfType<Road>().Where(r => !antes.Contains(r.Node)), .. P.Values]); Arboles(m, juegoDir); Mobiliario(m);
        // la ciudad se anade despues del repaso general: aqui recibe su pais y su caja
        foreach (var n in m.Nodes.Values.Except(antes)) n.ForwardCountry = n.BackwardCountry = 42; foreach (var i in m.MapItems.Values) if (i is Road or Prefab or Compound or Service or Garage or Company && !Comun.CajaBuena(i)) Comun.Caja(i, i is Compound ? 60 : i is Prefab ? 60 : 30);
    }

    // Coches aparcados, farolas, contenedores, bancos, señales... (scripts/replica/mobiliario.py). Cada uno trae sitio, rumbo (el -Z del modelo) y la normal del suelo
    void Mobiliario(Map m)
    {
        var f = Path.Combine(dir, "mobiliario.json"); if (!File.Exists(f)) return; var G = new Dictionary<(int, int), Compound>(); int k = 0;
        foreach (var o in JsonDocument.Parse(File.ReadAllText(f)).RootElement.EnumerateArray())
        {
            var p = Pun(o.GetProperty("p")); var F = Dir(o.GetProperty("f")); var u = o.GetProperty("u"); var arriba = Vector3.Normalize(Dir(N(u[0]), N(u[1])) + new Vector3(0, N(u[2]), 0)); var der = Vector3.Normalize(Vector3.Cross(F, arriba)); var atras = Vector3.Cross(der, arriba);
            var giro = Quaternion.CreateFromRotationMatrix(new Matrix4x4(der.X, der.Y, der.Z, 0, arriba.X, arriba.Y, arriba.Z, 0, atras.X, atras.Y, atras.Z, 0, 0, 0, 0, 1)); string t = o.GetProperty("t").GetString(), look = o.GetProperty("l").GetString(), var_ = o.GetProperty("v").GetString(); float caja = N(o.GetProperty("r")) + 2; k++;
            if (o.GetProperty("c").GetString() == "S") { var s = TruckLib.ScsMap.Sign.Add(m, p, t, o.TryGetProperty("m", out var pl) ? "sign_templ." + pl.GetString() : ""); s.Look = look; s.Variant = var_; s.Node.Rotation = giro; s.ViewDistance = 400; Comun.Caja(s, caja); continue; }
            if (t is "1097" or "1206" or "1068" or "1069" or "1070") { var c = Model.Add(m, p, t, var_, look); c.Node.Rotation = giro; c.ViewDistance = 250; Comun.Caja(c, caja); continue; }      // los que mueve el juego van sueltos, como en SCS
            var cg = ((int)MathF.Floor(p.X / 40), (int)MathF.Floor(p.Z / 40)); if (!G.TryGetValue(cg, out var gr)) { G[cg] = gr = Compound.Add(m, p); gr.ViewDistance = 250; }
            var q = Model.Add(gr, p, t, var_, look); q.Node.Rotation = giro; q.ViewDistance = 250; ((Node)q.Node).ForwardCountry = ((Node)q.Node).BackwardCountry = 42; Comun.Caja(q, caja);
        }
        Console.WriteLine($"{(circuito ? "circuito" : "ciudad")}: {k} objetos de calle, {G.Count} grupos");
    }

    // Un arbol del juego en el sitio de cada copa real. El tamano sale de la copa medida en la foto
    void Arboles(Map m, string juegoDir)
    {
        var f = Path.Combine(dir, "arboles.json"); if (!File.Exists(f)) return; using var j = new Juego(juegoDir); var r = JsonDocument.Parse(File.ReadAllText(f)).RootElement; var M = r.GetProperty("modelos").EnumerateObject().Select(x => (n: x.Name, v: Bulto(j, x.Value[0].GetString()))).ToList(); int k = 0; var S = new List<float>(); var G = new Dictionary<(int, int), Compound>();      // en grupos de 40 m: el juego avisa si hay miles de objetos sueltos a la vista
        foreach (var a in r.GetProperty("arboles").EnumerateArray())
        {
            if (Fuera(N(a[0]), N(a[1])) > 1295) continue;
            var L = M.Where(x => x.n[5] == "hpc"[a[4].GetInt32()]).ToList(); var (n, v) = L[(k * 7 + a[5].GetInt32()) % L.Count]; float e = Math.Clamp(N(a[3]) * 1.35f / v.X, .55f, 1.35f); S.Add(v.Y * e);
            var pa = Pun(a) - new Vector3(0, .1f, 0); var cg = ((int)MathF.Floor(pa.X / 40), (int)MathF.Floor(pa.Z / 40)); if (!G.TryGetValue(cg, out var gr)) { G[cg] = gr = Compound.Add(m, pa); gr.ViewDistance = 400; }
            var o = Model.Add(gr, pa, n, "default", "default"); o.Node.Rotation = Quaternion.CreateFromAxisAngle(Vector3.UnitY, N(a[5]) * MathF.PI / 180); o.Scale = new(e, e, e); o.ViewDistance = 400; ((Node)o.Node).ForwardCountry = ((Node)o.Node).BackwardCountry = 42; Comun.Caja(o, v.Y * e + 2); k++;
        }
        S.Sort(); Console.WriteLine($"{(circuito ? "circuito" : "ciudad")}: {k} arboles en su sitio, en {G.Count} grupos; alto de {S[S.Count / 20]:F1} a {S[S.Count * 19 / 20]:F1} m, el del medio {S[S.Count / 2]:F1}");
    }
    // Distancia al centro descontando lo que se alarga el borde al oeste (limite de data/ciudad_1a1.json, igual que tramos_geo.rad_l): menos de 1300, dentro
    static readonly float[][] Limite = JsonDocument.Parse(File.ReadAllText("data/ciudad_1a1.json")).RootElement.GetProperty("limite").EnumerateArray().Select(q => new[] { q[0].GetSingle(), q[1].GetSingle() }).ToArray();
    static float Borde(float este, float norte)
    {
        float g = MathF.Atan2(norte, -este) * 180 / MathF.PI; int i = 1; while (i < Limite.Length - 1 && Limite[i][0] < g) i++;
        float r = Limite[i - 1][1] + (Limite[i][1] - Limite[i - 1][1]) * Math.Clamp((g - Limite[i - 1][0]) / (Limite[i][0] - Limite[i - 1][0]), 0, 1); return MathF.Sqrt(este * este + norte * norte) - r + 1300;
    }
    // radio de copa y alto de un modelo del juego
    static Vector2 Bulto(Juego j, string pmd)
    {
        var d = TruckLib.Models.Model.Open(pmd, j.Con(pmd)); Vector3 a = new(1e9f), b = new(-1e9f); foreach (var p in d.Parts) foreach (var q in p.Pieces) foreach (var v in q.Vertices) { a = Vector3.Min(a, v.Position); b = Vector3.Max(b, v.Position); }
        if (b.Y - a.Y is < 1 or > 40) throw new InvalidDataException($"{pmd}: alto {b.Y - a.Y}"); return new((b.X - a.X + b.Z - a.Z) / 4, b.Y);
    }

    // Terreno que sostiene las ruedas: mismos vertices que la malla del suelo, en losetas de 72 x 64 m giradas con la ciudad
    void Terreno(Map m, Zona zona)
    {
        var fa = Path.Combine(dir, "agua.json");      // La Estanca: franjas de agua (ba11_agua), a una sola altura. Las orillas tapan lo que sobra
        if (File.Exists(fa))
        {
            using var ja = JsonDocument.Parse(File.ReadAllText(fa)); int na = 0;
            foreach (var e in ja.RootElement.EnumerateArray())
            {
                float G(int i) => e[i].GetSingle(); var w = TruckLib.ScsMap.Terrain.Add(m, new(G(0), G(4), G(1)), new(G(2), G(4), G(3)), "ba11_agua", 24, 24);
                w.StepSize = StepSize.Meters16; w.Left.Terrain.Noise = w.Right.Terrain.Noise = TerrainNoise.Percent0; w.Boundary = false; w.TerrainShadows = false; w.ViewDistance = 2100; w.Recalculate(); Comun.Caja(w, 26); na++;
            }
            Console.WriteLine($"circuito: {na} franjas de agua");
        }
        var uso = File.ReadAllBytes(Path.Combine(dir, "suelos_uso.bin"));      // suelo de cada cuadro (scripts/replica/suelos_uso.py)
        using var r = new BinaryReader(File.OpenRead(Path.Combine(dir, "terreno.bin"))); int nl = r.ReadInt32(), ny = r.ReadInt32(), nx = r.ReadInt32(); float x0 = r.ReadSingle(), y0 = r.ReadSingle(); var Z = new float[ny, nx]; for (int j = 0; j < ny; j++) for (int i = 0; i < nx; i++) Z[j, i] = r.ReadSingle(); const int F = 9, K = 16;
        // pasado el borde de la ciudad el terreno se hunde: alli sigue el de fuera
        float A(int j, int i) { j = Math.Clamp(j, 0, ny - 1); i = Math.Clamp(i, 0, nx - 1); float d = Fuera(x0 + i * 4, y0 + j * 4) - 1302; return Z[j, i] - (d > 0 ? .4f + d * .8f : 0); } Vector3 V(int j, int i) => Dir(x0 + i * 4, y0 + j * 4) + new Vector3(tx, A(j, i) - baja, tz);
        for (int k = 0; k < nl; k++)
        {
            int j0 = r.ReadInt32(), i0 = r.ReadInt32(); var o = V(j0, i0); var t = TruckLib.ScsMap.Terrain.Add(m, o, o + Dir(0, 63.99f), "ibe_19", 47, 47); t.StepSize = StepSize.Meters4; t.AdaptiveTessellation = false; t.Boundary = false; t.ViewDistance = (ushort)(circuito ? 2100 : 950); t.Recalculate(); Vector3 lo = new(1e9f), hi = new(-1e9f);
            foreach (var (s, l) in new[] { (t.Right.Terrain, 1), (t.Left.Terrain, -1) })
            {
                s.Noise = TerrainNoise.Percent0; if (s.QuadData.Cols != K || s.QuadData.Rows != F) throw new InvalidDataException($"rejilla {s.QuadData.Cols}x{s.QuadData.Rows}"); 
                zona.Suelos(s.QuadData, uso.AsSpan((k * 2 + (l > 0 ? 0 : 1)) * K * F * 3, K * F * 3).ToArray());
                for (int c = 0; c <= K; c++) for (int f = 0; f <= F; f++)
                {
                    int j = j0 + c, i = i0 + l * f; var p = V(j, i); var g = Dir(A(j, i + 1) - A(j, i - 1), A(j + 1, i) - A(j - 1, i)) / 8; var n = Vector3.Normalize(new(-g.X, 1, -g.Z));
                    s.QuadData.Offsets.Add(new() { X = (ushort)c, Y = (ushort)f, Data = p - o }); s.QuadData.Normals.Add(new() { X = (ushort)c, Y = (ushort)f, Data = n }); lo = Vector3.Min(lo, p); hi = Vector3.Max(hi, p);
                }
            }
            Comun.Caja(t, lo, hi);
        }
        Console.WriteLine($"{(circuito ? "circuito" : "ciudad")}: {nl} losetas de terreno");
    }
}
