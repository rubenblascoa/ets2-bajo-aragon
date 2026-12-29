
// Saca texturas del juego a salida/ (fuera de git) solo para verlas. Uso: ba11 texturas <juego> <carpeta destino> <ruta.dds o .tobj>...
static class Texturas
{
    public static void Ver(string juegoDir, string destino, string[] rutas)
    {
        using var j = new Juego(juegoDir);
        foreach (var r in rutas)
        {
            var fs = j.Con(r); if (fs == null) { Console.WriteLine($"{r}: no esta"); continue; }
            var x = fs.Extract(r); Console.WriteLine($"{r}: {x.Length} {string.Join(",", x.Select(b => b.Length + ":" + System.Text.Encoding.ASCII.GetString(b, 0, 4).Replace('\0', '.')))}");
            var d = x.FirstOrDefault(b => b.Length > 4 && b[0] == 'D' && b[1] == 'D' && b[2] == 'S'); if (d != null) File.WriteAllBytes(Path.Combine(destino, Path.GetFileNameWithoutExtension(r) + ".dds"), d);
        }
    }
}
