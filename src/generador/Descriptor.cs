using System.Numerics;
using TruckLib;
using TruckLib.Models.Ppd;
// Escribe descriptores de pieza (.ppd, version 24). TruckLib 0.1.7 los lee pero no los escribe.
// Estructura deducida de las piezas del juego: 24 enteros (version, 11 cantidades, 12 posiciones) y las tablas seguidas, en ese orden.
// Se comprueba releyendo las piezas de SCS: lo escrito tiene que salir identico (ba11 descriptores).
static class Descriptor
{
    const int Cab = 96, Nodo = 104, Curva = 132;
    static void V(BinaryWriter w, Vector3 v) { w.Write(v.X); w.Write(v.Y); w.Write(v.Z); }
    static void Q(BinaryWriter w, Quaternion q) { w.Write(q.W); w.Write(q.X); w.Write(q.Y); w.Write(q.Z); }
    static byte[] Hacer(Action<BinaryWriter> f) { using var m = new MemoryStream(); using var w = new BinaryWriter(m); f(w); w.Flush(); return m.ToArray(); }
    static byte[] Tabla<T>(IEnumerable<T> l) where T : IBinarySerializable { using var m = new MemoryStream(); using var w = new BinaryWriter(m); foreach (var x in l) x.Serialize(w); w.Flush(); return m.ToArray(); }

    // Bits: 2-3 intermitente derecho/izquierdo..., ver Marcas(); las que no conozca la clase NavCurve se pierden y la prueba lo delata
    public static uint Marcas(NavCurve c) => (c.Blinker == BlinkerType.NoBlinkerForced ? 1u << 2 : 0) | (c.Blinker == BlinkerType.RightBlinker ? 1u << 3 : 0) | (c.Blinker == BlinkerType.LeftBlinker ? 1u << 4 : 0)
        | (uint)c.AllowedVehicles << 5 | (c.LowProbability ? 1u << 13 : 0) | (c.LimitDisplacement ? 1u << 14 : 0) | (c.AdditivePriority ? 1u << 15 : 0) | (uint)(byte)c.PriorityModifier << 16;

    public static byte[] Escribir(PrefabDescriptor d, Func<int, uint> marcas = null)
    {
        marcas ??= i => Marcas(d.NavCurves[i]); int variantes = d.Nodes.Count == 0 ? 0 : d.Nodes.Sum(n => n.TerrainPoints.Count), puntos = d.Nodes.Sum(n => n.TerrainPoints.Sum(t => t.Value.Count));
        byte[] senales = Hacer(w => { foreach (var x in d.Signs) { w.Write(x.Name.Value); V(w, x.Position); Q(w, x.Rotation); w.Write(x.Model.Value); w.Write(x.Part.Value); } }), salidas = Hacer(w => { foreach (var x in d.SpawnPoints) { V(w, x.Position); Q(w, x.Rotation); w.Write((uint)x.Type); w.Write(x.Unknown); } }), mapa = Mapa(d), disparos = Hacer(w => { foreach (var x in d.TriggerPoints) { w.Write(x.TriggerId); w.Write(x.Action.Value); w.Write(x.Range); w.Write(x.ResetDelay); w.Write(x.ResetDistance);
            w.Write((x.ManualActivation ? 1u : 0) | (x.SphereTrigger ? 2u : 0) | (x.PartialActivation ? 4u : 0) | (x.OneTimeActivation ? 8u : 0)); V(w, x.Position); foreach (var n in x.Neighbours) w.Write(n); } }), cruces = Tabla(d.Intersections); byte[] semaforos = Semaforos(d);
        int[] largo = [d.Nodes.Count * Nodo, d.NavCurves.Count * Curva, senales.Length, semaforos.Length, salidas.Length, puntos * 12, puntos * 12, variantes * 8, mapa.Length, disparos.Length, cruces.Length];
        using var m = new MemoryStream(); using var w = new BinaryWriter(m);
        foreach (var n in new[] { 24, d.Nodes.Count, d.NavCurves.Count, d.Signs.Count, d.Semaphores.Count, d.SpawnPoints.Count, puntos, variantes, d.MapPoints.Count, d.TriggerPoints.Count, d.Intersections.Count, d.Unknown.Count }) w.Write(n);
        int pos = Cab; w.Write(pos); foreach (var l in largo) w.Write(pos += l);
        int p = 0, q = 0;
        foreach (var n in d.Nodes)
        {
            int c = n.TerrainPoints.Sum(t => t.Value.Count); w.Write(p); w.Write(c); w.Write(q); w.Write(n.TerrainPoints.Count); p += c; q += n.TerrainPoints.Count;
            V(w, n.Position); V(w, n.Direction); foreach (var x in n.InputLines.Concat(n.OutputLines)) w.Write(x);
        }
        for (int i = 0; i < d.NavCurves.Count; i++)
        {
            var c = d.NavCurves[i]; w.Write(c.Name.Value); w.Write(marcas(i)); var (a, b, e, f) = c.LeadsToNodes; w.Write(a); w.Write(b); w.Write(e); w.Write(f); V(w, c.StartPosition); V(w, c.EndPosition); Q(w, c.StartRotation); Q(w, c.EndRotation); w.Write(c.Length);
            foreach (var x in c.NextLines.Concat(c.PreviousLines)) w.Write(x); w.Write(c.CountNext); w.Write(c.CountPrevious); w.Write(c.SemaphoreId); w.Write(c.TrafficRule.Value); w.Write(c.NewData1Id);
        }
        w.Write(senales); w.Write(semaforos); w.Write(salidas); var T = d.Nodes.SelectMany(n => n.TerrainPoints.SelectMany(t => t.Value)).ToList(); foreach (var t in T) V(w, t.Position); foreach (var t in T) V(w, t.Normal);
        foreach (var n in d.Nodes) { int u = 0; foreach (var t in n.TerrainPoints) { w.Write(u); w.Write(t.Value.Count); u += t.Value.Count; } }
        w.Write(mapa); w.Write(disparos); w.Write(cruces); foreach (var u in d.Unknown) foreach (var x in u) w.Write(x);
        w.Flush(); return m.ToArray();
    }
    // TruckLib deja a cero el ultimo entero: es el numero de vecinos
    static byte[] Mapa(PrefabDescriptor d) { var b = Tabla(d.MapPoints); for (int i = 0; i < d.MapPoints.Count; i++) BitConverter.GetBytes(Vecinos(d, i)).CopyTo(b, i * 48 + 44); return b; }
    // Los huecos van a -1 o a 0 segun la pieza. Con ceros al final, el punto 0 solo cuenta si el tambien tiene a este por vecino.
    static int Vecinos(PrefabDescriptor d, int i)
    {
        var v = d.MapPoints[i].Neighbours; int n = Array.IndexOf(v, -1); if (n >= 0) return n; n = v.Length; while (n > 0 && v[n - 1] == 0) n--;
        return n < v.Length && !v.Take(n).Contains(0) && i != 0 && d.MapPoints[0].Neighbours.Contains(i) ? n + 1 : n;
    }
    static byte[] Semaforos(PrefabDescriptor d)
    {
        using var m = new MemoryStream(); using var w = new BinaryWriter(m);
        foreach (var s in d.Semaphores) { V(w, s.Position); Q(w, s.Rotation); w.Write((uint)s.Type); w.Write(s.SemaphoreId); w.Write(s.Intervals.X); w.Write(s.Intervals.Y); w.Write(s.Intervals.Z); w.Write(s.Intervals.W); w.Write(s.CycleDelay); w.Write(s.Profile.Value); w.Write(0u); }
        w.Flush(); return m.ToArray();
    }

    static readonly System.Text.Json.JsonSerializerOptions Todo = new() { IncludeFields = true, NumberHandling = System.Text.Json.Serialization.JsonNumberHandling.AllowNamedFloatingPointLiterals };
    static string Texto(PrefabDescriptor d) => System.Text.Json.JsonSerializer.Serialize(new { n = d.Nodes.Select(n => new { n.Position, n.Direction, n.InputLines, n.OutputLines, t = n.TerrainPoints.OrderBy(t => t.Key).Select(t => new { t.Key, v = t.Value.Select(q => new { q.Position, q.Normal }) }) }), s = d.Signs.Select(x => new { a = x.Name.Value, x.Position, x.Rotation, b = x.Model.Value, c = x.Part.Value }), p = d.SpawnPoints.Select(x => new { x.Position, x.Rotation, x.Type, x.Unknown }) }, Todo);

    // Relee todas las piezas del juego y compara tabla a tabla
    public static void Comprobar(string juegoDir)
    {
        using var juego = new Juego(juegoDir); string[] N = ["cabecera", "nodos", "curvas", "senales", "semaforos", "salidas", "terreno", "normales", "variantes", "mapa", "disparos", "cruces", "otros"]; int bien = 0, total = 0, otras = 0; var mal = new Dictionary<string, List<string>>(); var bits = new Dictionary<string, int>();
        foreach (var ppd in juego.Unidades.Where(u => u.Key.StartsWith("prefab_model ")).Select(u => Juego.Campo(u.Value, "prefab_desc")).Where(r => r != null && juego.Existe(r)).Distinct())
        {
            using var i = juego.Con(ppd).Open(ppd); using var t = new MemoryStream(); i.CopyTo(t); var b = t.ToArray(); if (BitConverter.ToUInt32(b, 0) != 24) { otras++; continue; }
            total++; byte[] a; PrefabDescriptor d; try { d = PrefabDescriptor.Open(ppd, juego.Con(ppd)); a = Escribir(d); } catch (Exception e) { (mal.TryGetValue(e.GetType().Name, out var l) ? l : mal[e.GetType().Name] = []).Add(ppd); continue; }
            void Falla(string z, string que) => (mal.TryGetValue(z, out var m) ? m : mal[z] = []).Add($"{ppd} {que}"); bool ok = true; int O(byte[] f, int q) => q == 12 ? f.Length : (int)BitConverter.ToUInt32(f, 48 + 4 * q);
            foreach (int q in new[] { 1, 2, 3, 4, 8, 9, 10, 11 })      // tablas de orden fijo: identicas
            {
                var x = b.AsSpan(O(b, q)..O(b, q + 1)); var y = a.AsSpan(O(a, q)..O(a, q + 1)); if (x.SequenceEqual(y)) continue; ok = false; int k = 0; while (k < Math.Min(x.Length, y.Length) && x[k] == y[k]) k++; int fila = q == 1 ? Curva : q == 8 ? 48 : q == 9 ? 48 : q == 10 ? 16 : 1000;
                Falla(N[q + 1] + (q == 1 && k % fila is >= 8 and < 12 ? " (marcas)" : ""), $"byte {k % fila} de la fila {k / fila}");
                if (q == 1) for (int n = 0; n < d.NavCurves.Count; n++) { uint r = BitConverter.ToUInt32(b, O(b, 1) + n * Curva + 8), u = Marcas(d.NavCurves[n]); if (r != u) { var c = d.NavCurves[n]; var z = $"sobran {u & ~r:x8} faltan {r & ~u:x8} {c.Blinker} {c.AllowedVehicles}"; bits[z] = bits.GetValueOrDefault(z) + 1; } }
            }
            var e2 = PrefabDescriptor.Load(a); if (Texto(e2) != Texto(d)) { ok = false; Falla("contenido", "al releer"); }
            if (ok) bien++;
        }
        Console.WriteLine($"piezas de la version 24: {total}; con el mismo contenido {bien}; de otra version {otras}"); foreach (var (k, l) in mal.OrderByDescending(x => x.Value.Count)) Console.WriteLine($"  {k}: {l.Count}, p. ej. {l[0]}"); foreach (var (k, n) in bits.OrderByDescending(x => x.Value).Take(15)) Console.WriteLine($"    {n} x {k}");
    }
}
static class Crudo
{   // Vuelca en crudo los nodos, variantes y primeras filas de cada tabla de una pieza. Uso: ba11 crudo <juego> <ruta.ppd>
    public static void Ver(string juegoDir, string ppd)
    {
        using var juego = new Juego(juegoDir); using var i = juego.Con(ppd).Open(ppd); using var t = new MemoryStream(); i.CopyTo(t); var b = t.ToArray(); uint U(int k) => BitConverter.ToUInt32(b, k); int[] P = [.. Enumerable.Range(0, 12).Select(k => (int)U(48 + 4 * k)), b.Length];
        Console.WriteLine(ppd + "\ncantidades " + string.Join(" ", Enumerable.Range(1, 11).Select(k => U(4 * k)))); string[] N = ["nodos", "curvas", "senales", "semaforos", "salidas", "terreno", "normales", "variantes", "mapa", "disparos", "cruces", "otros"]; int[] C = [1, 2, 3, 4, 5, 6, 6, 7, 8, 9, 10, 11];
        string W(int k) { uint x = U(k); float f = BitConverter.UInt32BitsToSingle(x); return x < 100000 || x > 0xffffff00 ? ((int)x).ToString() : Math.Abs(f) is > 1e-5f and < 1e5f ? f.ToString("F3", System.Globalization.CultureInfo.InvariantCulture) : "x" + x.ToString("x8"); }
        for (int q = 0; q < 12; q++) { int n = (int)U(4 * C[q]), l = P[q + 1] - P[q]; if (n == 0) continue; int f = l / n; Console.WriteLine($"{N[q]}: {n} x {f}"); if (q is 5 or 6) continue; for (int k = 0; k < Math.Min(n, q == 7 ? 24 : 3); k++) Console.WriteLine("   " + string.Join(" ", Enumerable.Range(0, Math.Min(f / 4, 48)).Select(z => W(P[q] + k * f + z * 4)))); }
    }
}
