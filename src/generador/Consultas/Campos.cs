using System.Collections;
using TruckLib.ScsMap;

// Valores de cada campo de un tipo de carretera o de pieza, contados. Para comparar lo nuestro con lo de SCS. Uso: ba11 campos <juego|carpeta> <tipo> <sector>...
static class Campos
{
    public static void Ver(string dir, string tipo, string[] sectores)
    {
        if (File.Exists(Path.Combine(dir, "base.scs"))) { using var juego = new Juego(dir); dir = Directory.CreateTempSubdirectory("ba11c").FullName; foreach (var s in sectores) juego.Sector(s, dir); }
        var m = Insercion.Abrir(dir, sectores); var cuenta = new SortedDictionary<string, Dictionary<string, int>>(); int n = 0;
        foreach (var i in m.MapItems.Values.Where(i => i is Road r ? r.RoadType.ToString() == tipo : i is Prefab p && p.Model.ToString() == tipo || i is Curve k && k.Model.ToString() == tipo).Take(60)) { n++; Anotar(i, "", 0); }
        Console.WriteLine($"{tipo}: {n}");
        foreach (var (c, v) in cuenta) Console.WriteLine($"  {c}: {string.Join(" | ", v.OrderByDescending(x => x.Value).Take(5).Select(x => $"{x.Key} x{x.Value}"))}");

        void Anotar(object o, string ruta, int nivel)
        {
            foreach (var p in o.GetType().GetProperties().Where(p => p.GetIndexParameters().Length == 0))
            {
                object v; try { v = p.GetValue(o); } catch (Exception) { continue; }
                var c = ruta + p.Name;
                if (v is INode or IMapItem or Map or Sector || p.Name is "Uid" or "BoundingBox") continue;
                if (v == null || v is string || v.GetType().IsPrimitive || v.GetType().IsEnum || v.GetType().Name is "Token" or "Nibble" or "Vector3" or "Quaternion") Suma(c, v is float f ? MathF.Round(f).ToString() : $"{v}");
                else if (v is IEnumerable e2 and not IList) Suma(c, "lista"); else if (v is IList l) { Suma(c + ".n", l.Count.ToString()); if (nivel < 3 && l.Count > 0 && l[0] is not (INode or IMapItem) && !l[0].GetType().IsPrimitive) Anotar(l[0], c + "[0].", nivel + 1); }
                else if (nivel < 3) Anotar(v, c + ".", nivel + 1);
            }
        }
        void Suma(string c, string v) { if (!cuenta.TryGetValue(c, out var d)) cuenta[c] = d = []; d[v] = d.GetValueOrDefault(v) + 1; }
    }
}
