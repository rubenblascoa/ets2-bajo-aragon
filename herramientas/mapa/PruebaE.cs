using System.Globalization;
using System.Numerics;
using System.Text.Json;
using TruckLib.HashFs;
using TruckLib.Models.Ppd;
using TruckLib.ScsMap;

// Escala del juego: carretera seguida desde la autovia cortada de Zaragoza hasta Alcaniz, sin pasos.
// Orden: autovia ibe6 (120 m) | pieza ibe13 (60 m, como la coloca SCS) | carretera ibe14 por la N-232.
static class PruebaE
{
    const ulong Cortada = 0x35358868340f0001;
    // lo unico que cierra el ramal de Zaragoza: "direction blocker" (scheme30) e "invisible wall" (scheme29)
    static readonly ulong[] Muros = [0x32f0667c91cf0001, 0x3959e794f54b0001];
    static readonly string[] Sectores = ["sec-0013+0011", "sec-0013+0012"];

    public static void Ejecutar(string json, string original, string iberia, string salida)
    {
        var j = JsonDocument.Parse(File.ReadAllText(json)).RootElement;
        var antes = Abrir(original);
        var vieja = (Road)antes.MapItems[Cortada]; var fin = vieja.ForwardNode; var p0 = fin.Position;
        var d = Vector3.Normalize(Vector3.Transform(-Vector3.UnitZ, fin.Rotation) with { Y = 0 });
        var p = j.GetProperty("nodos").EnumerateArray().Select(v => new Vector3(v[0].GetSingle(), p0.Y, v[1].GetSingle())).ToList();
        var a = p0 + d * 120; var b = p0 + d * 180;
        if (Vector3.Distance(b, p[0]) > 1) throw new InvalidDataException($"la ruta no empieza donde acaba la pieza: {Vector3.Distance(b, p[0]):F1} m");
        p[0] = b;
        float Rumbo(Vector3 v) => MathF.Atan2(-v.X, -v.Z);
        Quaternion Giro(Vector3 v) => Quaternion.CreateFromAxisAngle(Vector3.UnitY, Rumbo(v));

        var m = new Map("t");
        using var scs = HashFsReader.Open(iberia);
        var pf = Prefab.Add(m, b, "ibe13", PrefabDescriptor.Open("/prefab2/fork_temp/ibe/ibe_hw2_sr_fork_tmpl.ppd", scs));
        pf.ChangeOrigin(1); pf.Variant = "default"; pf.Look = "1_ibe";
        pf.Nodes[0].Position = a; pf.Nodes[1].Position = b;

        var autovia = pf.AppendRoad(0, p0, vieja.RoadType, 120, 120);
        var ruta = new List<Road> { pf.AppendRoad(1, p[1], "ibe14", 120, 120) };
        for (int i = 2; i < p.Count; i++) ruta.Add(ruta[^1].Append(p[i], "ibe14", 120, 120));
        foreach (var n in pf.Nodes) n.Rotation = Giro(d);
        autovia.Node.FreeRotation = true; autovia.Node.Rotation = fin.Rotation;
        for (int i = 1; i < p.Count; i++)
        {
            var n = i == p.Count - 1 ? ruta[^1].ForwardNode : ruta[i].Node;
            n.FreeRotation = true; n.Rotation = Giro(i == p.Count - 1 ? p[i] - p[i - 1] : p[i + 1] - p[i - 1]);
        }

        // ramal existente: sale en el mapa del jugador y con lineas pintadas
        var bas = File.ReadAllBytes(Path.Combine(original, Sectores[0] + ".base"));
        var aux = File.ReadAllBytes(Path.Combine(original, Sectores[0] + ".aux"));
        var ramal = new List<MapItem> { vieja }; int rv = 0, rp = 0;
        for (int i = 0; i < ramal.Count; i++)
            foreach (var n in ramal[i] is Road q ? [q.Node, q.ForwardNode] : ((Prefab)ramal[i]).Nodes)
                foreach (var o in new[] { n.ForwardItem, n.BackwardItem })
                    if (o is Road { ShowInUiMap: false } or Prefab { ShowInUiMap: false } && !ramal.Contains((MapItem)o)) ramal.Add((MapItem)o);
        if (ramal.Count > 40) throw new InvalidDataException($"ramal demasiado grande: {ramal.Count}");
        foreach (var i in ramal)
            if (i is Road q) { Retoques.Cambiar(bas, q, () => { q.ShowInUiMap = true; if (q.RoadType == "ibe6") q.Left.Variant = q.Right.Variant = "broken"; }); rv++; }
            else { Retoques.Cambiar(bas, i, () => ((Prefab)i).ShowInUiMap = true); rp++; }
        Console.WriteLine($"ramal: {rv} carreteras y {rp} prefabs visibles en el mapa");
        byte[] Donde(MapItem i) => bas.AsSpan().IndexOf(BitConverter.GetBytes(i.Uid)) >= 0 ? bas : aux;
        foreach (var u in Muros) { var w = (Buildings)antes.MapItems[u]; Retoques.Hundir(Donde(w), [w.Node, w.ForwardNode], u); }

        // montanas de fondo que pisan la carretera: se hunden y se ponen iguales al lado, a 60 m o mas del eje
        var eje = new List<Vector3>(); var lin = new List<Vector3> { p0 }; lin.AddRange(p);   // solo lo nuestro: en lo de SCS no se veian
        for (int i = 1; i < lin.Count; i++) for (float t = 0; t < 1; t += 10 / Vector3.Distance(lin[i - 1], lin[i])) eje.Add(Vector3.Lerp(lin[i - 1], lin[i], t));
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
        var otros = antes.MapItems.Values.OfType<Model>().Where(x => x.Name != "1143").Select(x => (x, d: p.Min(e => Vector3.Distance(e, x.Node.Position)))).Where(t => t.d < 500).ToList();
        Console.WriteLine($"otros modelos a menos de 500 m de la N-232: {otros.Count} {string.Join(" ", otros.Take(8).Select(t => $"{t.x.Name}@{t.d:F0}"))}");
        foreach (var (n, v) in new[] { (autovia.Left, vieja.Left), (autovia.Right, vieja.Right) })
        { n.Look = v.Look; n.Variant = v.Variant; n.LeftEdge = v.LeftEdge; n.RightEdge = v.RightEdge; }
        foreach (var r in ruta) { r.Right.LeftEdge = r.Right.RightEdge = "ibe_sh_15"; r.Right.Look = "1_ibe"; r.Right.Variant = "broken"; }
        foreach (var r in ruta.Append(autovia)) { r.Recalculate(); r.Left.Terrain.Size = r.Right.Terrain.Size = 120; }

        var centro = p[^1];
        var ci = CityArea.Add(m, centro, "ba11_alcaniz", 400, 400); ci.ShowInUi = ci.TriggerVisit = true;
        var fuera = Vector3.Normalize(new Vector3(-(p[^1] - p[^2]).Z, 0, (p[^1] - p[^2]).X));
        var marca = Model.Add(m, p[^2] + fuera * 25, "0505m", "default", "brown"); marca.Scale = new(3);

        foreach (var n in m.Nodes.Values) n.ForwardCountry = n.BackwardCountry = 42;
        ci.Node.ForwardCountry = ci.Node.BackwardCountry = 0;
        foreach (var i in m.MapItems.Values) Comun.Caja(i, i switch { Road => 170, Prefab => 120, CityArea => 210, Model mm when mm.Name == "1143" => 700, _ => 40 });

        var tmp = Directory.CreateTempSubdirectory("ba11e").FullName; m.Save(tmp, false);
        var mod = Path.Combine(salida, "mod_e");
        if (Directory.Exists(mod)) Directory.Delete(mod, true);
        var dest = Directory.CreateDirectory(Path.Combine(mod, "map", "europe")).FullName;
        foreach (var s in m.Sectors.Keys.Select(k => $"sec{k.X:+0000;-0000}{k.Z:+0000;-0000}"))
        {
            if (!Sectores.Contains(s)) throw new InvalidDataException("sector no previsto: " + s);
            byte[] O(string e) => s == Sectores[0] && e == ".base" ? bas : s == Sectores[0] && e == ".aux" ? aux : File.ReadAllBytes(Path.Combine(original, s + e)); byte[] N(string e) => File.ReadAllBytes(Path.Combine(tmp, "t", s + e));
            foreach (var f in Directory.GetFiles(original, s + ".*")) File.Copy(f, Path.Combine(dest, Path.GetFileName(f)));
            (ulong, ulong)? unir = s == Sectores[0] ? (autovia.Node.Uid, fin.Uid) : null;
            File.WriteAllBytes(Path.Combine(dest, s + ".base"), Insercion.Mezclar(O(".base"), N(".base"), unir));
            File.WriteAllBytes(Path.Combine(dest, s + ".aux"), Insercion.Mezclar(O(".aux"), N(".aux"), null));
            File.WriteAllBytes(Path.Combine(dest, s + ".data"), Insercion.MezclarDatos(O(".data"), N(".data")));
        }

        // comprobacion de los retoques: solo cambian los bytes tocados
        int Dif(string e, byte[] n) { var o = File.ReadAllBytes(Path.Combine(original, Sectores[0] + e)); return o.Length != n.Length ? -1 : Enumerable.Range(0, o.Length).Count(k => o[k] != n[k]); }
        Console.WriteLine($"bytes de SCS cambiados: base {Dif(".base", bas)}, aux {Dif(".aux", aux)}");
        // comprobacion: nada perdido y se puede ir pieza a pieza desde la autovia del juego hasta Alcaniz
        var luego = Abrir(dest);
        int perdidos = antes.MapItems.Keys.Except(luego.MapItems.Keys).Count();
        IMapObject x = luego.MapItems[Cortada]; var visto = new List<string>(); float largo = 0; INode ult = null;
        while (x is Road or Prefab)
        {
            if (x is Road r) { visto.Add(r.RoadType.ToString()); ult = r.ForwardNode; if (r.Uid != Cortada) largo += r.Length; }
            else { var q = (Prefab)x; visto.Add(q.Model.ToString()); ult = q.Nodes.First(n => n != ult); largo += 60; }
            x = ult.ForwardItem;
        }
        var cad = string.Join(" ", visto.GroupBy(v => v).Select(g => $"{g.Key} x{g.Count()}"));
        Console.WriteLine($"elementos {antes.MapItems.Count} -> {luego.MapItems.Count} (+{m.MapItems.Count}), nodos {antes.Nodes.Count} -> {luego.Nodes.Count}, perdidos {perdidos}");
        Console.WriteLine(string.Create(CultureInfo.InvariantCulture, $"cadena: {cad}; {largo:F0} m nuevos; acaba en {ult.Position}"));
        if (perdidos != 0 || luego.MapItems.Count != antes.MapItems.Count + m.MapItems.Count || Vector3.Distance(ult.Position, centro) > 1) throw new InvalidDataException("la carretera no queda seguida o falta algo");

        Directory.CreateDirectory(Path.Combine(mod, "def"));
        File.Copy(Path.Combine(salida, "mod_c", "def", "city.ba11.sii"), Path.Combine(mod, "def", "city.ba11.sii"));
        Comun.Manifiesto(mod, "BA11 Prueba E: Zaragoza - Alcaniz a la escala del juego", "Prueba tecnica del TFG. No compatible con ProMods. Datos: (c) colaboradores de OpenStreetMap (ODbL).");
        Comun.Empaquetar(mod, Path.Combine(salida, "ba11_prueba_e.scs"));
    }

    static Map Abrir(string dir)
    {
        var raiz = Directory.CreateTempSubdirectory("ba11v").FullName; Archivos.Cabecera(raiz);
        Directory.CreateDirectory(Path.Combine(raiz, "europe"));
        foreach (var s in Sectores) foreach (var f in Directory.GetFiles(dir, s + ".*")) File.Copy(f, Path.Combine(raiz, "europe", Path.GetFileName(f)));
        return Map.Open(Path.Combine(raiz, "europe.mbd"));
    }
}
