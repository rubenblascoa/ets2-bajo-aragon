using System.Diagnostics;
using System.Security.Cryptography;
using TruckLib.ScsMap;

// Abre un mapa, lo guarda sin cambios y compara. Informa de cualquier diferencia.
static class PruebaA
{
    public static void Ejecutar(string mbd, string salida)
    {
        var t = Stopwatch.StartNew();
        var map = Map.Open(mbd);
        Console.WriteLine($"abierto en {t.Elapsed.TotalSeconds:F1} s: {map.Sectors.Count} sectores, {map.MapItems.Count} elementos, {map.Nodes.Count} nodos");
        Console.WriteLine($"cabecera: escala normal={map.NormalScale} ciudad={map.CityScale} correcciones={map.EuropeMapUiCorrections}");
        Directory.CreateDirectory(salida);
        map.Save(salida, false);
        var origen = Path.Combine(Path.GetDirectoryName(mbd), map.Name);
        var nuevo = Path.Combine(salida, map.Name);
        foreach (var ext in new[] { ".base", ".data", ".aux", ".snd", ".desc", ".layer" })
        {
            var a = Directory.GetFiles(origen, "*" + ext).ToDictionary(Path.GetFileName);
            var b = Directory.GetFiles(nuevo, "*" + ext).ToDictionary(Path.GetFileName);
            int igual = 0, tam = 0, dist = 0;
            string ejemplo = null;
            foreach (var n in a.Keys.Intersect(b.Keys))
            {
                byte[] x = File.ReadAllBytes(a[n]), y = File.ReadAllBytes(b[n]);
                if (x.AsSpan().SequenceEqual(y)) igual++;
                else { if (x.Length == y.Length) tam++; else dist++; ejemplo ??= $"{n} {x.Length}->{y.Length}"; }
            }
            Console.WriteLine($"{ext,-6} originales={a.Count} guardados={b.Count} identicos={igual} mismo tamano={tam} distinto tamano={dist} faltan={a.Keys.Except(b.Keys).Count()} nuevos={b.Keys.Except(a.Keys).Count()} {ejemplo}");
        }
        var c1 = File.ReadAllBytes(mbd); var c2 = File.ReadAllBytes(Path.Combine(salida, map.Name + ".mbd"));
        Console.WriteLine($"mbd identico: {c1.AsSpan().SequenceEqual(c2)}");
        // reabrir y contar por tipo
        var otro = Map.Open(Path.Combine(salida, map.Name + ".mbd"));
        var g1 = map.MapItems.Values.GroupBy(i => i.ItemType).ToDictionary(g => g.Key, g => g.Count());
        var g2 = otro.MapItems.Values.GroupBy(i => i.ItemType).ToDictionary(g => g.Key, g => g.Count());
        foreach (var k in g1.Keys.Union(g2.Keys).Order())
            if (g1.GetValueOrDefault(k) != g2.GetValueOrDefault(k)) Console.WriteLine($"DIFERENCIA {k}: {g1.GetValueOrDefault(k)} -> {g2.GetValueOrDefault(k)}");
        Console.WriteLine($"mismos UID elementos: {map.MapItems.Keys.ToHashSet().SetEquals(otro.MapItems.Keys)}; nodos: {map.Nodes.Keys.ToHashSet().SetEquals(otro.Nodes.Keys)}; total {t.Elapsed.TotalSeconds:F1} s");
        Console.WriteLine(string.Join(", ", g1.OrderByDescending(k => k.Value).Take(12).Select(k => $"{k.Key}={k.Value}")));
    }
}
