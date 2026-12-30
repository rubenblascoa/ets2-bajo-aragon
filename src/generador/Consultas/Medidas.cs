using System.Numerics; using System.Text.RegularExpressions;
// Tamano, aspectos y variantes de los modelos cuyo identificador o ruta cumple una expresion. Uso: ba11 medidas <juego> <expresion> <salida.csv>
static class Medidas
{
    public static void Ver(string juegoDir, string expresion, string salida)
    {
        using var juego = new Juego(juegoDir); var L = new List<string> { "token;ruta;ancho_x;alto_y;fondo_z;min_x;min_y;min_z;aspectos;variantes;triangulos;arriba_x;arriba_z;clase" }; int mal = 0; bool dicho = false;
        foreach (var (k, b) in juego.Unidades.Where(u => u.Key.StartsWith("model_def model.") || u.Key.StartsWith("sign_model sign.")))
        {
            var ruta = Juego.Campo(b, "model_desc"); if (ruta == null || !Regex.IsMatch(k + " " + ruta, expresion)) continue;
            try
            {
                var m = TruckLib.Models.Model.Open(ruta, juego.Con(ruta)); if (!dicho) { dicho = true; Console.WriteLine(string.Join(" ", m.GetType().GetProperties().Select(p => p.Name + ":" + p.PropertyType.Name))); }
                Vector3 lo = new(1e9f), hi = new(-1e9f); long t = 0;
                foreach (var p in m.Parts) foreach (var z in p.Pieces) { foreach (var v in z.Vertices) { lo = Vector3.Min(lo, v.Position); hi = Vector3.Max(hi, v.Position); } t += z.Triangles.Count; }
                var d = hi - lo; var alto = m.Parts.SelectMany(p => p.Pieces).SelectMany(z => z.Vertices).Select(v => v.Position).Where(v => v.Y > hi.Y - d.Y * .15f).ToList(); var ar = alto.Aggregate(Vector3.Zero, (s, v) => s + v) / Math.Max(1, alto.Count);      // hacia donde vuela lo de arriba (el brazo de una farola)
                L.Add($"{k[(k.IndexOf('.') + 1)..]};{ruta};{d.X:F1};{d.Y:F1};{d.Z:F1};{lo.X:F1};{lo.Y:F1};{lo.Z:F1};{string.Join(",", m.Looks.Select(x => x.Name))};{string.Join(",", m.Variants.Select(x => x.Name))};{t};{ar.X:F1};{ar.Z:F1};{k[..k.IndexOf(' ')]}");
            }
            catch (Exception e) { if (mal++ < 4) Console.WriteLine($"{ruta}: {e.GetType().Name} {e.Message}"); }
        }
        File.WriteAllLines(salida, L); Console.WriteLine($"{L.Count - 1} modelos medidos, {mal} sin leer");
    }
}
