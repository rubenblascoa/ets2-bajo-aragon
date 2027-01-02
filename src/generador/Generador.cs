using System.Globalization;
using System.Numerics;
using System.Text.Json;
using TruckLib.Models.Ppd;
using TruckLib.ScsMap;

// Genera el mapa del mod: carretera seguida desde la autovia cortada de Zaragoza hasta Alcaniz, a la escala del juego.
// Orden: autovia ibe6 (120 m) | pieza ibe13 (60 m, como la coloca SCS) | carretera ibe14 por la N-232.
static class Generador
{
    const ulong Cortada = 0x35358868340f0001;
    // Lo que cierra el enlace de Zaragoza con la N-232: "direction blocker" (scheme30) e "invisible wall" (scheme29).
    // Por orden: rampa desde la Z-40 (2), rampa de la ciudad a la glorieta, glorieta a la N-232 y N-232 a la glorieta (vuelta)
    static readonly ulong[] Muros = [0x32f0667c91cf0001, 0x3959e794f54b0001, 0x3989317430cb0000, 0x395482b8510b0000, 0x32f066cc610f0001];
    public static readonly string[] Sectores = ["sec-0013+0011", "sec-0013+0012", "sec-0012+0011", "sec-0012+0012", "sec-0014+0011", "sec-0014+0012"];

    public static void Ejecutar(string carpetaJuego, string json, string red, string vertices, string velocidades, string plantilla, string mod)
    {
        using var juego = new Juego(carpetaJuego);
        var original = Directory.CreateTempSubdirectory("ba11s").FullName;
        foreach (var s in Sectores) juego.Sector(s, original);
        var j = JsonDocument.Parse(File.ReadAllText(json)).RootElement;
        var antes = Insercion.Abrir(original, Sectores);
        var vieja = (Road)antes.MapItems[Cortada]; var fin = vieja.ForwardNode; var p0 = fin.Position;
        var d = Vector3.Normalize(Vector3.Transform(-Vector3.UnitZ, fin.Rotation) with { Y = 0 });
        var p = j.GetProperty("nodos").EnumerateArray().Select(v => new Vector3(v[0].GetSingle(), p0.Y, v[1].GetSingle())).ToList();
        var a = p0 + d * 120; var b = p0 + d * 180;
        if (Vector3.Distance(b, p[0]) > 1) throw new InvalidDataException($"la ruta no empieza donde acaba la pieza: {Vector3.Distance(b, p[0]):F1} m");
        p[0] = b;
        float Rumbo(Vector3 v) => MathF.Atan2(-v.X, -v.Z);
        Quaternion Giro(Vector3 v) => Quaternion.CreateFromAxisAngle(Vector3.UnitY, Rumbo(v));

        var m = new Map("t");
        var pf = Prefab.Add(m, b, "ibe13", PrefabDescriptor.Open("/prefab2/fork_temp/ibe/ibe_hw2_sr_fork_tmpl.ppd", juego.Archivo("dlc_iberia")));
        pf.ChangeOrigin(1); pf.Variant = "default"; pf.Look = "1_ibe";
        pf.Nodes[0].Position = a; pf.Nodes[1].Position = b;

        (pf.PrefabNodes[0].Model, pf.PrefabNodes[1].Model) = ("ibe85", "ibe86"); foreach (var n in pf.PrefabNodes) (n.Look, n.Variant) = ("1_ibe", "default");      // arcenes de la bifurcacion, como SCS
        var zona = new Zona(m, juego, red); var enlace = zona.Autovia(pf, vieja); var autovia = enlace[0];
        foreach (var r in enlace) { r.Node.FreeRotation = true; r.Node.Rotation = Giro(d); }
        foreach (var n in pf.Nodes) n.Rotation = Giro(d);
        autovia.Node.FreeRotation = true; autovia.Node.Rotation = fin.Rotation;
        zona.Carreteras(pf); zona.Detalles(velocidades); zona.Arcenes(); zona.Nombres("data/rotulos.json"); if (!Zona.Sin("manchas")) zona.Manchas("data/zonas_mapa.json"); if (!Zona.Sin("paisaje")) zona.Paisaje("salida/paisaje.json"); zona.Terreno(vertices); if (!Zona.Sin("vestido")) zona.Vestir("data/tramo_vestido.json"); zona.QuitarMuros(); zona.Catalogo();

        // ramal existente: sale en el mapa del jugador y con lineas pintadas
        var ficheros = Sectores.SelectMany(q => new[] { q + ".base", q + ".aux" }).ToDictionary(q => q, q => File.ReadAllBytes(Path.Combine(original, q)));
        byte[] Donde(MapItem i) => ficheros.Values.First(f => f.AsSpan().IndexOf(BitConverter.GetBytes(i.Uid)) >= 0);
        var ramal = new List<MapItem> { vieja }; int rv = 0, rp = 0;
        for (int i = 0; i < ramal.Count; i++)
            foreach (var n in ramal[i] is Road q ? [q.Node, q.ForwardNode] : ((Prefab)ramal[i]).Nodes)
                foreach (var o in new[] { n.ForwardItem, n.BackwardItem })
                    if (o is Road { ShowInUiMap: false } or Prefab { ShowInUiMap: false } && !ramal.Contains((MapItem)o)) ramal.Add((MapItem)o);
        if (ramal.Count > 40) throw new InvalidDataException($"ramal demasiado grande: {ramal.Count}");
        foreach (var i in ramal)
            if (i is Road q) { Retoques.Cambiar(Donde(q), q, () => { q.ShowInUiMap = true; if (q.RoadType == "ibe6") Zona.VestirAutovia(q); }); rv++; }
            else { Retoques.Cambiar(Donde(i), i, () => ((Prefab)i).ShowInUiMap = true); rp++; }
        Console.WriteLine($"ramal: {rv} carreteras y {rp} prefabs visibles en el mapa");
        foreach (var u in Muros) { var w = (Buildings)antes.MapItems[u]; Retoques.Hundir(Donde(w), [w.Node, w.ForwardNode], u); }

        // montanas de fondo que pisan la carretera: se hunden y se ponen iguales al lado, a 60 m o mas del eje
        var eje = new List<Vector3>(); for (float t = 0; t < 1; t += .05f) eje.Add(Vector3.Lerp(p0, b, t)); eje.AddRange(zona.Eje); var circuito = Environment.GetEnvironmentVariable("BA11_CIRCUITO") is { Length: > 0 } cir ? new CiudadReal(cir) : null; if (circuito != null) eje.AddRange(circuito.Ejes);
        var otras = antes.MapItems.Values.OfType<Road>().SelectMany(r => Enumerable.Range(0, 11).Select(i => Vector3.Lerp(r.Node.Position, r.ForwardNode.Position, i / 10f))).ToList();
        foreach (var mo in antes.MapItems.Values.OfType<Model>().Where(x => x.Name == "1143"))
        {
            float D(Vector3 c) => eje.Min(e => Retoques.AMontana(mo, c, e));
            var c0 = mo.Node.Position; var antesD = D(c0); if (antesD >= 60) continue;
            var c1 = Enumerable.Range(1, 200).SelectMany(k => Enumerable.Range(0, 24).Select(g => c0 + new Vector3(MathF.Cos(g * MathF.PI / 12), 0, MathF.Sin(g * MathF.PI / 12)) * k * 10)).First(c => D(c) >= 60 && otras.All(e => Retoques.AMontana(mo, c, e) >= 15));
            Retoques.Hundir(Donde(mo), [mo.Node], mo.Uid);
            var nu = Model.Add(m, c1, mo.Name, mo.Variant, mo.Look); nu.Scale = mo.Scale; nu.Node.Rotation = mo.Node.Rotation; nu.ViewDistance = mo.ViewDistance;
            Console.WriteLine(string.Create(CultureInfo.InvariantCulture, $"montana {mo.Uid:x} movida {Vector3.Distance(c0, c1):F0} m ({c0:F0} -> {c1:F0}); estaba a {antesD:F0} m"));
        }
        var otros = antes.MapItems.Values.OfType<Model>().Where(x => x.Name != "1143").Select(x => (x, d: eje.Min(e => Vector3.Distance(e, x.Node.Position)))).Where(t => t.d < 500).ToList();
        Console.WriteLine($"otros modelos a menos de 500 m de la red: {otros.Count} {string.Join(" ", otros.Take(8).Select(t => $"{t.x.Name}@{t.d:F0}"))}");
        zona.LineasAutovia([.. ramal.OfType<Road>().Where(r => r.RoadType == "ibe6"), .. enlace]);

        var ci = CityArea.Add(m, new(-48830.8f, 25, 48301.6f), "ba11_alcaniz", 2600, 2600); ci.ShowInUi = ci.TriggerVisit = true; var can = JsonDocument.Parse(File.ReadAllText("salida/relieve.json")).RootElement.GetProperty("piezas").EnumerateArray().First(q => q.GetProperty("nombre").GetString() == "cantavieja"); var cc = can.GetProperty("centro");
        var ci2 = CityArea.Add(m, new(cc[0].GetSingle(), can.GetProperty("y").GetSingle(), cc[1].GetSingle()), "ba11_cantav", 300, 300); ci2.ShowInUi = ci2.TriggerVisit = true;

        foreach (var n in m.Nodes.Values) n.ForwardCountry = n.BackwardCountry = 42;
        ci.Node.ForwardCountry = ci.Node.BackwardCountry = 0; ci2.Node.ForwardCountry = ci2.Node.BackwardCountry = 0;
        foreach (var i in m.MapItems.Values.Where(i => i is not Terrain)) Comun.Caja(i, i switch { Road => 60, Prefab => 120, CityArea => 1500, Model mm when mm.Name == "1143" => 700, _ => 40 });
        zona.Replica(); if (Environment.GetEnvironmentVariable("BA11_CIUDAD") is { Length: > 0 } ciu) new CiudadReal(ciu).Poner(m, carpetaJuego, zona); circuito?.Poner(m, carpetaJuego, zona); if (Environment.GetEnvironmentVariable("BA11_SILENCIO") is { Length: > 0 } sil) Silencio.Poner(m, sil);

        var tmp = Directory.CreateTempSubdirectory("ba11e").FullName; m.Save(tmp, false); Insercion.RepartirNodos(Path.Combine(tmp, "t"), m);
        var fijos = Identificador.Tabla(m);
        if (Directory.Exists(mod)) Directory.Delete(mod, true);
        if (!Zona.Sin("manchas")) Zona.Colores(juego.Con("/def/map_data.sii").Extract("/def/map_data.sii")[0], "data/zonas_mapa.json", mod);
        var dest = Directory.CreateDirectory(Path.Combine(mod, "map", "europe")).FullName;
        foreach (var s in m.Sectors.Keys.Select(k => $"sec{k.X:+0000;-0000}{k.Z:+0000;-0000}").Union(Sectores))
        {
            if (!Sectores.Contains(s)) throw new InvalidDataException("sector no previsto: " + s);
            byte[] O(string e) => ficheros.GetValueOrDefault(s + e) ?? File.ReadAllBytes(Path.Combine(original, s + e)); byte[] N(string e) => !File.Exists(Path.Combine(tmp, "t", s + e)) ? null : Identificador.Aplicar(File.ReadAllBytes(Path.Combine(tmp, "t", s + e)), fijos);
            foreach (var f in Directory.GetFiles(original, s + ".*")) File.Copy(f, Path.Combine(dest, Path.GetFileName(f)));
            File.WriteAllBytes(Path.Combine(dest, s + ".desc"), Insercion.AmpliarLimites(File.ReadAllBytes(Path.Combine(original, s + ".desc")), Path.Combine(tmp, "t"), s, m));
            (ulong, ulong)? unir = s == Sectores[0] ? (fijos[autovia.Node.Uid], fin.Uid) : null;
            File.WriteAllBytes(Path.Combine(dest, s + ".base"), Insercion.Mezclar(O(".base"), N(".base"), unir));
            File.WriteAllBytes(Path.Combine(dest, s + ".aux"), Insercion.Mezclar(O(".aux"), N(".aux"), null));
            File.WriteAllBytes(Path.Combine(dest, s + ".data"), Insercion.MezclarDatos(O(".data"), N(".data")));
        }

        // comprobacion de los retoques: solo cambian los bytes tocados
        foreach (var (f, n) in ficheros) { var o = File.ReadAllBytes(Path.Combine(original, f)); if (o.Length != n.Length) throw new InvalidDataException(f); int c = 0; for (int k = 0; k < o.Length; k++) if (o[k] != n[k]) c++; if (c > 0) Console.WriteLine($"bytes de SCS cambiados en {f}: {c}"); }
        // comprobacion: nada perdido y desde la autovia del juego se llega a todas nuestras carreteras y piezas
        var luego = Insercion.Abrir(dest, Sectores);
        int perdidos = antes.MapItems.Keys.Except(luego.MapItems.Keys).Count();
        var visto = new HashSet<ulong> { Cortada }; var cola = new Queue<ulong>(visto);
        while (cola.TryDequeue(out var u))
            foreach (var n in luego.MapItems[u] is Road r ? [r.Node, r.ForwardNode] : ((Prefab)luego.MapItems[u]).Nodes)
                foreach (var o in new[] { n.ForwardItem, n.BackwardItem })
                    if (o is Road or Prefab && !antes.MapItems.ContainsKey(o.Uid) && visto.Add(o.Uid)) cola.Enqueue(o.Uid);
        int nuestras = luego.MapItems.Values.Count(i => i is Road or Prefab && !antes.MapItems.ContainsKey(i.Uid));
        Console.WriteLine($"elementos {antes.MapItems.Count} -> {luego.MapItems.Count} (+{m.MapItems.Count}), nodos {antes.Nodes.Count} -> {luego.Nodes.Count}, perdidos {perdidos}");
        Console.WriteLine(string.Create(CultureInfo.InvariantCulture, $"se llega desde Zaragoza a {visto.Count - 1} de {nuestras} carreteras y piezas; {luego.MapItems.Values.OfType<Road>().Where(r => visto.Contains(r.Uid)).Sum(r => r.Length) / 1000:F1} km"));
        if (Environment.GetEnvironmentVariable("BA11_CIUDAD") is { Length: > 0 })
        {   // prueba con la ciudad aun suelta: que este unida entre si
            var grupos = new List<int>(); var ya = new HashSet<ulong>(visto);
            foreach (var i0 in luego.MapItems.Values.Where(i => i is Road or Prefab && !antes.MapItems.ContainsKey(i.Uid))) { if (!ya.Add(i0.Uid)) continue; int n0 = ya.Count; var c = new Queue<ulong>([i0.Uid]); while (c.TryDequeue(out var u)) foreach (var n in luego.MapItems[u] is Road r ? [r.Node, r.ForwardNode] : ((Prefab)luego.MapItems[u]).Nodes) foreach (var o in new[] { n.ForwardItem, n.BackwardItem }) if (o is Road or Prefab && !antes.MapItems.ContainsKey(o.Uid) && ya.Add(o.Uid)) c.Enqueue(o.Uid); grupos.Add(ya.Count - n0 + 1); }
            Console.WriteLine($"ciudad: trozos de red sin unir entre si: {grupos.Count} ({string.Join(", ", grupos.OrderDescending().Take(8))})");
        }
        if (perdidos != 0 || luego.MapItems.Count != antes.MapItems.Count + m.MapItems.Count || visto.Count - 1 != nuestras && Environment.GetEnvironmentVariable("BA11_SIN") == null && Environment.GetEnvironmentVariable("BA11_CIUDAD") == null) throw new InvalidDataException("la red no queda unida o falta algo");

        // lo escrito a mano: manifest, definiciones, icono y descripcion
        foreach (var f in Directory.GetFiles(plantilla, "*", SearchOption.AllDirectories))
        {
            var o = Path.Combine(mod, Path.GetRelativePath(plantilla, f)); Directory.CreateDirectory(Path.GetDirectoryName(o)); File.Copy(f, o);
        }
    }
}
