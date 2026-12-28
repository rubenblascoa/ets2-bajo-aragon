using System.Numerics;
using TruckLib.ScsMap;

// Busca como hace el juego los pasos (ferry/tren) y donde terminan carreteras sin continuacion
static class Paso
{
    public static void Ferris(string mbd)
    {
        var map = Map.Open(mbd);
        foreach (var f in map.MapItems.Values.OfType<Ferry>().OrderBy(f => f.TrainTransport))
        {
            var p = f.Prefab as Prefab;
            var o = map.MapItems.Values.OfType<Trigger>().Where(t => t.Nodes.Any(n => Vector3.Distance(n.Position, f.Node.Position) < 60)).SelectMany(t => t.Actions).Select(a => a.Name.ToString()).Distinct();
            Console.WriteLine($"{f.Port} tren={f.TrainTransport} escena={f.Cutscene} prefab={p?.Model.ToString() ?? "NINGUNO"} {p?.Variant} nodos={p?.Nodes.Count} disparadores=[{string.Join(" ", o)}] {f.Node.Position}");
        }
        Console.WriteLine("acciones: " + string.Join(", ", map.MapItems.Values.OfType<Trigger>().SelectMany(t => t.Actions).GroupBy(a => a.Name.ToString()).OrderByDescending(g => g.Count()).Take(40).Select(g => $"{g.Key}={g.Count()}")));
    }

    public static void Finales(string mbd, float x0, float x1, float z0, float z1)
    {
        var map = Map.Open(mbd);
        // componentes conexas del trafico a traves de nodos compartidos
        var padre = new Dictionary<ulong, ulong>();
        ulong R(ulong a) { while (padre[a] != a) a = padre[a] = padre[padre[a]]; return a; }
        var its = map.MapItems.Values.Where(i => i is Road or Prefab).ToList();
        foreach (var i in its) padre[i.Uid] = i.Uid;
        foreach (var n in map.Nodes.Values)
            if (n.ForwardItem is Road or Prefab && n.BackwardItem is Road or Prefab && padre.ContainsKey(n.ForwardItem.Uid) && padre.ContainsKey(n.BackwardItem.Uid)) padre[R(n.ForwardItem.Uid)] = R(n.BackwardItem.Uid);
        var tam = its.GroupBy(i => R(i.Uid)).ToDictionary(g => g.Key, g => g.Count());
        foreach (var r in its.OfType<Road>())
            foreach (var (n, otro, ini) in new[] { (r.Node, r.Node.BackwardItem, true), (r.ForwardNode, r.ForwardNode.ForwardItem, false) })
            {
                var p = n.Position;
                if (otro != null || p.X < x0 || p.X > x1 || p.Z < z0 || p.Z > z1) continue;
                var barr = map.MapItems.Values.OfType<Model>().Where(m => Vector3.Distance(m.Node.Position, p) < 90).Select(m => m.Name.ToString()).Distinct().Take(6);
                Console.WriteLine($"{r.RoadType} {r.Uid:x16} {(ini ? "inicio" : "final")} {p} L={r.Length:F0} red={tam[R(r.Uid)]} ui={r.ShowInUiMap} ia={r.AiVehicles} sector {Map.GetSectorOfCoordinate(p)} cerca: {string.Join(" ", barr)}");
            }
    }
}

static class Paso2
{
    public static void Ver(string mbd, string accion, string uid)
    {
        var map = Map.Open(mbd);
        foreach (var t in map.MapItems.Values.OfType<Trigger>().Where(t => t.Actions.Any(a => a.Name.ToString() == accion)))
        {
            Console.WriteLine($"disparador {t.Uid:x} nodos {string.Join(" ", t.Nodes.Select(n => n.Position))}");
            foreach (var p in t.GetType().GetProperties()) { object v; try { v = p.GetValue(t); } catch { continue; } Console.Write($" {p.Name}={v};"); }
            foreach (var a in t.Actions) { Console.WriteLine(); foreach (var p in a.GetType().GetProperties()) { var v = p.GetValue(a); Console.Write($"  {p.Name}={(v is System.Collections.IEnumerable e and not string ? "[" + string.Join("|", e.Cast<object>()) + "]" : v)};"); } }
            Console.WriteLine();
            foreach (var c in map.MapItems.Values.OfType<CityArea>().OrderBy(c => Vector3.Distance(c.Node.Position, t.Nodes[0].Position)).Take(1)) Console.WriteLine($" ciudad cercana {c.Name} a {Vector3.Distance(c.Node.Position, t.Nodes[0].Position):F0} m");
        }
        // recorrido hacia atras desde la carretera cortada
        MapItem i = (MapItem)map.MapItems[Convert.ToUInt64(uid, 16)];
        for (int k = 0; k < 14 && i != null; k++)
        {
            if (i is Road r)
            {
                Console.WriteLine($"{r.RoadType} {r.Uid:x} {r.Node.Position} -> {r.ForwardNode.Position} L={r.Length:F0} ui={r.ShowInUiMap} pared={r.Boundary} choque={r.Collision} ia={r.AiVehicles} izq {r.Left.Look}/{r.Left.Variant} terr {r.Left.Terrain.Size} der {r.Right.Look} terr {r.Right.Terrain.Size} rotF {r.ForwardNode.Rotation} pais {r.Node.ForwardCountry}");
                i = r.Node.BackwardItem as MapItem;
            }
            else if (i is Prefab p) { Console.WriteLine($"PREFAB {p.Model} {p.Variant} {string.Join(" ", p.Nodes.Select(n => $"{n.Position}[{n.BackwardItem?.GetType().Name}/{n.ForwardItem?.GetType().Name}]"))}"); break; }
        }
    }
}
