using TruckLib.ScsMap;

// Como esta vestida una carretera concreta: arcenes, lineas, quitamiedos, objetos y terreno. Uso: ba11 ficha <carpeta> <uid>... -- <sector>...
static class Ficha
{
    public static void Ver(string dir, string[] resto)
    {
        int c = Array.IndexOf(resto, "--"); var m = Insercion.Abrir(dir, resto[(c + 1)..]);
        foreach (var u in resto[..c].Select(x => Convert.ToUInt64(x, 16)))
        {
            if (m.MapItems[u] is not Road r) { Console.WriteLine($"{u:x} es {m.MapItems[u].GetType().Name}"); continue; }
            Console.WriteLine($"{u:x} {r.RoadType} largo {r.Length:F0} centro {r.CenterMaterial}");
            foreach (var (l, n) in new[] { (r.Right, "der"), (r.Left, "izq") })
                Console.WriteLine($"  {n}: aspecto {l.Look} lineas '{l.Variant}' bordes '{l.LeftEdge}' '{l.RightEdge}' quitamiedos [{string.Join(' ', l.Railings.Models.Select(q => $"{q.Model}@{q.Offset}"))}] objetos [{string.Join(' ', l.Models.Select(q => $"{q.Name}@{q.Offset}/{q.Distance}"))}] terreno {l.Terrain.Size} {l.Terrain.Profile} x{l.Terrain.Coefficient} suelos [{string.Join(' ', l.Terrain.QuadData.BrushMaterials.Select(q => q.Name))}] plantas [{string.Join(' ', l.Vegetation.Select(q => $"{q.Name}:{q.Density}@{q.From}-{q.To}"))}]");
            foreach (var (l, n) in new[] { (r.Right, "der"), (r.Left, "izq") })
            {   // alturas de la ultima columna de terreno, donde se corta la carretera
                var q = l.Terrain.QuadData; Console.WriteLine($"  {n}: rejilla {q.Cols}x{q.Rows}, {q.Offsets.Count} vertices tocados; ultima columna: {string.Join("  ", q.Offsets.Where(o => o.X == q.Cols).OrderBy(o => o.Y).Select(o => $"{o.Y}:{o.Data.X:F1},{o.Data.Y:F2},{o.Data.Z:F1}"))}");
            }
        }
    }
}
