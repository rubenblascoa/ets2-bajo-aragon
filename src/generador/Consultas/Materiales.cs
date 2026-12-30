using System.Text;
using TruckLib.Models;
// Materiales de unos modelos del juego: efecto, texturas y ajustes. Uso: ba11 materiales <juego> <ruta.pmd|ruta.mat>...
static class Materiales
{
    public static void Ver(string juegoDir, string[] rutas)
    {
        using var j = new Juego(juegoDir); var vistos = new HashSet<string>();
        foreach (var r in rutas)
        {
            if (!j.Existe(r)) { Console.WriteLine($"no esta: {r}"); continue; }
            var mats = r.EndsWith(".mat") ? [r] : Model.Open(r, j.Con(r)).Looks.SelectMany(l => l.Materials.Select(x => x.ToString())).Distinct().ToList(); Console.WriteLine($"== {r}: {mats.Count} materiales");
            foreach (var m in mats)
            {
                var p = m.StartsWith('/') ? m : r[..(r.LastIndexOf('/') + 1)] + m; if (!vistos.Add(p)) continue;
                Console.WriteLine(j.Existe(p) ? $"-- {p}\n{System.Text.RegularExpressions.Regex.Replace(Encoding.UTF8.GetString(j.Con(p).Extract(p)[0]), "\\s+", " ")}" : $"-- {p}: no esta");
            }
        }
    }
}
