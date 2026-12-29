using TruckLib.ScsMap;
// Que valor de "densidad" usa SCS con cada planta en terrenos y carreteras. Ojo: es la superficie por planta, mas alto = MENOS plantas. Uso: ba11 plantas <carpeta> <planta,planta...> <sector>...
static class Plantas
{
    public static void Ver(string dir, string[] plantas, string[] sectores)
    {
        var d = new Dictionary<string, List<float>>(); var quiero = plantas.ToHashSet();
        foreach (var s in sectores)
            foreach (var i in Insercion.Abrir(dir, [s]).MapItems.Values)
            {
                var L = i switch { Terrain t => t.Left.Vegetation.Concat(t.Right.Vegetation), Road r => r.Left.Vegetation.Concat(r.Right.Vegetation), _ => [] };
                foreach (var v in L.Where(v => quiero.Contains(v.Name.ToString()))) { var k = v.Name.ToString(); if (!d.TryGetValue(k, out var l)) d[k] = l = []; l.Add(v.Density); }
            }
        foreach (var (k, l) in d.OrderBy(x => x.Key)) { l.Sort(); float P(double q) => l[(int)(q * (l.Count - 1))]; Console.WriteLine($"{k};{l.Count};p10 {P(.1)};mediana {P(.5)};p90 {P(.9)}"); }
    }
}
