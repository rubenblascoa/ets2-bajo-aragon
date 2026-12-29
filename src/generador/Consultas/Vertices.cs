using System.Globalization;
using System.Numerics;
using TruckLib.ScsMap;

// Como guarda SCS las alturas del terreno: rejilla, desplazamientos y normales
static class Vertices
{
    public static void Ver(string mbd)
    {
        CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
        var m = Map.Open(mbd);
        var ts = m.MapItems.Values.OfType<Terrain>().ToList(); var rs = m.MapItems.Values.OfType<Road>().ToList();
        Console.WriteLine($"terrenos {ts.Count}; con desplazamientos {ts.Count(t => t.Left.Terrain.QuadData.Offsets.Count + t.Right.Terrain.QuadData.Offsets.Count > 0)}; con normales {ts.Count(t => t.Right.Terrain.QuadData.Normals.Count > 0)}");
        Console.WriteLine($"carreteras {rs.Count}; con desplazamientos {rs.Count(t => t.Right.Terrain.QuadData.Offsets.Count > 0)}; con normales {rs.Count(t => t.Right.Terrain.QuadData.Normals.Count > 0)}");
        Console.WriteLine("paso: " + string.Join(" ", ts.GroupBy(t => t.StepSize).Select(g => $"{g.Key}={g.Count()}")) + " perfiles " + string.Join(" ", ts.GroupBy(t => t.Right.Terrain.Profile.ToString()).OrderByDescending(g => g.Count()).Take(12).Select(g => $"{g.Key}={g.Count()}")));
        Console.WriteLine("perfiles carretera " + string.Join(" ", rs.GroupBy(t => t.Right.Terrain.Profile + "x" + t.Right.Terrain.Coefficient).OrderByDescending(g => g.Count()).Take(12).Select(g => $"{g.Key}={g.Count()}")));
        Console.WriteLine("tamaños terreno " + string.Join(" ", ts.GroupBy(t => t.Right.Terrain.Size).OrderByDescending(g => g.Count()).Take(12).Select(g => $"{g.Key}={g.Count()}")) + " maximo " + ts.Max(t => t.Right.Terrain.Size) + " largo maximo " + ts.Max(t => t.Length));
        void Di(string q, PolylineItem i, RoadTerrain t)
        {
            var d = t.QuadData;
            Console.WriteLine($"{q} {i.Uid:x} L {i.Length:F1} ancho {t.Size} perfil {t.Profile} x{t.Coefficient} ruido {t.Noise} trans {t.Transition} filas {d.Rows} columnas {d.Cols} nodo {i.Node.Position} giro {i.Node.Rotation} -> {i.ForwardNode.Position}; {d.Offsets.Count} desplazamientos, {d.Normals.Count} normales");
            foreach (var o in d.Offsets.Take(26)) Console.Write($" [{o.X},{o.Y}]({o.Data.X:F2},{o.Data.Y:F2},{o.Data.Z:F2})"); Console.WriteLine();
            foreach (var o in d.Normals.Take(4)) Console.Write($" n[{o.X},{o.Y}]({o.Data.X:F2},{o.Data.Y:F2},{o.Data.Z:F2})"); Console.WriteLine();
        }
        foreach (var t in ts.Where(t => t.Right.Terrain.QuadData.Offsets.Count > 12 && t.Right.Terrain.Size > 20 && t.Length < 40).Take(3)) Di($"terreno paso {t.StepSize} der", t, t.Right.Terrain);
        foreach (var t in ts.Where(t => t.Left.Terrain.QuadData.Offsets.Count > 12 && t.Length < 40).Take(2)) Di($"terreno paso {t.StepSize} izq", t, t.Left.Terrain);
        foreach (var r in rs.Where(t => t.Right.Terrain.QuadData.Offsets.Count > 8 && t.RoadType == "ibe14").Take(2)) Di($"carretera {r.RoadType} {r.Resolution} der", r, r.Right.Terrain);
        foreach (var r in rs.Where(t => t.Left.Terrain.QuadData.Offsets.Count > 8 && t.RoadType == "ibe14").Take(1)) Di($"carretera {r.RoadType} {r.Resolution} izq", r, r.Left.Terrain);
    }
}
