using TruckLib.Models.Ppd;
// Lineas de trafico de una pieza: por donde entran, a que nodos llevan y como se encadenan. Patron para los cruces propios. Uso: ba11 navega <juego> <ppd>
static class Navega
{
    public static void Ver(string juegoDir, string ruta)
    {
        System.Globalization.CultureInfo.CurrentCulture = System.Globalization.CultureInfo.InvariantCulture; using var j = new Juego(juegoDir); var d = PrefabDescriptor.Open(ruta, j.Con(ruta));
        foreach (var (n, i) in d.Nodes.Select((n, i) => (n, i))) Console.WriteLine($"nodo {i} {n.Position:F2} dir {n.Direction:F2} entra [{string.Join(",", n.InputLines)}] sale [{string.Join(",", n.OutputLines)}] terreno {n.TerrainPoints.Count}");
        foreach (var (c, i) in d.NavCurves.Select((c, i) => (c, i))) Console.WriteLine($"curva {i} '{c.Name}' {c.StartPosition:F2}->{c.EndPosition:F2} q {c.StartRotation:F3} {c.EndRotation:F3} L {c.Length:F2} nodos {c.LeadsToNodes} sig {string.Join(",", c.NextLines)} ant {string.Join(",", c.PreviousLines)} n {c.CountNext}/{c.CountPrevious} sem {c.SemaphoreId} regla '{c.TrafficRule}' id {c.NewData1Id} int {c.Blinker} veh {c.AllowedVehicles} prio {c.PriorityModifier} {(c.LowProbability ? "poco" : "")}{(c.LimitDisplacement ? " lim" : "")}{(c.AdditivePriority ? " adit" : "")}");
        foreach (var (p, i) in d.MapPoints.Select((p, i) => (p, i))) Console.WriteLine($"mapa {i} {p.Position:F2} vec {string.Join(",", p.Neighbours)} sale {p.PrefabExit} {p.RoadSize} {p.RoadOffset} {p.Color} ext {p.ExtValue} {(p.Outline ? "borde " : "")}{(p.RoadOver ? "encima" : "")}");
        foreach (var x in d.Intersections) Console.WriteLine($"cruza curva {x.CurveId} en {x.Position:F2} radio {x.Radius:F2} marcas {x.Flags}");
        foreach (var (u, i) in d.Unknown.Select((u, i) => (u, i)))
        {
            var r = new BinaryReader(new MemoryStream(u.SelectMany(BitConverter.GetBytes).ToArray())); int tipo = r.ReadByte(), refe = r.ReadUInt16(), n = r.ReadByte(); var s = $"nudo {i} tipo {tipo} ref {refe} n {n}:";
            for (int k = 0; k < 8; k++) { int a = r.ReadUInt16(); float l = r.ReadSingle(); int nc = r.ReadByte(); var cs = Enumerable.Range(0, 8).Select(_ => (int)r.ReadUInt16()).ToArray(); if (k < n) s += $" ->{a} L {l:F2} [{string.Join(",", cs.Take(nc))}]"; else if (k == n) s += $" (vacio: {a} {l} {nc} {cs[0]})"; }
            Console.WriteLine(s);
        }
    }
}
