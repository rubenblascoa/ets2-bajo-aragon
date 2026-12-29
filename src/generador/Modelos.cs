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
                var m = Leer(r, mats, tipo); var fich = nombre + (l == 0 ? "" : $"_lod{l}"); m.Save(carpeta, fich); fuera += Sentido(m);
                var v = Model.Open(Path.Combine(carpeta, fich + ".pmd"));      // releer: lo escrito tiene que ser lo mismo
                if (v.Parts[0].Pieces.Sum(p => p.Triangles.Count) != m.Parts[0].Pieces.Sum(p => p.Triangles.Count)) throw new Exception($"{fich}: al releer no coincide");
            }
            def.Append($"model_def : model.{nombre}\n{{\n\tmodel_desc: \"{Dir}/{nombre}.pmd\"\n\tname: \"{nombre}\"\n"); vistas += lods;
            if (lods > 1) def.Append($"\tstatic_lod_path: 1\n\tstatic_lod_name: 1\n\tstatic_lod_path[0]: \"{Dir}/{nombre}_lod1.pmd\"\n\tstatic_lod_name[0]: \"LOD\"\n\tdynamic_lod_desc: 1\n\tdynamic_lod_dist: 1\n\tdynamic_lod_desc[0]: \"{Dir}/{nombre}_lod1.pmd\"\n\tdynamic_lod_dist[0]: 160\n"); def.Append("}\n\n");
        }
        Directory.CreateDirectory(Path.Combine(mod, "def", "world")); File.WriteAllText(Path.Combine(mod, "def", "world", $"model.ba11_{Path.GetFileNameWithoutExtension(entrada)}.sii"), def.Append("}\n").ToString(), new UTF8Encoding(false));
        Console.WriteLine($"{n} modelos escritos en {carpeta}; caras en el orden contrario a SCS: {fuera / vistas:P1}");
    }
    // Modelo de un triangulo de 1 cm bajo tierra, para los cruces: lo que se ve es la malla del suelo
    public static void Vacio(string juegoDir, string carpeta, string nombre)
    {
        using var m = new MemoryStream(); using var w = new BinaryWriter(m); w.Write(1); w.Write(0); w.Write(3); w.Write(1); foreach (var (x, z) in new[] { (0f, 0f), (.01f, 0f), (0f, .01f) }) foreach (var f in new[] { x, -6f, z, 0, 1, 0, 0, 0 }) w.Write(f); w.Write(Enumerable.Repeat((byte)128, 12).ToArray()); foreach (ushort i in new ushort[] { 0, 2, 1 }) w.Write(i);
        using var j = new Juego(juegoDir); const string muestra = "/model2/building/village_close/village_es/village_close_01_es_ibe.pmd"; var tipo = Model.Open(muestra, j.Con(muestra)).Variants[0].Attributes[0].Type; m.Position = 0; Leer(new BinaryReader(m), ["enlucido"], tipo, 0).Save(carpeta, nombre);
    }
    static Model Leer(BinaryReader r, List<string> mats, int tipo, double minimo = 1e-5)
    {
        var m = new Model(); m.Parts.Clear(); m.Looks.Clear(); m.Variants.Clear(); var parte = new Part { Name = "cuerpo" }; m.Parts.Add(parte); Vector3 lo = new(1e9f), hi = new(-1e9f); int n = r.ReadInt32();
        for (int k = 0; k < n; k++)
        {
            var p = new Piece { Material = (uint)r.ReadInt32(), UseTextureCoordinates = true, TextureCoordinateWidth = 1, TextureCoordinateMask = 0xfffffff0 }; int nv = r.ReadInt32(), nt = r.ReadInt32(); Vector3 a = new(1e9f), b = new(-1e9f);
            var F = new float[nv * 8]; Buffer.BlockCopy(r.ReadBytes(nv * 32), 0, F, 0, nv * 32); var C = r.ReadBytes(nv * 4);
            for (int v = 0; v < nv; v++)
            {
                var pos = new Vector3(F[v * 8], F[v * 8 + 1], F[v * 8 + 2]); a = Vector3.Min(a, pos); b = Vector3.Max(b, pos);
                p.Vertices.Add(new Vertex(pos, new(F[v * 8 + 3], F[v * 8 + 4], F[v * 8 + 5])) { Color = Color.FromArgb(C[v * 4 + 3], C[v * 4], C[v * 4 + 1], C[v * 4 + 2]), TextureCoordinates = [new(F[v * 8 + 6], F[v * 8 + 7])] });
            }
            for (int t = 0; t < nt; t++) { ushort x = r.ReadUInt16(), y = r.ReadUInt16(), z = r.ReadUInt16(); if (Vector3.Cross(p.Vertices[y].Position - p.Vertices[x].Position, p.Vertices[z].Position - p.Vertices[x].Position).Length() > minimo) p.Triangles.Add(new Triangle(x, z, y)); }      // SCS ordena las caras al reves que nosotros
            (p.BoundingBox, p.BoundingBoxCenter, p.BoundingBoxDiagonalSize) = Caja(a, b); lo = Vector3.Min(lo, a); hi = Vector3.Max(hi, b); parte.Pieces.Add(p);
        }
        (m.BoundingBox, m.BoundingBoxCenter, m.BoundingBoxDiagonalSize) = Caja(lo, hi);
        var look = new Look { Name = "default" }; look.Materials.AddRange(mats.Select(x => $"{Dir}/{x}.mat")); m.Looks.Add(look);
        var va = new Variant("default"); va.Attributes.Add(new PartAttribute { Type = tipo, Tag = "visible", Value = 1 }); m.Variants.Add(va); return m;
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
