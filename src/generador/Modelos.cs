using System.Drawing;
using System.Globalization;
using System.Numerics;
using System.Text;
using TruckLib;
using TruckLib.Models;

// Escribe los modelos propios (Alcañiz a tamaño real) en el formato del juego, con sus texturas .tobj y su definicion.
// Entrada: salida/replica/modelos.bin, de scripts/replica/fabrica.py. Uso: ba11 modelos <juego> <modelos.bin> <carpeta del mod>
static class Modelos
{
    const string Dir = "/model/ba11";
    public static void Hacer(string juegoDir, string entrada, string mod)
    {
        using var j = new Juego(juegoDir); var carpeta = Path.Combine(mod, "model", "ba11"); Directory.CreateDirectory(carpeta);
        const string muestra = "/model2/building/village_close/village_es/village_close_01_es_ibe.pmd"; var scs = Model.Open(muestra, j.Con(muestra)); var tipo = scs.Variants[0].Attributes[0].Type;
        Console.WriteLine($"SCS: radio de la caja {scs.BoundingBoxDiagonalSize:F2}, diagonal {(scs.BoundingBox.End - scs.BoundingBox.Start).Length():F2}, centro {scs.BoundingBoxCenter}");
        Console.WriteLine($"SCS: {Sentido(scs):P0} de las caras con la normal de (b-a)x(c-a) hacia fuera");
        // .tobj: como el de un enlucido de SCS (se repite), con nuestra ruta
        const string patron = "/material/tiled/plaster_gs_01.tobj"; var crudo = j.Con(patron).Extract(patron)[0];
        foreach (var f in Directory.GetFiles(carpeta, "*.dds")) { var t = Tobj.Load(crudo); t.TexturePaths.Clear(); t.TexturePaths.Add($"{Dir}/{Path.GetFileName(f)}"); t.Save(Path.ChangeExtension(f, ".tobj")); }
        using var r = new BinaryReader(File.OpenRead(entrada)); string S() => Encoding.ASCII.GetString(r.ReadBytes(r.ReadInt32()));
        var mats = Enumerable.Range(0, r.ReadInt32()).Select(_ => S()).ToList(); int n = r.ReadInt32(); var def = new StringBuilder("SiiNunit\n{\n"); double fuera = 0; int vistas = 0;
        for (int i = 0; i < n; i++)
        {
            var nombre = S(); int lods = r.ReadInt32();
            for (int l = 0; l < lods; l++)
            {
                var m = Leer(r, mats, tipo); var fich = nombre + (l == 0 ? "" : $"_lod{l}"); m.Save(carpeta, fich); Pasos(Path.Combine(carpeta, fich + ".pmg")); fuera += Sentido(m);
                var v = Model.Open(Path.Combine(carpeta, fich + ".pmd"));      // releer: lo escrito tiene que ser lo mismo
                if (v.Parts[0].Pieces.Sum(p => p.Triangles.Count) != m.Parts[0].Pieces.Sum(p => p.Triangles.Count)) throw new Exception($"{fich}: al releer no coincide");
            }
            def.Append($"model_def : model.{nombre}\n{{\n\tmodel_desc: \"{Dir}/{nombre}.pmd\"\n\tname: \"{nombre}\"\n"); vistas += lods;
            if (lods > 1) def.Append($"\tstatic_lod_path: 1\n\tstatic_lod_name: 1\n\tstatic_lod_path[0]: \"{Dir}/{nombre}_lod1.pmd\"\n\tstatic_lod_name[0]: \"LOD\"\n\tdynamic_lod_desc: 1\n\tdynamic_lod_dist: 1\n\tdynamic_lod_desc[0]: \"{Dir}/{nombre}_lod1.pmd\"\n\tdynamic_lod_dist[0]: 160\n"); def.Append("}\n\n");
        }
        Directory.CreateDirectory(Path.Combine(mod, "def", "world")); File.WriteAllText(Path.Combine(mod, "def", "world", $"model.ba11_{Path.GetFileNameWithoutExtension(entrada)}.sii"), def.Append("}\n").ToString(), new UTF8Encoding(false));
        Console.WriteLine($"{n} modelos escritos en {carpeta}; caras en el orden contrario a SCS: {fuera / vistas:P1}");
    }
    // Modelo de un triangulo de 2 m bajo tierra, para los cruces: lo que se ve es la malla del suelo
    public static void Vacio(string juegoDir, string carpeta, string nombre)
    {
        using var m = new MemoryStream(); using var w = new BinaryWriter(m); w.Write(1); w.Write(0); w.Write(3); w.Write(1); foreach (var (x, z) in new[] { (0f, 0f), (2f, 0f), (0f, 2f) }) foreach (var f in new[] { x, -8f, z, 0, 1, 0, 0, 0 }) w.Write(f); w.Write(Enumerable.Repeat((byte)128, 12).ToArray()); foreach (ushort i in new ushort[] { 0, 2, 1 }) w.Write(i);
        using var j = new Juego(juegoDir); const string muestra = "/model2/building/village_close/village_es/village_close_01_es_ibe.pmd"; var tipo = Model.Open(muestra, j.Con(muestra)).Variants[0].Attributes[0].Type; m.Position = 0; Leer(new BinaryReader(m), ["enlucido"], tipo, 0).Save(carpeta, nombre); Pasos(Path.Combine(carpeta, nombre + ".pmg"));
    }
    static Model Leer(BinaryReader r, List<string> mats, int tipo, double minimo = 1e-5)
    {
        var m = new Model(); m.Parts.Clear(); m.Looks.Clear(); m.Variants.Clear(); var parte = new Part { Name = "cuerpo" }; m.Parts.Add(parte); Vector3 lo = new(1e9f), hi = new(-1e9f); int n = r.ReadInt32();
        for (int k = 0; k < n; k++)
        {
            int im = r.ReadInt32(); var esp = mats[im].Split('|'); int K = esp.Length > 1 ? esp[1][0] - '0' : 1; bool tan = esp.Length > 1 && esp[1].EndsWith('t');
            // capas de textura como las reparte SCS (ba11 capas): una por hueco de 4 bits, y el relieve usa la primera
            var p = new Piece { Material = (uint)im, UseTextureCoordinates = true, UseTangents = tan, TextureCoordinateWidth = K, TextureCoordinateMask = (K == 1 ? 0xfffffff0 : K == 2 ? 0xffffff10 : 0xfffff210) & (tan ? 0xf0ffffff : 0xffffffff) }; int nv = r.ReadInt32(), nt = r.ReadInt32(); Vector3 a = new(1e9f), b = new(-1e9f); int A = 6 + 2 * K;
            var F = new float[nv * A]; Buffer.BlockCopy(r.ReadBytes(nv * A * 4), 0, F, 0, nv * A * 4); var C = r.ReadBytes(nv * 4);
            for (int v = 0; v < nv; v++)
            {
                var pos = new Vector3(F[v * A], F[v * A + 1], F[v * A + 2]); a = Vector3.Min(a, pos); b = Vector3.Max(b, pos);
                p.Vertices.Add(new Vertex(pos, new(F[v * A + 3], F[v * A + 4], F[v * A + 5])) { Color = Color.FromArgb(C[v * 4 + 3], C[v * 4], C[v * 4 + 1], C[v * 4 + 2]), TextureCoordinates = [.. Enumerable.Range(0, K).Select(q => new Vector2(F[v * A + 6 + 2 * q], F[v * A + 7 + 2 * q]))] });
            }
            for (int t = 0; t < nt; t++) { ushort x = r.ReadUInt16(), y = r.ReadUInt16(), z = r.ReadUInt16(); if (Vector3.Cross(p.Vertices[y].Position - p.Vertices[x].Position, p.Vertices[z].Position - p.Vertices[x].Position).Length() > minimo) p.Triangles.Add(new Triangle(x, z, y)); }      // SCS ordena las caras al reves que nosotros
            if (tan) Tangentes(p);
            (p.BoundingBox, p.BoundingBoxCenter, p.BoundingBoxDiagonalSize) = Caja(a, b); lo = Vector3.Min(lo, a); hi = Vector3.Max(hi, b); parte.Pieces.Add(p);
        }
        (m.BoundingBox, m.BoundingBoxCenter, m.BoundingBoxDiagonalSize) = Caja(lo, hi);
        var look = new Look { Name = "default" }; look.Materials.AddRange(mats.Select(x => $"{Dir}/{x.Split('|')[0]}.mat")); m.Looks.Add(look);
        var va = new Variant("default"); va.Attributes.Add(new PartAttribute { Type = tipo, Tag = "visible", Value = 1 }); m.Variants.Add(va); return m;
    }
    // TruckLib apunta 36 bytes por vertice en las piezas nuevas, sea cual sea su formato; el juego usa ese numero para leerlas (SCS: 36, 44, 52 y 68) y sin el las paredes salen estiradas
    internal static void Pasos(string pmg)
    {
        var b = File.ReadAllBytes(pmg); int I(int p) => BitConverter.ToInt32(b, p); int n = I(4), o = I(84);
        for (int k = 0; k < n; k++)
        {
            int p = o + 100 * k, paso = 28 + 8 * I(p + 12) + (I(p + 84) > 0 ? 16 : 0), fin = k + 1 < n ? I(p + 164) : I(96) + I(100);
            if (I(p + 64) + (long)paso * I(p + 4) != fin) throw new InvalidDataException($"{pmg}: la pieza {k} no mide {paso} bytes por vertice"); BitConverter.GetBytes(paso).CopyTo(b, p + 60);
        }
        File.WriteAllBytes(pmg, b);
    }
    // Tangente = hacia donde crece u; el cuarto numero, el signo que usa SCS
    static void Tangentes(Piece p)
    {
        foreach (var v in p.Vertices) v.Tangent = new Vector4(1, 0, 0, 1);
        foreach (var t in p.Triangles)
        {
            var (a, b, c) = (p.Vertices[t.A], p.Vertices[t.B], p.Vertices[t.C]); Vector3 e1 = b.Position - a.Position, e2 = c.Position - a.Position; Vector2 d1 = b.TextureCoordinates[0] - a.TextureCoordinates[0], d2 = c.TextureCoordinates[0] - a.TextureCoordinates[0];
            float det = d1.X * d2.Y - d2.X * d1.Y; if (MathF.Abs(det) < 1e-12f) continue; var T = Vector3.Normalize((e1 * d2.Y - e2 * d1.Y) / det); var B = (e2 * d1.X - e1 * d2.X) / det; if (!float.IsFinite(T.X)) continue;
            float w = Vector3.Dot(Vector3.Cross(a.Normal, T), B) < 0 ? 1 : -1; a.Tangent = b.Tangent = c.Tangent = new Vector4(T, w);
        }
    }
    static (AxisAlignedBox, Vector3, float) Caja(Vector3 a, Vector3 b) => (new AxisAlignedBox { Start = a, End = b }, (a + b) / 2, (b - a).Length() / 2);
    // Parte de los triangulos cuyo orden da una normal del mismo lado que la de sus vertices
    static double Sentido(Model m)
    {
        int si = 0, no = 0;
        foreach (var p in m.Parts) foreach (var z in p.Pieces) foreach (var t in z.Triangles)
        { var (a, b, c) = (z.Vertices[t.A], z.Vertices[t.B], z.Vertices[t.C]); if (Vector3.Dot(Vector3.Cross(b.Position - a.Position, c.Position - a.Position), a.Normal) > 0) si++; else no++; }
        return si / (double)Math.Max(1, si + no);
    }
}
