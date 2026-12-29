using System.IO.Compression;
using System.Numerics;
using System.Reflection;
using System.Text;
using TruckLib.ScsMap;

static class Comun
{
    // TruckLib no calcula las cajas de los elementos y sin ellas el juego no los dibuja (o falla).
    // Formato: ejes x, y, z, (x+z)/2, (x-z)/2, descrito en el wiki map-docs.
    static readonly PropertyInfo Kdop = typeof(MapItem).GetProperty("Kdop", BindingFlags.NonPublic | BindingFlags.Instance);
    static readonly MethodInfo NodosDe = typeof(MapItem).GetMethod("GetItemNodes", BindingFlags.NonPublic | BindingFlags.Instance);

    public static void Caja(MapItem item, float margen)
    {
        var p = ((IEnumerable<INode>)NodosDe.Invoke(item, null)).Where(n => n != null).Select(n => n.Position).ToList();
        Caja(item, p.Aggregate(Vector3.Min) - new Vector3(margen), p.Aggregate(Vector3.Max) + new Vector3(margen));
    }

    public static void Caja(MapItem item, Vector3 a, Vector3 b)
    {
        var k = (KdopBounds)Kdop.GetValue(item);
        float[] lo = [a.X, a.Y, a.Z, (a.X + a.Z) / 2, (a.X - b.Z) / 2], hi = [b.X, b.Y, b.Z, (b.X + b.Z) / 2, (b.X - a.Z) / 2];
        lo.CopyTo(k.Minimums, 0); hi.CopyTo(k.Maximums, 0);
    }

    // Comprueba, contra un mapa original, que nuestra formula coincide con las cajas de SCS
    public static KdopBounds LeerCaja(MapItem i) => (KdopBounds)Kdop.GetValue(i);

    // La caja tiene que rodear los nodos del elemento: TruckLib deja una de relleno (1 a 2) que esta a kilometros
    public static bool CajaBuena(MapItem i)
    {
        var c = LeerCaja(i); bool Dentro(float v, int e) => v >= c.Minimums[e] - 1 && v <= c.Maximums[e] + 1;
        return ((IEnumerable<INode>)NodosDe.Invoke(i, null)).Where(n => n != null).All(n => Dentro(n.Position.X, 0) && Dentro(n.Position.Z, 2));
    }

    public static void Empaquetar(string carpeta, string scs)
    {
        File.Delete(scs);
        using var zip = ZipFile.Open(scs, ZipArchiveMode.Create);
        foreach (var f in Directory.GetFiles(carpeta, "*", SearchOption.AllDirectories).Order())
        {
            var e = zip.CreateEntry(Path.GetRelativePath(carpeta, f).Replace('\\', '/'), CompressionLevel.NoCompression);
            e.LastWriteTime = new DateTimeOffset(2026, 1, 1, 0, 0, 0, TimeSpan.Zero);      // fecha fija: mismo contenido, mismo fichero
            using var o = e.Open(); using var i = File.OpenRead(f); i.CopyTo(o);
        }
        Console.WriteLine($"{scs}: {new FileInfo(scs).Length / 1024} KB");
    }

    public static void Escribir(string carpeta, string ruta, string texto)
    {
        var f = Path.Combine(carpeta, ruta);
        Directory.CreateDirectory(Path.GetDirectoryName(f));
        File.WriteAllText(f, texto.Replace("\r\n", "\n"), new UTF8Encoding(false));
    }

    public static void Manifiesto(string carpeta, string nombre, string descripcion)
    {
        Escribir(carpeta, "manifest.sii", $$"""
        SiiNunit
        {
        mod_package : .ba11.package
        {
        	package_version: "0.0.1"
        	display_name: "{{nombre}}"
        	author: "Ruben (TFG)"
        	category[]: "map"
        	compatible_versions[]: "1.52.*"
        	dlc_dependencies[]: "dlc_iberia"
        	description_file: "descripcion.txt"
        }
        }
        """);
        Escribir(carpeta, "descripcion.txt", descripcion);
    }
}
