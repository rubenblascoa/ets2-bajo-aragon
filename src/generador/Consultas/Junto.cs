using System.Numerics;
using TruckLib.ScsMap;
// Elementos con algun nodo a menos de un radio de un punto. Uso: ba11 junto <carpeta de sectores> x z radio <sector>...
static class Junto
{
    // Junto a cada senal de un modelo: el resto de elementos, con los disparadores completos. Uso: ba11 radar <juego> <senal> <radio> <sector>...
    public static void Radar(string juegoDir, string senal, float radio, string[] sectores)
    {
        using var juego = new Juego(juegoDir); var dir = Directory.CreateTempSubdirectory("ba11r").FullName; foreach (var s in sectores) juego.Sector(s, dir);
        var m = Insercion.Abrir(dir, sectores);
        foreach (var c in m.MapItems.Values.OfType<Sign>().Where(s => s.Model.ToString() == senal))
        {
            Console.WriteLine($"RADAR {c.Node.Position}");
            foreach (var t in m.MapItems.Values.OfType<Trigger>().Where(t => t.Nodes.Any(n => Vector3.Distance(n.Position, c.Node.Position) < radio)))
                Console.WriteLine($"  Trigger rango {t.Range} etiquetas [{string.Join(",", t.Tags)}] {System.Text.Json.JsonSerializer.Serialize(t.Actions.Select(a => new { n = a.Name.ToString(), a.NumParams, a.StringParams, tg = a.TargetTags.Select(x => x.ToString()), a.TargetRange, tipo = a.Type.ToString() }))} nodos {string.Join(" ", t.Nodes.Select(n => (n.Position - c.Node.Position).ToString("F1")))} {string.Join(",", t.GetType().GetProperties().Where(p => p.PropertyType == typeof(bool)).Select(p => $"{p.Name}={p.GetValue(t)}"))}");
            foreach (var a in m.MapItems.Values.OfType<Sign>().Where(a => a != c && Vector3.Distance(a.Node.Position, c.Node.Position) < radio)) Console.WriteLine($"  senal {a.Model} {(a.Node.Position - c.Node.Position):F1} plantilla {a.SignTemplate}");
        }
    }

    // Disparadores que llevan una accion, con sus parametros. Uso: ba11 acciones <juego> <accion> <sector>...
    public static void Acciones(string juegoDir, string accion, string[] sectores)
    {
        using var juego = new Juego(juegoDir); var dir = Directory.CreateTempSubdirectory("ba11a").FullName; foreach (var s in sectores) juego.Sector(s, dir);
        foreach (var t in Insercion.Abrir(dir, sectores).MapItems.Values.OfType<Trigger>().Where(t => t.Actions.Any(a => a.Name.ToString() == accion)))
            Console.WriteLine($"[{string.Join(",", t.Tags)}] nodos {t.Nodes.Count} parcial {t.PartialActivation} vehiculo {t.VehicleActivation} orientado {t.OrientedActivation} :: " + string.Join(" | ", t.Actions.Select(a => $"{a.Name}({a.Type}) num[{string.Join(",", a.NumParams)}] txt[{string.Join(";", a.StringParams)}]")) + $" @ {t.Nodes[0].Position:F0}");
    }

    public static void Ver(string dir, float x, float z, float radio, string[] sectores)
    {
        foreach (var i in Insercion.Abrir(dir, sectores).MapItems.Values)
        {
            var n = Validador.Nodos(i).ToList(); if (n.Count == 0) { Console.WriteLine($"SIN NODOS {i.ItemType} {i.Uid:x}"); continue; }
            var d = n.Min(k => Vector2.Distance(new(k.Position.X, k.Position.Z), new(x, z))); if (d > radio) continue;
            var q = i switch { Road r => $"{r.RoadType} largo {r.Length:F1} filas {r.Right.Terrain.QuadData.Rows}", Prefab p => $"{p.Model} origen {p.Origin} esclavos {p.SlaveItems.Count}", Model m => m.Name.ToString(), _ => "" };
            Console.WriteLine($"{d,5:F0} m {i.ItemType} {i.Uid:x} {q} | {string.Join(" ", n.Take(4).Select(k => $"[{k.Position.X:F0},{k.Position.Y:F1},{k.Position.Z:F0} rojo={(k as Node)?.IsRed} ant={(k.BackwardItem as MapItem)?.ItemType.ToString() ?? k.BackwardItem?.GetType().Name} sig={(k.ForwardItem as MapItem)?.ItemType.ToString() ?? k.ForwardItem?.GetType().Name}]"))}");
        }
    }
}
