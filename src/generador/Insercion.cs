using TruckLib.ScsMap;

// Anade elementos a un sector de SCS sin reescribirlo: se insertan bytes y el resto del fichero queda identico.
// Formato 901 de .base y .aux: cabecera 16 | n elementos | elementos | n nodos | nodos (56 bytes) | n visibilidad | uids
// Nodo: uid 8 | posicion 12 | giro 16 | elemento anterior 8 | elemento siguiente 8 | marcas 4
static class Insercion
{
    const int Cab = 16, Nodo = 56;

    // Un nodo de verdad tiene identificador y un giro de modulo 1
    static bool EsNodo(byte[] a, int o)
    {
        float q = 0; for (int i = 0; i < 4; i++) { var v = BitConverter.ToSingle(a, o + 20 + 4 * i); q += v * v; }
        return BitConverter.ToUInt64(a, o) != 0 && MathF.Abs(q - 1) < .01f;
    }

    static int TablaNodos(byte[] a)
    {
        var cand = new List<(int c, int pos)>();
        for (int k = 0; a.Length - 4 - 8 * k > Cab; k++)
        {
            int p = a.Length - 4 - 8 * k;
            if (BitConverter.ToInt32(a, p) != k) continue;
            for (int c = 0; p - Nodo * c - 4 > Cab; c++)
                if (BitConverter.ToInt32(a, p - Nodo * c - 4) == c && (c > 0 ? Enumerable.Range(0, c).All(i => EsNodo(a, p - Nodo * (i + 1))) : BitConverter.ToInt32(a, Cab) == 0)) cand.Add((c, p - Nodo * c - 4));
        }
        // Las marcas de un nodo pueden parecer un contador: esa lectura cae dentro de la verdadera, que es la mayor
        if (cand.Count == 0) throw new InvalidDataException("no se encuentra la tabla de nodos");
        return cand.MaxBy(x => x.c).pos;
    }

    // unir: (nodo provisional, nodo existente). El provisional se descarta y sus referencias pasan al existente.
    public static byte[] Mezclar(byte[] a, byte[] n, (ulong prov, ulong real)? unir)
    {
        if (BitConverter.ToInt32(n, Cab) == 0) return a;
        if (unir is var (pv, _) && unir != null)
            for (int i = Cab; i + 8 <= n.Length; i++) if (BitConverter.ToUInt64(n, i) == pv) BitConverter.GetBytes(unir.Value.real).CopyTo(n, i);
        int q = TablaNodos(a), qn = TablaNodos(n), ca = BitConverter.ToInt32(a, q), cn = BitConverter.ToInt32(n, qn);
        a = (byte[])a.Clone();
        var nodos = new List<byte[]>();
        for (int i = 0; i < cn; i++)
        {
            var b = n[(qn + 4 + i * Nodo)..(qn + 4 + (i + 1) * Nodo)];
            if (unir == null || BitConverter.ToUInt64(b) != unir.Value.real) { nodos.Add(b); continue; }
            int hechos = 0;
            for (int j = 0; j < ca; j++)
            {
                int o = q + 4 + j * Nodo;
                if (BitConverter.ToUInt64(a, o) != unir.Value.real) continue;
                if (BitConverter.ToUInt64(a, o + 44) != 0) throw new InvalidDataException("el nodo ya tiene continuacion");
                for (int e = 8; e < 20; e++) if (a[o + e] != b[e]) throw new InvalidDataException("el nodo provisional no coincide en posicion");
                Array.Copy(b, 44, a, o + 44, 8);        // elemento siguiente: nuestra carretera
                a[o + 52] |= 1;                          // nodo rojo: ahora inicia un elemento
                hechos++;
            }
            if (hechos != 1) throw new InvalidDataException($"nodo existente encontrado {hechos} veces");
        }
        using var s = new MemoryStream();
        s.Write(a, 0, Cab);
        s.Write(BitConverter.GetBytes(BitConverter.ToInt32(a, Cab) + BitConverter.ToInt32(n, Cab)));
        s.Write(a, Cab + 4, q - Cab - 4); s.Write(n, Cab + 4, qn - Cab - 4);
        s.Write(BitConverter.GetBytes(ca + nodos.Count));
        s.Write(a, q + 4, ca * Nodo); foreach (var b in nodos) s.Write(b);
        s.Write(a, q + 4 + ca * Nodo, a.Length - (q + 4 + ca * Nodo));
        return s.ToArray();
    }

    // .data: cabecera 16 | (uid, datos)... | marca final 8
    public static byte[] MezclarDatos(byte[] a, byte[] n)
    {
        if (BitConverter.ToUInt64(a, a.Length - 8) != ulong.MaxValue || BitConverter.ToUInt64(n, n.Length - 8) != ulong.MaxValue) throw new InvalidDataException("marca final");
        return [.. a[..^8], .. n[Cab..]];
    }

    // Abre solo los sectores indicados de una carpeta
    public static Map Abrir(string dir, params string[] sectores)
    {
        var raiz = Directory.CreateTempSubdirectory("ba11v").FullName;
        Archivos.Cabecera(raiz);
        Directory.CreateDirectory(Path.Combine(raiz, "europe"));
        foreach (var s in sectores) foreach (var f in Directory.GetFiles(dir, s + ".*")) File.Copy(f, Path.Combine(raiz, "europe", Path.GetFileName(f)));
        return Map.Open(Path.Combine(raiz, "europe.mbd"));
    }
}
