using System.Numerics;
using TruckLib.ScsMap;
// Elementos con algun nodo a menos de un radio de un punto. Uso: ba11 junto <carpeta de sectores> x z radio <sector>...
static class Junto
{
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
