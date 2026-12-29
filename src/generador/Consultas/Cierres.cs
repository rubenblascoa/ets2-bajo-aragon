using System.Numerics;
using TruckLib.ScsMap;
// Como cierra SCS una carretera: elementos junto a cada "direction blocker" (scheme30) o "invisible wall" (scheme29). Uso: ba11 cierres <juego> <radio> <sector>...
static class Cierres
{
    public static void Ver(string juegoDir, float radio, string[] sectores)
    {
        using var juego = new Juego(juegoDir); var dir = Directory.CreateTempSubdirectory("ba11x").FullName; foreach (var s in sectores) juego.Sector(s, dir);
        var m = Insercion.Abrir(dir, sectores); var cuenta = new Dictionary<string, int>(); int n = 0;
        var pos = m.MapItems.Values.SelectMany(i => Validador.Nodos(i).Select(k => (i, k.Position))).ToList();
        foreach (var b in m.MapItems.Values.OfType<Buildings>().Where(b => b.Name.ToString() is "scheme30"))
        {
            Vector3 c = (b.Node.Position + b.ForwardNode.Position) / 2; var cerca = pos.Where(t => Vector3.Distance(t.Position, c) < radio).Select(t => t.i).Distinct().ToList();
            if (n++ < 6) Console.WriteLine($"scheme30 ({c.X:F0},{c.Y:F0},{c.Z:F0}) largo {b.Length:F1} fin de carretera cerca: {cerca.OfType<Road>().Any(r => r.ForwardNode.ForwardItem == null || r.Node.BackwardItem == null)}: {string.Join(" ", cerca.OfType<Buildings>().Select(x => $"{x.Name}:{x.Length:F0}m"))}");
            foreach (var k in cerca.Select(i => i switch { Model o => $"model.{o.Name}", Sign o => $"sign.{o.Model}", Curve o => $"curve_model.{o.Model}", Buildings o => $"building_scheme.{o.Name}", _ => null }).Where(k => k != null).Distinct()) cuenta[k] = cuenta.GetValueOrDefault(k) + 1;
        }
        string Ruta(string k) => juego.Unidades.FirstOrDefault(u => u.Key.EndsWith(" " + k)).Value is { } t ? System.Text.RegularExpressions.Regex.Match(t, "(model_desc|name|part_path|model)[^\"]*\"([^\"]+)").Groups[2].Value : "?";
        Console.WriteLine($"cierres: {n}"); foreach (var (k, v) in cuenta.OrderByDescending(x => x.Value).Take(28)) Console.WriteLine($"  {v} x {k} {Ruta(k)}");
    }
}
