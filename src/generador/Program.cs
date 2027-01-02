using TruckLib.HashFs;

// Uso: ba11 <comando> [argumentos]. Nunca escribe en la carpeta del juego.
switch (args.FirstOrDefault())
{
    // --- construccion del mod (los usa scripts/ba11.ps1)
    case "generar": Generador.Ejecutar(args[1], args[2], args[3], args[4], args[5], args[6], args[7]); break;
    case "validar": return Validador.Ejecutar(args[1], args[2]);
    case "empaquetar": Comun.Empaquetar(args[1], args[2]); break;
    case "registro": return Registro.Comparar(args[1], args[2]);
    // --- consultas y pruebas de la etapa 0
    case "sectores": Archivos.Sectores(args[1], args[2]); break;
    case "extraer": Archivos.Extraer(args[1], args[2]); break;
    case "arbol": Archivos.Arbol(args[1], args[2], args[3]); break;
    case "puertos": Puertos.Ver(args[1]); break;
    case "reglas": Reglas.Ver(args[1]); break;
    case "pruebaB": PruebaB.Ejecutar(args[1], args[2]); break;
    case "pruebaC": PruebaC.Ejecutar(args[1], args[2], args[3], args.ElementAtOrDefault(4)); break;
    case "ppd": VerPrefab.Ver(args[1], args[2]); break;
    case "ciudad2": Ciudad2.Ver(args[1]); break;
    case "cerca": Cerca.Ver(args[1], args[2], args[3], args[4]); break;
    case "red": { float F(int i) => float.Parse(args[i], System.Globalization.CultureInfo.InvariantCulture); Red.Exportar(args[1], args[2], F(3), F(4), F(5), F(6)); break; }
    case "ferris": Paso.Ferris(args[1]); break;
    case "finales": { float F(int i) => float.Parse(args[i], System.Globalization.CultureInfo.InvariantCulture); Paso.Finales(args[1], F(2), F(3), F(4), F(5)); break; }
    case "paso": Paso2.Ver(args[1], args[2], args[3]); break;
    case "alrededor": Alrededor.Ver(args[1], args[2], args[3], args[4]); break;
    case "pruebaD": PruebaD.Ejecutar(args[1], args[2], args[3]); break;
    case "corredor": Corredor.Ver(args[1], args[2], args[3..]); break;
    case "transicion": Transicion.Ver(args[1], args[2], args[3]); break;
    case "pieza": Pieza.Ver(args[1], args[2]); break;
    case "encima": Encima.Ver(args[1], args[2], args[3], args[4]); break;
    case "decorado": Decorado.Ver(args[1], args[2], args[3..]); break;
    case "acceso": Acceso.Ver(args[1], args[2]); break;
    case "cierre": Cierre.Ver(args[1], args[2], args[3..]); break;
    case "caja3d": Caja3d.Ver(args[1], args[2]); break;
    case "arriba": Arriba.Ver(args[1], args[2], args[3]); break;
    case "montes": Montes.Ver(args[1]); break;
    case "cruces": Cruces.Ver(args[1], args[2], args[3]); break;
    case "geometria": Geometria.Ver(args[1], args[2]); break;
    case "vertices": Vertices.Ver(args[1]); break;
    case "volcar": Volcar.Ver(args[1], args[2], args[3..]); break;
    case "suelos": Suelos.Ver(args[1], args[2..]); break;
    case "bordes": Bordes.Ver(args[1], args[2..]); break;
    case "agua": Agua.Ver(args[1], args[2..]); break;
    case "rotulos": Rotulos.Ver(args[1], args[2..]); break;
    case "agua2": Agua2.Ver(args[1], args[2]); break;
    case "plantas": Plantas.Ver(args[1], args[2].Split(','), args[3..]); break;
    case "campos": Campos.Ver(args[1], args[2], args[3..]); break;
    case "nudos": CiudadReal.Comprobar(args[1]); break;
    case "silencio": Silencio.Ficheros(args[1], args[2]); break;
    case "ciudadreal": new CiudadReal(args[2]).Ficheros(args[1], args[3]); break;
    case "ficha": Ficha.Ver(args[1], args[2..]); break;
    case "invisibles": Invisibles.Ver(args[1], args[2], args[3..]); break;
    case "navega": Navega.Ver(args[1], args[2]); break;
    case "modelos": Modelos.Hacer(args[1], args[2], args[3]); break;
    case "texturas": Texturas.Ver(args[1], args[2], args[3..]); break;
    case "lista": Lista.Ver(args[1], args[2], args.Length > 3 ? args[3] : "."); break;
    case "despiece": Despiece.Ver(args[1], args[2..]); break;
    case "tipo": Tipo.Ver(args[1]); break;
    case "costados": Costados.Ver(args[1], args[2], args[3]); break;
    case "uso": Uso.Ver(args[1], args[2], args[3..]); break;
    case "remates": Remates.Ver(args[1], args[2], args[3..]); break;
    case "esquinas": Esquinas.Ver(args[1], args[2], args[3..]); break;
    case "junto": { float F(int i) => float.Parse(args[i], System.Globalization.CultureInfo.InvariantCulture); Junto.Ver(args[1], F(2), F(3), F(4), args[5..]); break; }
    case "dobles": Dobles.Ver(args[1], args[2..]); break;
    case "isletas": Isletas.Ver(args[1], args[2], float.Parse(args[3]), args[4..]); break;
    case "cierres": Cierres.Ver(args[1], float.Parse(args[2]), args[3..]); break;
    case "areas": Areas.Ver(args[1], args[2..]); break;
    case "postes": Postes.Ver(args[1], args[2], args[3..]); break;
    case "busca": Busca.Ver(args[1], args[2], args.Length > 3 ? args[3] : "dlc_iberia"); break;
    case "radar": Junto.Radar(args[1], args[2], float.Parse(args[3]), args[4..]); break;
    case "barandillas": Barandillas.Ver(args[1], args[2..]); break;
    case "materiales": Materiales.Ver(args[1], args[2..]); break;
    case "capas": Capas.Ver(args[1], args[2..]); break;
    case "calles": Calles.Ver(args[1], args.ElementAtOrDefault(2)); break;
    case "pmc": Pmc.Ver(args[1], args[2], args.Length > 3 ? args[3] : "."); break;
    case "limites": return Limites.Comparar(args[1], args[2], args[3], args.Length > 4 ? args[4] : null) == 0 ? 0 : 1;
    case "vestido": Vestido.Ver(args[1], args[2], args[3..]); break;
    case "acciones": Junto.Acciones(args[1], args[2], args[3..]); break;
    case "mezcla": Mezcla.Ver(args[1], args[2], args[3..]); break;
    case "carteles": Carteles.Ver(args[1], args[2], args[3..]); break;
    case "aspectos": Aspectos.Ver(args[1], args[2..]); break;
    case "existe": { using var jx = new Juego(args[1]); foreach (var r in args[2..]) Console.WriteLine($"{r}: {(jx.Existe(r) ? "si" : "no")}"); break; }
    case "descriptores": Descriptor.Comprobar(args[1]); break;
    case "crudo": Crudo.Ver(args[1], args[2]); break;
    case "clon": Clon.Hacer(args[1], args[2], args[3], args[4], args[5] == "si"); break;
    case "fps": Fps.Medir(double.Parse(args[1]), args.Length > 2 ? args[2] : ""); break;
    case "puntos": Puntos.Ver(args[1], args[2..]); break;
    case "nodos": CercaNodos.Ver(args[1], float.Parse(args[2], System.Globalization.CultureInfo.InvariantCulture), float.Parse(args[3], System.Globalization.CultureInfo.InvariantCulture), float.Parse(args[4], System.Globalization.CultureInfo.InvariantCulture), args[5..]); break;
    case "medidas": Medidas.Ver(args[1], args[2], args[3]); break;
    case "alta": Alta.Ver(args[1], args[2], args[3..]); break;
    case "ciudad": Ciudad.Ver(args[1]); break;
    case "vista": Vista.Crear(args[1], args[2], args[3], args[4], args[5], args[6], args[7], args.ElementAtOrDefault(8), args.ElementAtOrDefault(9)); break;
    case "cabecera": Archivos.Cabecera(args[1]); break;
    case "sector": Consulta.Sector(args[1], args[2], args[3]); break;
    case "servicios": Servicios.Ver(args[1], args[2..]); break;
    case "pruebaA": PruebaA.Ejecutar(args[1], args[2]); break;
    default: Console.Error.WriteLine("ba11 generar <juego> <ruta.json> <relieve.json> <relieve.bin> <plantilla> <mod> | validar <juego> <mod> | empaquetar <mod> <scs> | registro <sin> <con>; consultas: ver Program.cs"); return 1;
}
return 0;

static class Archivos
{
    // Que sectores de /map/europe trae cada .scs
    public static void Sectores(string dir, string salida)
    {
        var lineas = new List<string>();
        foreach (var scs in Directory.GetFiles(dir, "*.scs").Order())
        {
            try
            {
                using var fs = HashFsReader.Open(scs);
                if (fs.EntryExists("/map/europe") != EntryType.Directory) continue;
                var s = fs.GetFiles("/map/europe").Where(f => f.EndsWith(".base")).Select(Path.GetFileNameWithoutExtension).Order().ToList();
                Console.WriteLine($"{Path.GetFileName(scs)}: {s.Count} sectores; mbd={fs.EntryExists("/map/europe.mbd")}");
                lineas.AddRange(s.Select(x => $"{Path.GetFileName(scs)}\t{x}"));
            }
            catch (Exception e) { Console.WriteLine($"{Path.GetFileName(scs)}: ERROR {e.GetType().Name} {e.Message}"); }
        }
        File.WriteAllLines(salida, lineas);
    }

    // Extrae una carpeta concreta de un .scs, con subcarpetas
    public static void Arbol(string scs, string ruta, string destino)
    {
        using var fs = HashFsReader.Open(scs);
        int n = 0;
        void Baja(string dir)
        {
            var l = fs.GetDirectoryListing(dir);
            foreach (var d in l.Subdirectories) Baja(d.StartsWith('/') ? d : dir + "/" + d);
            foreach (var x in l.Files)
            {
                var f = x.StartsWith('/') ? x : dir + "/" + x;
                var o = Path.Combine(destino, f.TrimStart('/'));
                Directory.CreateDirectory(Path.GetDirectoryName(o));
                using var i = fs.Open(f); using var s = File.Create(o); i.CopyTo(s); n++;
            }
        }
        if (fs.EntryExists(ruta) == EntryType.NotFound) { Console.WriteLine("raiz: " + string.Join(" ", new[] { "/def", "/map", "/map/europe", "/def/world", "/def/city", "/manifest.sii", "/def/ferry", "/def/country", "/material", "/model2", "/locale" }.Where(x => fs.EntryExists(x) != EntryType.NotFound))); return; }
        Baja(ruta);
        Console.WriteLine($"{n} ficheros de {ruta}");
    }

    // Cabecera auxiliar para poder abrir sectores sueltos. No se distribuye en el mod:
    // el europe.mbd del juego es formato 900 y sus sectores 901.
    public static void Cabecera(string carpetaMap)
    {
        var tmp = Directory.CreateTempSubdirectory("mbd").FullName;
        new TruckLib.ScsMap.Map("europe") { NormalScale = 19, CityScale = 3, EuropeMapUiCorrections = true }.Save(tmp, false);
        File.Copy(Path.Combine(tmp, "europe.mbd"), Path.Combine(carpetaMap, "europe.mbd"), true);
    }

    // Copia solo /map (cabecera y sectores) de un .scs a una carpeta
    public static void Extraer(string scs, string destino)
    {
        using var fs = HashFsReader.Open(scs);
        Directory.CreateDirectory(Path.Combine(destino, "map", "europe"));
        var ficheros = fs.GetFiles("/map/europe").ToList();
        if (fs.EntryExists("/map/europe.mbd") != EntryType.NotFound) ficheros.Add("/map/europe.mbd");
        foreach (var f in ficheros)
        {
            using var o = File.Create(Path.Combine(destino, f.TrimStart('/')));
            using var i = fs.Open(f);
            i.CopyTo(o);
        }
        Console.WriteLine($"{Path.GetFileName(scs)}: {ficheros.Count} ficheros");
    }
}
