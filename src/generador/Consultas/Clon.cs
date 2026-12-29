using TruckLib.Models;
using TruckLib.Models.Ppd;
// EXPERIMENTO de la etapa 5: rehace una pieza del juego como pieza propia, leida y escrita con TruckLib, para saber si el juego acepta piezas nuestras.
// Se hace sobre un mod ya montado. Uso: ba11 clon <juego> <mod montado> <pieza> <nombre nuevo> <si|no: copiar la colision>
static class Clon
{
    public static void Hacer(string juegoDir, string mod, string pieza, string nuevo, bool colision)
    {
        using var juego = new Juego(juegoDir); var bloque = juego.Unidades["prefab_model prefab." + pieza]; string pmd = Juego.Campo(bloque, "model_desc"), ppd = Juego.Campo(bloque, "prefab_desc"), raiz = pmd[..^4], dir = Directory.CreateDirectory(Path.Combine(mod, "prefab2", "ba11")).FullName;
        var d = PrefabDescriptor.Open(ppd, juego.Con(ppd)); Console.WriteLine($"{raiz}: version {d.Version}, {d.Nodes.Count} nodos, {d.NavCurves.Count} curvas, {string.Join(",", d.NavCurves.GroupBy(c => c.AllowedVehicles).Select(g => $"{g.Key}={g.Count()}"))}");
        Cabecera(juego, ppd, d); return;
        var m = Model.Open(pmd, juego.Con(pmd)); Console.WriteLine($"{m.Parts.Count} partes, {m.Looks.Count} aspectos, {string.Join(" ", m.Looks[0].Materials.Take(4))}");
        using (var a = new BinaryWriter(File.Create(Path.Combine(dir, nuevo + ".pmd")))) m.SerializePmd(a);
        using (var b = new BinaryWriter(File.Create(Path.Combine(dir, nuevo + ".pmg")))) m.SerializePmg(b);
        foreach (var e in new[] { ".pmd", ".pmg", ".ppd", ".pmc" })
        {
            var f = juego.Con(raiz + e); if (f == null) { Console.WriteLine($"{e}: no existe en el juego"); continue; }
            using var i = f.Open(raiz + e); using var t = new MemoryStream(); i.CopyTo(t); var o = Path.Combine(dir, nuevo + e);
            if (e == ".pmc") { if (colision) File.WriteAllBytes(o, t.ToArray()); Console.WriteLine($".pmc: {t.Length} bytes, {(colision ? "copiada" : "SIN copiar")}"); }
            else { var x = File.ReadAllBytes(o); Console.WriteLine($"{e}: original {t.Length}, nuestro {x.Length}, {(x.AsSpan().SequenceEqual(t.ToArray()) ? "identico" : "distinto")}"); }
        }
        Directory.CreateDirectory(Path.Combine(mod, "def", "world"));
        File.WriteAllText(Path.Combine(mod, "def", "world", "prefab.ba11.sii"), "SiiNunit\n{\n" + bloque.Replace("prefab." + pieza, "prefab." + nuevo).Replace(pmd, $"/prefab2/ba11/{nuevo}.pmd").Replace(ppd, $"/prefab2/ba11/{nuevo}.ppd") + "\n}\n");
        Console.WriteLine(File.ReadAllText(Path.Combine(mod, "def", "world", "prefab.ba11.sii")));
    }

    static void Cabecera(Juego juego, string ppd, PrefabDescriptor d)
    {
        using var i = juego.Con(ppd).Open(ppd); using var t = new MemoryStream(); i.CopyTo(t); var b = t.ToArray(); Console.WriteLine($"{b.Length} bytes; cabecera: " + string.Join(" ", Enumerable.Range(0, 32).Select(k => BitConverter.ToUInt32(b, k * 4))));
        Console.WriteLine($"nodos {d.Nodes.Count} curvas {d.NavCurves.Count} senales {d.Signs.Count} semaforos {d.Semaphores.Count} salidas {d.SpawnPoints.Count} mapa {d.MapPoints.Count} disparos {d.TriggerPoints.Count} cruces {d.Intersections.Count} otros {d.Unknown.Count}:{string.Join(",", d.Unknown.Take(3).Select(u => u.Length))} terreno {d.Nodes.Sum(n => n.TerrainPoints.Sum(q => q.Value.Count))}");
        void Prueba<T>(string n, IEnumerable<T> l) where T : TruckLib.IBinarySerializable { try { using var ms = new MemoryStream(); using var w = new BinaryWriter(ms); int c = 0; foreach (var x in l) { x.Serialize(w); c++; } w.Flush(); var a = ms.ToArray(); int donde = a.Length == 0 ? -1 : b.AsSpan().IndexOf(a); Console.WriteLine($"{n}: {c} elementos, {a.Length} bytes, {(c > 0 ? a.Length / c : 0)} por elemento, en el original en {donde}"); } catch (Exception e) { Console.WriteLine($"{n}: {e.GetType().Name}"); } }
        Prueba("nodos", d.Nodes); Prueba("curvas", d.NavCurves); Prueba("mapa", d.MapPoints); Prueba("disparos", d.TriggerPoints); Prueba("cruces", d.Intersections); Prueba("senales", d.Signs); Prueba("semaforos", d.Semaphores); Prueba("salidas", d.SpawnPoints);
    }
}
