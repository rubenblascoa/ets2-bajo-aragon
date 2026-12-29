using TruckLib;
// En que sectores de Iberia aparece un token (busca sus 8 bytes). Uso: ba11 busca <juego> <token,token>
static class Busca
{
    public static void Ver(string juegoDir, string tokens)
    {
        using var juego = new Juego(juegoDir); var fs = juego.Archivo("dlc_iberia"); var T = tokens.Split(',').Select(t => (t, b: BitConverter.GetBytes(((Token)t).Value))).ToList();
        foreach (var f in fs.GetFiles("/map/europe").Where(f => f.EndsWith(".base") || f.EndsWith(".aux")))
        {
            using var s = fs.Open(f.StartsWith('/') ? f : "/map/europe/" + f); using var m = new MemoryStream(); s.CopyTo(m); var a = m.ToArray();
            foreach (var (t, b) in T) { int n = 0, i = 0, k; while ((k = a.AsSpan(i).IndexOf(b)) >= 0) { n++; i += k + 8; } if (n > 0) Console.WriteLine($"{Path.GetFileName(f)} {t} x{n}"); }
        }
    }
}
