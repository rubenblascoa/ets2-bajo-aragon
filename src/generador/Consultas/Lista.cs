// Nombres de los archivos de una carpeta del juego, en todos sus paquetes. Uso: ba11 lista <juego> <carpeta> [filtro]
static class Lista
{
    public static void Ver(string juegoDir, string carpeta, string filtro)
    {
        using var j = new Juego(juegoDir);
        foreach (var n in Juego.Permitidos)
        {
            var fs = j.Archivo(n); if (fs.EntryExists(carpeta) != TruckLib.HashFs.EntryType.Directory) continue; var l = fs.GetDirectoryListing(carpeta, false, true);
            Console.WriteLine($"[{n}] {string.Join(" ", l.Files.Select(f => f[(f.LastIndexOf('/') + 1)..]).Where(f => System.Text.RegularExpressions.Regex.IsMatch(f, filtro)))}\n  carpetas: {string.Join(" ", l.Subdirectories.Select(f => f[(f.LastIndexOf('/') + 1)..]))}");
        }
    }
}
