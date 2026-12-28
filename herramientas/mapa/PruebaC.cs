using System.Globalization;
using System.Numerics;
using System.Text.Json;
using TruckLib.HashFs;
using TruckLib.Models.Ppd;
using TruckLib.ScsMap;

// 2 km reales de la A-1409 a 1:1 en una zona vacia de Europa, unidos a Valencia por una conexion de ferry.
static class PruebaC
{
    const string Puerto = "ba11_puerto", Ciudad = "ba11_alcaniz";

    // foco: solo para ver el resultado en el editor, que arranca en el origen
    public static void Ejecutar(string json, string baseScs, string salida, string foco = null)
    {
        var p = JsonDocument.Parse(File.ReadAllText(json)).RootElement.GetProperty("nodos").EnumerateArray()
            .Select(v => new Vector3(v[0].GetSingle(), v[1].GetSingle(), v[2].GetSingle())).ToList();   // norte -> sur
        var map = new Map("europe") { NormalScale = 19, CityScale = 3, EuropeMapUiCorrections = true };
        int u = p.Count - 1;
        if (foco != null) { var o = p[int.Parse(foco)] - new Vector3(60, 0, 0); p = p.Select(v => v - o).ToList(); }

        // puerto al final: el nodo 0 del prefab mira en el sentido de llegada
        using var scs = HashFsReader.Open(baseScs);
        var ppd = PrefabDescriptor.Open("/prefab2/ports/ferry1_sc.ppd", scs);
        float Rumbo(Vector3 d) => MathF.Atan2(-d.X, -d.Z);
        // En ferry1_sc el nodo 1 es tierra y el 0 es el muelle. TruckLib 0.1.7 invierte la altura entre ambos,
        // asi que se colocan como en el puerto real de Valencia: origen 1 y los dos nodos mirando al muelle.
        var eje = Vector3.Normalize((p[u] - p[u - 1]) with { Y = 0 });
        var dif = ppd.Nodes[0].Position - ppd.Nodes[1].Position;
        var pf = Prefab.Add(map, p[u], "dlc_no_39", ppd);
        pf.ChangeOrigin(1);
        pf.Nodes[0].Position = p[u];
        pf.Nodes[1].Position = p[u] + eje * new Vector2(dif.X, dif.Z).Length() + new Vector3(0, dif.Y, 0);
        foreach (var n in pf.Nodes) n.Rotation = Quaternion.CreateFromAxisAngle(Vector3.UnitY, Rumbo(eje));
        pf.Variant = "it"; pf.Look = "default";

        // carretera, de sur a norte, enganchada al nodo 0
        var tramos = new List<Road>();
        var r = pf.AppendRoad(0, p[u - 1], "ibe14", 40, 40);
        tramos.Add(r);
        for (int i = u - 2; i >= 0; i--) { r = r.Prepend(p[i], "ibe14", 40, 40); tramos.Add(r); }
        tramos.Reverse();                                   // tramos[i] une p[i] con p[i+1]
        Vector3 Pend(int i) { var d = p[i + 1] - p[i]; return d / new Vector2(d.X, d.Z).Length(); }
        for (int i = 0; i < u; i++)
        {
            var d = i == 0 ? Pend(0) : Pend(i - 1) + Pend(i);
            var n = tramos[i].Node;
            n.FreeRotation = true;
            n.Rotation = Quaternion.CreateFromYawPitchRoll(Rumbo(d), MathF.Atan(d.Y / new Vector2(d.X, d.Z).Length()), 0);
        }
        foreach (var t in tramos) { t.Right.RightEdge = t.Right.LeftEdge = "ibe_sh_15"; t.Right.Look = "1_ibe"; t.Right.Variant = "broken"; t.Recalculate(); t.Left.Terrain.Size = t.Right.Terrain.Size = 40; }

        // ferry con la disposicion de Valencia y Santander: 36 m hacia el muelle y salida 55 m hacia tierra
        var lado = new Vector3(-eje.Z, 0, eje.X);
        var fe = Ferry.Add(map, p[u] + eje * 34.8f + lado * 4.5f, Puerto);
        fe.Prefab = pf; pf.Ferry = fe; pf.IsFerryEntrance = true;
        fe.Node.Rotation = Quaternion.CreateFromAxisAngle(Vector3.UnitY, Rumbo(-eje));   // al desembarcar se mira a tierra
        fe.UnloadOffset = -eje * 55 - lado * 2;

        // segundo kilometro (norte): zona de ciudad y limite de 50; asi se comparan las dos escalas de tiempo
        float largo = tramos.Sum(t => t.Length), ac = 0; int mitad = 0;
        while (ac < largo / 2) ac += tramos[mitad++].Length;
        var norte = p.Take(mitad + 1).ToList();
        var c = (norte.Aggregate(Vector3.Min) + norte.Aggregate(Vector3.Max)) / 2;
        var tam = norte.Aggregate(Vector3.Max) - norte.Aggregate(Vector3.Min);
        var ciudad = CityArea.Add(map, c, Ciudad, tam.X + 60, tam.Z);
        ciudad.ShowInUi = true; ciudad.TriggerVisit = true;
        // CityArea solo pone el nombre: en el juego el reloj siguio a x19. Hipotesis por probar: lo cambia una regla urbana.
        // village_area incluye urban_area y no aumenta el trafico. Dos limites distintos para ver si el reloj depende de ellos.
        TrafficArea.Add(map, Franja(p, 0, mitad, 12), "village_area");
        TrafficArea.Add(map, Franja(p, 0, mitad / 2, 12), "limit_50");
        TrafficArea.Add(map, Franja(p, mitad / 2, mitad, 12), "limit_80");

        // objeto de referencia en el punto medio
        var marca = Model.Add(map, p[mitad] + Vector3.Normalize(new Vector3(-Pend(mitad).Z, 0, Pend(mitad).X)) * 18, "0505m", "default", "brown");
        marca.Scale = new Vector3(3);

        if (pf.Nodes[0].BackwardItem != r && pf.Nodes[0].BackwardItem != tramos[^1] || pf.Nodes[0].ForwardItem != pf) throw new InvalidDataException("puerto mal unido");
        foreach (var n in map.Nodes.Values) n.ForwardCountry = n.BackwardCountry = 42;   // country_id de spain.sui (limites, precio del combustible)
        foreach (var i in map.MapItems.Values) Comun.Caja(i, i switch { Road => 60, Prefab => 150, CityArea => MathF.Max(tam.X, tam.Z), Ferry => 40, _ => 30 });
        foreach (var s in map.Sectors.Values)
        {
            // valores por defecto del editor: los fija el recalculo; aqui, el sector completo
            var o = new Vector2(s.Coordinate.X, s.Coordinate.Z) * Map.SectorSize;
            s.MinBoundary = o; s.MaxBoundary = o + new Vector2(Map.SectorSize);
        }

        var mod = Path.Combine(salida, "mod_c");
        if (Directory.Exists(mod)) Directory.Delete(mod, true);
        var dm = Path.Combine(mod, "map"); Directory.CreateDirectory(dm);
        map.Save(dm, false);
        var otra = Map.Open(Path.Combine(dm, "europe.mbd"));
        Console.WriteLine($"reabierto: {otra.MapItems.Count} de {map.MapItems.Count} elementos; carretera {otra.MapItems.Values.OfType<Road>().Sum(t => t.Length):F1} m; sectores {string.Join(" ", map.Sectors.Keys)}");
        var error = Math.Abs(otra.MapItems.Values.OfType<Road>().Sum(t => t.Length) / 2053.8 - 1) * 100;
        Console.WriteLine($"error de longitud frente a la real: {error:F2} % (limite 1 %)");
        if (error > 1) throw new InvalidDataException("la carretera no cumple el 1 %");
        File.Delete(Path.Combine(dm, "europe.mbd"));        // nunca se sustituye la cabecera de Europa

        Definiciones(mod, fe.Node.Position);
        Comun.Manifiesto(mod, "BA11 Prueba C: 2 km de la A-1409 a 1:1", "Prueba tecnica del TFG. Datos: (c) colaboradores de OpenStreetMap (ODbL). Obra derivada de MDT05 CC-BY 4.0 scne.es.");
        Comun.Empaquetar(mod, Path.Combine(salida, "ba11_prueba_c.scs"));
        string F(Vector3 v) => string.Create(CultureInfo.InvariantCulture, $"{v.X:F0};{v.Y:F0};{v.Z:F0}");
        Console.WriteLine($"SUR (puerto) {F(p[u - 2])} | MEDIO {F(p[mitad])} | NORTE {F(p[1])}; largo {largo:F1} m, mitad a {ac:F1} m del norte");
    }

    internal static List<Vector3> Franja(List<Vector3> p, int a, int b, float ancho)
    {
        // pocos vertices: uno de cada seis nodos
        var idx = Enumerable.Range(a, b - a + 1).Where(i => i == a || i == b || i % 6 == 0).ToList();
        Vector3 N(int i) { var d = p[Math.Min(i + 1, p.Count - 1)] - p[Math.Max(i - 1, 0)]; return Vector3.Normalize(new(-d.Z, 0, d.X)); }
        return idx.Select(i => p[i] + N(i) * ancho).Concat(Enumerable.Reverse(idx).Select(i => p[i] - N(i) * ancho)).ToList();
    }

    static void Definiciones(string mod, Vector3 puerto)
    {
        Comun.Escribir(mod, "def/city.ba11.sii", $$"""
        SiiNunit
        {
        city_data : city.{{Ciudad}}
        {
        	city_name: "Alcañiz (prueba)"
        	country: spain
        	population: 16000

        	# obligatorio: sin estas 8 posiciones por eje el juego se cierra al dibujar el rotulo en el GPS
        	map_x_offsets[]: 0
        	map_x_offsets[]: 0
        	map_x_offsets[]: 0
        	map_x_offsets[]: 0
        	map_x_offsets[]: 0
        	map_x_offsets[]: 0
        	map_x_offsets[]: 0
        	map_x_offsets[]: 0
        	map_y_offsets[]: 0
        	map_y_offsets[]: 0
        	map_y_offsets[]: 0
        	map_y_offsets[]: 0
        	map_y_offsets[]: 0
        	map_y_offsets[]: 0
        	map_y_offsets[]: 0
        	map_y_offsets[]: 0
        }
        }
        """);
        Comun.Escribir(mod, "def/ferry.ba11.sii", $$"""
        SiiNunit
        {
        ferry_data : ferry.{{Puerto}}
        {
        	ferry_name: "Bajo Aragón (prueba)"
        }
        }
        """);
        // posiciones del trazo en el mapa: coordenadas del juego x 256, como en las de SCS
        (long, long) Q(double x, double z) => ((long)(x * 256), (long)(z * 256));
        var va = Q(-50390, 57148); var ba = Q(puerto.X, puerto.Z);
        foreach (var (a, b, i, f) in new[] { ("valencia", Puerto, va, ba), (Puerto, "valencia", ba, va) })
            Comun.Escribir(mod, $"def/ferry/connection/{a}_{b}.ba11.sii", $$"""
            SiiNunit
            {
            ferry_connection : conn.{{a}}.{{b}}
            {
            	price: 0
            	time: 60
            	distance: 150
            	connection_positions[0]: ({{i.Item1}}, 0, {{i.Item2}})
            	connection_positions[1]: ({{f.Item1}}, 0, {{f.Item2}})
            	connection_directions[0]: (0, 0, 1)
            	connection_directions[1]: (0, 0, 1)
            }
            }
            """);
    }
}
