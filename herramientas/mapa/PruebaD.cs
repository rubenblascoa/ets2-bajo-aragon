using System.Globalization;
using System.Numerics;
using System.Text.Json;
using TruckLib.ScsMap;

// Entrada de Zaragoza: alarga la autovia cortada del sureste hacia el hueco del Bajo Aragon y la une,
// con un elemento Ferry sin barco, a los 2 km a 1:1. Los 2 km llevan cuatro trozos para estudiar el reloj.
static class PruebaD
{
    const string Sector = "sec-0013+0011", Zgz = "ba11_zgz", Ba = "ba11_n232";
    const ulong Cortada = 0x35358868340f0001;
    static float Rumbo(Vector3 d) => MathF.Atan2(-d.X, -d.Z);
    static MapItem SinPrefab() { var x = new Model(); typeof(MapItem).GetProperty("Uid").SetValue(x, 0UL); return x; }   // TruckLib exige un objeto; en el fichero queda uid 0
    static Vector3 Der(Vector3 d) => new(-d.Z, 0, d.X);
    static Quaternion Giro(Vector3 d) => Quaternion.CreateFromAxisAngle(Vector3.UnitY, Rumbo(d));

    public static void Ejecutar(string json, string original, string salida)
    {
        var mod = Path.Combine(salida, "mod_d");
        if (Directory.Exists(mod)) Directory.Delete(mod, true);
        var dest = Directory.CreateDirectory(Path.Combine(mod, "map", "europe")).FullName;
        var a = Zaragoza(original, dest);
        var b = Zona(json, dest);
        Definiciones(mod, a, b);
        File.Copy(Path.Combine(salida, "mod_c", "def", "city.ba11.sii"), Path.Combine(mod, "def", "city.ba11.sii"));
        Comun.Manifiesto(mod, "BA11 Prueba D: entrada por Zaragoza", "Prueba tecnica del TFG. No compatible con ProMods. Datos: (c) colaboradores de OpenStreetMap (ODbL). Obra derivada de MDT05 CC-BY 4.0 scne.es.");
        Comun.Empaquetar(mod, Path.Combine(salida, "ba11_prueba_d.scs"));
    }

    static Vector3 Zaragoza(string original, string dest)
    {
        var antes = Insercion.Abrir(original, Sector);
        var vieja = (Road)antes.MapItems[Cortada];
        var fin = vieja.ForwardNode;
        var d = Vector3.Normalize(Vector3.Transform(-Vector3.UnitZ, fin.Rotation) with { Y = 0 });
        if (Vector3.Dot(d, Vector3.Normalize(fin.Position - vieja.Node.Position)) < 0.3f) throw new InvalidDataException("sentido inesperado");
        var m = new Map("t");
        var p0 = fin.Position;
        var r1 = Road.Add(m, p0, p0 + d * 90, vieja.RoadType, 60, 60);
        var r2 = r1.Append(p0 + d * 200, vieja.RoadType, 60, 60);
        r1.Node.FreeRotation = r1.ForwardNode.FreeRotation = r2.ForwardNode.FreeRotation = true;
        r1.Node.Rotation = fin.Rotation; r1.ForwardNode.Rotation = r2.ForwardNode.Rotation = Giro(d);
        foreach (var r in new[] { r1, r2 })
        {
            foreach (var (n, v) in new[] { (r.Left, vieja.Left), (r.Right, vieja.Right) })
            { n.Look = v.Look; n.Variant = v.Variant; n.LeftEdge = v.LeftEdge; n.RightEdge = v.RightEdge; }
            r.Material = vieja.Material; r.Recalculate(); r.Left.Terrain.Size = r.Right.Terrain.Size = 60;
        }
        // calzada derecha hacia el Bajo Aragon; se vuelve por la izquierda mirando a Zaragoza
        var fe = Ferry.Add(m, p0 + d * 130 + Der(d) * 8, Zgz);
        fe.Prefab = SinPrefab(); fe.Node.Rotation = Giro(-d); fe.UnloadOffset = -d * 60 - Der(d) * 16;
        var o = Model.Add(m, p0 + d * 130 + Der(d) * 40, "0505m", "default", "brown"); o.Scale = new(3); o.ViewDistance = 1400;
        foreach (var n in m.Nodes.Values) n.ForwardCountry = n.BackwardCountry = 42;
        foreach (var i in m.MapItems.Values) Comun.Caja(i, i is Road ? 80 : 40);
        var tmp = Directory.CreateTempSubdirectory("ba11d").FullName; m.Save(tmp, false);
        if (m.Sectors.Count != 1) throw new InvalidDataException("ocupa mas de un sector");
        byte[] O(string e) => File.ReadAllBytes(Path.Combine(original, Sector + e)); byte[] N(string e) => File.ReadAllBytes(Path.Combine(tmp, "t", Sector + e));
        foreach (var f in Directory.GetFiles(original, Sector + ".*")) File.Copy(f, Path.Combine(dest, Path.GetFileName(f)));
        File.WriteAllBytes(Path.Combine(dest, Sector + ".base"), Insercion.Mezclar(O(".base"), N(".base"), (r1.Node.Uid, fin.Uid)));
        File.WriteAllBytes(Path.Combine(dest, Sector + ".aux"), Insercion.Mezclar(O(".aux"), N(".aux"), null));
        File.WriteAllBytes(Path.Combine(dest, Sector + ".data"), Insercion.MezclarDatos(O(".data"), N(".data")));

        var luego = Insercion.Abrir(dest, Sector);
        var nr = (Road)luego.MapItems[r1.Uid];
        Console.WriteLine($"Zaragoza: elementos {antes.MapItems.Count} -> {luego.MapItems.Count} (+{m.MapItems.Count}), nodos {antes.Nodes.Count} -> {luego.Nodes.Count}, perdidos {antes.MapItems.Keys.Except(luego.MapItems.Keys).Count()}; unida a la autovia: {nr.Node.BackwardItem?.Uid == Cortada && nr.Node.ForwardItem?.Uid == r1.Uid}; {vieja.RoadType} {vieja.Left.Look}/{vieja.Right.Look} material {vieja.Material}");
        if (luego.MapItems.Count != antes.MapItems.Count + m.MapItems.Count || nr.Node.BackwardItem?.Uid != Cortada) throw new InvalidDataException("insercion incorrecta");
        Console.WriteLine(string.Create(CultureInfo.InvariantCulture, $"  corte {p0}, rumbo {Rumbo(d) * 180 / MathF.PI:F1}, paso {fe.Node.Position}"));
        return fe.Node.Position;
    }

    static Vector3 Zona(string json, string dest)
    {
        var p = JsonDocument.Parse(File.ReadAllText(json)).RootElement.GetProperty("nodos").EnumerateArray()
            .Select(v => new Vector3(v[0].GetSingle(), v[1].GetSingle(), v[2].GetSingle())).ToList();
        int s = p.Count - 1; var eje = Vector3.Normalize((p[s] - p[s - 1]) with { Y = 0 });
        p.Add(p[s] + eje * 70); int u = p.Count - 1;
        var m = new Map("europe");
        var t = new List<Road> { Road.Add(m, p[0], p[1], "ibe14", 40, 40) };
        for (int i = 2; i <= u; i++) t.Add(t[^1].Append(p[i], "ibe14", 40, 40));
        Vector3 Pe(int i) { var d = p[i + 1] - p[i]; return d / new Vector2(d.X, d.Z).Length(); }
        for (int i = 0; i <= u; i++)
        {
            var d = i == 0 ? Pe(0) : i == u ? Pe(u - 1) : Pe(i - 1) + Pe(i); var n = i == u ? t[^1].ForwardNode : t[i].Node;
            n.FreeRotation = true; n.Rotation = Quaternion.CreateFromYawPitchRoll(Rumbo(d), MathF.Atan(d.Y / new Vector2(d.X, d.Z).Length()), 0);
        }
        foreach (var r in t) { r.Right.RightEdge = r.Right.LeftEdge = "ibe_sh_15"; r.Right.Look = "1_ibe"; r.Right.Variant = "broken"; r.Recalculate(); r.Left.Terrain.Size = r.Right.Terrain.Size = 40; }
        var fe = Ferry.Add(m, p[s], Ba);
        fe.Prefab = SinPrefab(); fe.Node.Rotation = Giro(-eje); fe.UnloadOffset = -eje * 60 - Der(eje) * 2;

        // desde el sur: 0-500 m normal | 500-1000 slow_time | 1000-1500 normal | 1500-final ciudad con pais 0, como las de SCS
        int Corte(float metros) { float ac = 0; int i = s; while (ac < metros) ac += t[--i].Length; return i; }
        int a = Corte(500), b = Corte(1000), c = Corte(1500);
        var tr = Trigger.Add(m, PruebaC.Franja(p, b, a, 12));
        tr.Actions = [new TriggerAction { Name = "slow_time" }]; tr.Tags ??= [];
        tr.PartialActivation = tr.VehicleActivation = tr.ConnectedTrailerActivation = true;
        var q = p.Take(c + 1).ToList(); Vector3 lo = q.Aggregate(Vector3.Min), hi = q.Aggregate(Vector3.Max);
        var ci = CityArea.Add(m, (lo + hi) / 2, "ba11_alcaniz", hi.X - lo.X + 60, hi.Z - lo.Z); ci.ShowInUi = ci.TriggerVisit = true;
        foreach (var (i, col) in new[] { (a, "green"), (b, "brown"), (c, "green") })
        { var o = Model.Add(m, p[i] + Vector3.Normalize(Der(Pe(i))) * 18, "0505m", "default", col); o.Scale = new(3); }

        foreach (var n in m.Nodes.Values) n.ForwardCountry = n.BackwardCountry = 42;
        ci.Node.ForwardCountry = ci.Node.BackwardCountry = 0;
        foreach (var i in m.MapItems.Values) Comun.Caja(i, i switch { Road => 60, CityArea => MathF.Max(hi.X - lo.X, hi.Z - lo.Z) / 2 + 30, Ferry => 40, _ => 30 });
        foreach (var x in m.Sectors.Values) { var o = new Vector2(x.Coordinate.X, x.Coordinate.Z) * Map.SectorSize; x.MinBoundary = o; x.MaxBoundary = o + new Vector2(Map.SectorSize); }
        var tmp = Directory.CreateTempSubdirectory("ba11z").FullName; m.Save(tmp, false);
        var otra = Map.Open(Path.Combine(tmp, "europe.mbd"));
        foreach (var f in Directory.GetFiles(Path.Combine(tmp, "europe"))) File.Copy(f, Path.Combine(dest, Path.GetFileName(f)));
        Console.WriteLine(string.Create(CultureInfo.InvariantCulture, $"zona: {otra.MapItems.Count}/{m.MapItems.Count} elementos, {otra.MapItems.Values.OfType<Road>().Sum(r => r.Length):F0} m; cortes en {p[a]}, {p[b]}, {p[c]}; llegada {fe.Node.Position + fe.UnloadOffset}; accion {string.Join(",", otra.MapItems.Values.OfType<Trigger>().SelectMany(x => x.Actions).Select(x => x.Name))}"));
        return fe.Node.Position;
    }

    static void Definiciones(string mod, Vector3 a, Vector3 b)
    {
        Comun.Escribir(mod, "def/ferry.ba11.sii", $$"""
        SiiNunit
        {
        ferry_data : ferry.{{Zgz}}
        {
        	ferry_name: "Zaragoza (N-232)"
        }
        ferry_data : ferry.{{Ba}}
        {
        	ferry_name: "Bajo Aragón (N-232)"
        }
        }
        """);
        static string Q(Vector3 v) => $"({(long)(v.X * 256)}, 0, {(long)(v.Z * 256)})";
        foreach (var (x, y, i, f) in new[] { (Zgz, Ba, a, b), (Ba, Zgz, b, a) })
            Comun.Escribir(mod, $"def/ferry/connection/{x}_{y}.ba11.sii", $$"""
            SiiNunit
            {
            ferry_connection : conn.{{x}}.{{y}}
            {
            	price: 0
            	time: 1
            	distance: 1
            	connection_positions[0]: {{Q(i)}}
            	connection_positions[1]: {{Q(f)}}
            	connection_directions[0]: (0, 0, 1)
            	connection_directions[1]: (0, 0, 1)
            }
            }
            """);
    }
}
