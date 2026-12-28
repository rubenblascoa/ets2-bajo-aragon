using System.Numerics;
using TruckLib.ScsMap;

static class Consulta
{
    // Informa del reparto entre sectores y busca carreteras rectas y despejadas cerca de una ciudad
    public static void Sector(string mbd, string rehecho, string ciudad)
    {
        var map = Map.Open(mbd);
        var otro = Map.Open(rehecho);
        double max = 0; int movidos = 0;
        foreach (var (uid, n) in map.Nodes)
        {
            var d = Vector3.Distance(n.Position, otro.Nodes[uid].Position);
            if (d > 0) { movidos++; max = Math.Max(max, d); }
        }
        Console.WriteLine($"nodos con posicion distinta tras guardar: {movidos} de {map.Nodes.Count}; maximo {max * 1000:F1} mm");
        var c = map.MapItems.Values.OfType<CityArea>().Where(x => x.Name.ToString().Contains(ciudad)).ToList();
        foreach (var a in c) Console.WriteLine($"ciudad {a.Name} {a.Node.Position} {a.Width}x{a.Height} sector {Map.GetSectorOfCoordinate(a.Node.Position)}");
        var p = c[0].Node.Position;
        var ocupado = map.Nodes.Values.Where(n => n.ForwardItem is not (Road or Terrain or Compound or Sound or TrafficArea)).Select(n => n.Position).Where(q => Vector3.Distance(q, p) < 2500).ToList();
        var rs = map.MapItems.Values.OfType<Road>().Where(r => r.Length > 60 && Vector3.Distance(r.Node.Position, p) < 2200)
            .Select(r =>
            {
                Vector3 a = r.Node.Position, b = r.ForwardNode.Position, m = (a + b) / 2, d = Vector3.Normalize(b - a);
                var der = new Vector3(-d.Z, 0, d.X);
                var sitio = m + der * 35;
                return (r, a, b, sitio, recta: Vector3.Distance(a, b) / r.Length, libre: ocupado.Count == 0 ? 999 : ocupado.Min(q => Vector2.Distance(new(q.X, q.Z), new(sitio.X, sitio.Z))));
            }).Where(x => x.recta > 0.998 && x.libre > 18 && Math.Abs(x.a.Y - x.b.Y) < 3).OrderBy(x => Vector3.Distance(x.sitio, p)).Take(14);
        foreach (var x in rs) Console.WriteLine($"{x.r.RoadType,-12} L={x.r.Length:F0} {x.a} -> {x.b} sitio {x.sitio} libre {x.libre:F0} m, a {Vector3.Distance(x.sitio, p):F0} m, sector {Map.GetSectorOfCoordinate(x.sitio)}");
        foreach (var m in map.MapItems.Values.OfType<Model>().Where(m => Vector3.Distance(m.Node.Position, p) < 800).Take(3))
            Console.WriteLine($"modelo {m.Name} {m.Variant}/{m.Look} nodo {m.Node.Position} escala {m.Scale}");
    }
}

static class Puertos
{
    // Como colocan los puertos en Iberia: elemento Ferry, prefab asociado y carreteras unidas
    public static void Ver(string mbd)
    {
        var map = Map.Open(mbd);
        foreach (var f in map.MapItems.Values.OfType<Ferry>())
        {
            Console.WriteLine($"ferry {f.Port} nodo {f.Node.Position} rot {f.Node.Rotation} descarga {f.UnloadOffset} tren={f.TrainTransport} prefab={f.Prefab?.Uid:x}");
            if (f.Prefab is Prefab p0) { var e = Vector3.Normalize((p0.Nodes[1].Position - p0.Nodes[0].Position) with { Y = 0 }); var ro = p0.Nodes[0].BackwardItem as Road ?? p0.Nodes[0].ForwardItem as Road; Console.WriteLine($"  frente nodo0 {Vector3.Transform(-Vector3.UnitZ, p0.Nodes[0].Rotation)} frente nodo1 {Vector3.Transform(-Vector3.UnitZ, p0.Nodes[1].Rotation)} eje {e} origen {p0.Origin}; carretera {ro?.RoadType} desde {ro?.Node.Position}"); }
            if (f.Prefab is Prefab p)
                Console.WriteLine($"  prefab {p.Model} {p.Variant}/{p.Look} nodos {string.Join(" ", p.Nodes.Select(n => $"{n.Position} [{n.BackwardItem?.GetType().Name}/{n.ForwardItem?.GetType().Name}]"))}");
        }
        var g = map.MapItems.Values.OfType<Road>().GroupBy(r => r.RoadType.ToString()).OrderByDescending(x => x.Count()).Take(25);
        Console.WriteLine("carreteras mas usadas: " + string.Join(", ", g.Select(x => $"{x.Key}={x.Count()}")));
        foreach (var r in map.MapItems.Values.OfType<Road>().Where(r => r.RoadType.ToString() == "ibe17").Take(2))
            Console.WriteLine($"{r.RoadType} mat {r.Material} izq {r.Left.Look}/{r.Left.Variant}/{r.Left.LeftEdge}/{r.Left.RightEdge} terr {r.Left.Terrain.Profile} {r.Left.Terrain.Size} matQ {string.Join(",", r.Left.Terrain.QuadData.BrushMaterials.Select(b => b.Name))} ai={r.AiVehicles} ui={r.ShowInUiMap} dlc={r.DlcGuard}");
        foreach (var d in map.MapItems.Values.OfType<Road>().GroupBy(r => r.DlcGuard)) Console.WriteLine($"DlcGuard {d.Key}: {d.Count()}");
    }
}

static class Reglas
{
    // Reglas de trafico que usa SCS en Iberia y muestra de carretera local
    public static void Ver(string mbd)
    {
        var map = Map.Open(mbd);
        Console.WriteLine("areas: " + string.Join(", ", map.MapItems.Values.OfType<TrafficArea>().GroupBy(t => t.Rule.ToString()).OrderByDescending(g => g.Count()).Take(30).Select(g => $"{g.Key}={g.Count()}")));
        Console.WriteLine("trayectorias: " + string.Join(", ", map.MapItems.Values.OfType<Trajectory>().SelectMany(t => t.Rules).GroupBy(t => t.Rule.ToString()).OrderByDescending(g => g.Count()).Take(30).Select(g => $"{g.Key}={g.Count()}")));
        foreach (var t in map.MapItems.Values.OfType<TrafficArea>().Where(t => t.Rule.ToString().StartsWith("limit")).Take(2))
            Console.WriteLine($"area {t.Rule} alcance {t.Range} etiquetas {string.Join("/", t.Tags)} nodos {string.Join(" ", t.Nodes.Select(n => n.Position))}");
        foreach (var r in map.MapItems.Values.OfType<Road>().Where(r => r.RoadType.ToString() == "ibe14" && r.Length > 50 && r.Left.Terrain.Size > 40).Take(4))
            Console.WriteLine($"ibe14 mat={r.Material} L={r.Length:F0} vista={r.ViewDistance} izq: {r.Left.Look}/{r.Left.Variant} bordes {r.Left.LeftEdge}/{r.Left.RightEdge} terr {r.Left.Terrain.Profile} coef {r.Left.Terrain.Coefficient} {r.Left.Terrain.Size} m; mats {string.Join(",", r.Left.Terrain.QuadData.BrushMaterials.Select(b => b.Name).Distinct())}; der: {r.Right.Look}/{r.Right.Variant} {r.Right.LeftEdge}/{r.Right.RightEdge}; res {r.Resolution}");
        Console.WriteLine("materiales de terreno: " + string.Join(", ", map.MapItems.Values.OfType<Terrain>().SelectMany(t => t.Left.Terrain.QuadData.BrushMaterials).GroupBy(b => b.Name.ToString()).OrderByDescending(g => g.Count()).Take(14).Select(g => $"{g.Key}={g.Count()}")));
    }
}

static class VerPrefab
{
    public static void Ver(string scs, string ppd)
    {
        using var fs = TruckLib.HashFs.HashFsReader.Open(scs);
        var d = TruckLib.Models.Ppd.PrefabDescriptor.Open(ppd, fs);
        for (int i = 0; i < d.Nodes.Count; i++) Console.WriteLine($"ppd nodo {i}: pos {d.Nodes[i].Position} dir {d.Nodes[i].Direction}");
        foreach (var s in d.SpawnPoints) Console.WriteLine($"spawn {s.Type} {s.Position}");
        foreach (var pr in d.GetType().GetProperties())
            if (pr.GetValue(d) is System.Collections.IList l && l.Count > 0)
            {
                Console.WriteLine($"{pr.Name}: {l.Count}");
                if (pr.Name is "TriggerPoints" or "SpawnPoints" or "MapPoints" or "Signs") foreach (var x in l) Console.WriteLine("   " + string.Join("; ", x!.GetType().GetProperties().Select(q => q.Name + "=" + q.GetValue(x))));
            }
        if (d.Nodes.Count != 2) return;
        var p = Prefab.Add(new Map("x"), Vector3.Zero, "dlc_no_39", d, Quaternion.Identity);
        foreach (var n in p.Nodes) Console.WriteLine($"TruckLib nodo {n.Position} frente {Vector3.Transform(-Vector3.UnitZ, n.Rotation)}");
    }
}
