using System.Numerics;
using TruckLib.ScsMap;

// Anade un objeto a UN sector de Iberia sin reescribir el resto: se inserta en el fichero .aux original
// y todos los demas bytes quedan intactos. Evita que TruckLib recoloque elementos de borde entre sectores.
static class PruebaB
{
    const string Sector = "sec-0013+0011";
    static readonly Vector3 Sitio = new(-49962, 10, 44198);

    public static void Ejecutar(string original, string salida)
    {
        // 1) mapa temporal con solo el objeto, serializado por TruckLib
        var tmp = Directory.CreateTempSubdirectory("ba11b").FullName;
        var m = new Map("t");
        var o = Model.Add(m, Sitio, "0505m", "default", "green");   // brontosaurus_statue, base_share.scs
        o.Scale = new Vector3(6);
        o.ViewDistance = 1400;
        Comun.Caja(o, 30);
        m.Save(tmp, false);
        var n = File.ReadAllBytes(Path.Combine(tmp, "t", Sector + ".aux"));
        // fichero: cabecera 16, n elementos 4, elementos, n nodos 4, nodos, n visibilidad 4
        const int Cab = 16, Nodo = 56;
        if (BitConverter.ToInt32(n, Cab) != 1 || BitConverter.ToInt32(n, n.Length - 4) != 0 || BitConverter.ToInt32(n, n.Length - 8 - Nodo) != 1)
            throw new InvalidDataException("estructura inesperada en el fichero temporal");
        var item = n[(Cab + 4)..(n.Length - 8 - Nodo)];
        var nodo = n[(n.Length - 4 - Nodo)..(n.Length - 4)];

        // 2) localizar el inicio de los nodos en el original, desde el final y sin ambiguedad
        var a = File.ReadAllBytes(Path.Combine(original, Sector + ".aux"));
        var cand = new List<int>();
        for (int k = 0; a.Length - 4 - 8 * k > Cab; k++)
        {
            int p = a.Length - 4 - 8 * k;
            if (BitConverter.ToInt32(a, p) != k) continue;
            for (int c = 1; p - Nodo * c - 4 > Cab; c++)
                if (BitConverter.ToInt32(a, p - Nodo * c - 4) == c) cand.Add(p - Nodo * c - 4);
        }
        if (cand.Count != 1) throw new InvalidDataException($"candidatos a tabla de nodos: {cand.Count}");
        int q = cand[0];

        // 3) insertar
        using var s = new MemoryStream();
        s.Write(a, 0, Cab);
        s.Write(BitConverter.GetBytes(BitConverter.ToInt32(a, Cab) + 1));
        s.Write(a, Cab + 4, q - Cab - 4);
        s.Write(item);
        s.Write(BitConverter.GetBytes(BitConverter.ToInt32(a, q) + 1));
        s.Write(a, q + 4, BitConverter.ToInt32(a, q) * Nodo);
        s.Write(nodo);
        int resto = q + 4 + BitConverter.ToInt32(a, q) * Nodo;
        s.Write(a, resto, a.Length - resto);

        var mod = Path.Combine(salida, "mod_b");
        if (Directory.Exists(mod)) Directory.Delete(mod, true);
        var dest = Directory.CreateDirectory(Path.Combine(mod, "map", "europe")).FullName;
        foreach (var f in Directory.GetFiles(original, Sector + ".*")) File.Copy(f, Path.Combine(dest, Path.GetFileName(f)));
        File.WriteAllBytes(Path.Combine(dest, Sector + ".aux"), s.ToArray());
        Comun.Manifiesto(mod, "BA11 Prueba B: objeto en Zaragoza", "Prueba tecnica del TFG. No compatible con ProMods.");

        // 4) comprobar: se reabre y solo hay un elemento y un nodo mas
        var antes = Abrir(original); var luego = Abrir(dest);
        var nuevos = luego.MapItems.Keys.Except(antes.MapItems.Keys).ToList();
        Console.WriteLine($"elementos {antes.MapItems.Count} -> {luego.MapItems.Count}; nodos {antes.Nodes.Count} -> {luego.Nodes.Count}; perdidos {antes.MapItems.Keys.Except(luego.MapItems.Keys).Count()}");
        foreach (var u in nuevos) Console.WriteLine($"nuevo {u:x16} {((Model)luego.MapItems[u]).Name} en {((Model)luego.MapItems[u]).Node.Position}");
        if (nuevos.Count != 1) throw new InvalidDataException("el resultado no es el esperado");
        Comun.Empaquetar(mod, Path.Combine(salida, "ba11_prueba_b.scs"));
    }

    static Map Abrir(string dir)
    {
        var raiz = Directory.CreateTempSubdirectory("ba11v").FullName;
        Archivos.Cabecera(raiz);
        Directory.CreateDirectory(Path.Combine(raiz, "europe"));
        foreach (var f in Directory.GetFiles(dir, Sector + ".*")) File.Copy(f, Path.Combine(raiz, "europe", Path.GetFileName(f)));
        return Map.Open(Path.Combine(raiz, "europe.mbd"));
    }
}
