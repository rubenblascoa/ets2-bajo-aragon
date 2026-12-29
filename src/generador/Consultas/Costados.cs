using System.Numerics;
// Por que lados se ve el interior hueco de un edificio (caras que miran hacia dentro). Rejilla de 0,4 m vista desde cada lado, a menos de 9 m de alto.
// Uso: ba11 costados <juego> <token,token> <salida.csv>
static class Costados
{
    public static void Ver(string juegoDir, string tokens, string salida)
    {
        using var juego = new Juego(juegoDir); var L = new List<string> { "token;variante;abierto_-x;abierto_+x;abierto_-z;abierto_+z" };
        foreach (var t in tokens.Split(','))
        {
            var ruta = Juego.Campo(juego.Unidades["model_def model." + t], "model_desc"); var m = TruckLib.Models.Model.Open(ruta, juego.Con(ruta));
            var T = new List<(Vector3 a, Vector3 b, Vector3 c)>();
            foreach (var p in m.Parts) foreach (var z in p.Pieces) foreach (var q in z.Triangles) T.Add((z.Vertices[q.A].Position, z.Vertices[q.B].Position, z.Vertices[q.C].Position));
            var r = new List<string>();
            foreach (var d in new[] { -Vector3.UnitX, Vector3.UnitX, -Vector3.UnitZ, Vector3.UnitZ }) r.Add(Abierto(T, d).ToString("F2", System.Globalization.CultureInfo.InvariantCulture));
            L.Add($"{t};todas;{string.Join(";", r)}");
        }
        File.WriteAllLines(salida, L); foreach (var l in L) Console.WriteLine(l);
    }
    static float Abierto(List<(Vector3 a, Vector3 b, Vector3 c)> T, Vector3 d)
    {
        const float K = .4f; var u = new Vector3(d.Z, 0, -d.X); var Z = new Dictionary<(int, int), (float prof, bool dentro)>();
        foreach (var (a, b, c) in T)
        {
            Vector2 P(Vector3 v) => new(Vector3.Dot(v, u) / K, v.Y / K); Vector2 A = P(a), B = P(b), C = P(c); float ar = (B.X - A.X) * (C.Y - A.Y) - (B.Y - A.Y) * (C.X - A.X); if (MathF.Abs(ar) < 1e-3f) continue;
            var n = Vector3.Cross(b - a, c - a);
            for (int x = (int)MathF.Ceiling(MathF.Min(A.X, MathF.Min(B.X, C.X))); x <= MathF.Max(A.X, MathF.Max(B.X, C.X)); x++)
                for (int y = Math.Max(1, (int)MathF.Ceiling(MathF.Min(A.Y, MathF.Min(B.Y, C.Y)))); y <= MathF.Min(22, MathF.Max(A.Y, MathF.Max(B.Y, C.Y))); y++)
                {
                    float s = ((x - A.X) * (C.Y - A.Y) - (y - A.Y) * (C.X - A.X)) / ar, t = ((B.X - A.X) * (y - A.Y) - (B.Y - A.Y) * (x - A.X)) / ar; if (s < 0 || t < 0 || s + t > 1) continue;
                    float prof = Vector3.Dot(a + (b - a) * s + (c - a) * t, d); if (!Z.TryGetValue((x, y), out var z) || prof > z.prof) Z[(x, y)] = (prof, Vector3.Dot(n, d) < 0);
                }
        }
        return Z.Count == 0 ? 1 : Z.Values.Count(z => z.dentro) / (float)Z.Count;
    }
}
