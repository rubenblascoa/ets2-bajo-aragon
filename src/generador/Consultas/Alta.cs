using TruckLib;
using System.Numerics;
using TruckLib.ScsMap;

// Como da de alta SCS empresas, gasolineras y zonas de trafico en el mapa: campos de los elementos ligados a una pieza
static class Alta
{
    public static void Ver(string carpetaJuego, string piezas, string[] sectores)
    {
        using var juego = new Juego(carpetaJuego); var dir = Directory.CreateTempSubdirectory("ba11w").FullName; var ok = piezas.Split(',').ToHashSet();
        if (sectores.Length > 0 && Directory.Exists(sectores[0])) { dir = sectores[0]; sectores = sectores[1..]; } else foreach (var s in sectores) juego.Sector(s, dir);   // una carpeta: el mod montado
        var m = Insercion.Abrir(dir, sectores);
        void Todo(object o, string s) => Console.WriteLine(s + string.Join("; ", o.GetType().GetProperties().Where(p => p.GetIndexParameters().Length == 0).Select(p => { try { var v = p.GetValue(o); return $"{p.Name}={(v is System.Collections.IEnumerable e and not string ? "[" + string.Join(",", e.Cast<object>().Take(12)) + "]" : v)}"; } catch { return p.Name + "=?"; } })));
        foreach (var p in m.MapItems.Values.OfType<Prefab>().Where(p => ok.Contains(p.Model.ToString())).Take(3))
        {
            Todo(p, "PIEZA ");
            foreach (var n in p.PrefabNodes.Take(p.Nodes.Count)) Console.WriteLine($"   terreno {n.Terrain.Size} {n.Terrain.Profile} {string.Join(",", n.Terrain.QuadData.BrushMaterials.Select(b => b.Name))} filas {n.Terrain.QuadData.Rows} columnas {n.Terrain.QuadData.Cols}");
            foreach (var s in p.SlaveItems) if (m.MapItems.TryGetValue(s.Uid, out var i)) { Todo(i, "   LIGADO "); if (i is Company c) foreach (var q in c.SpawnPoints) Todo(q, "      punto "); }
        }
        foreach (var t in m.MapItems.Values.OfType<TrafficArea>().Take(6)) Todo(t, "ZONA ");
        foreach (var t in m.MapItems.Values.OfType<CityArea>().Take(3)) Todo(t, "CIUDAD ");
    }
}
