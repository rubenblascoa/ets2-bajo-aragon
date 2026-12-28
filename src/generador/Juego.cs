using System.Text.RegularExpressions;
using TruckLib.HashFs;

// Lectura de los archivos del juego. Solo lectura: nunca escribe en la carpeta de ETS2.
// Solo se abren el juego base y el DLC Iberia, el requisito del mod: lo que este en otro DLC cuenta como inexistente.
sealed partial class Juego : IDisposable
{
    public static readonly string[] Permitidos = ["base", "base_cfg", "base_map", "base_share", "base_vehicle", "core", "def", "effect", "dlc_iberia"];
    readonly List<(string nombre, IHashFsReader fs)> archivos = [];
    readonly HashSet<string> otros = [];
    readonly string carpeta;
    Dictionary<string, string> unidades;

    public Juego(string carpeta)
    {
        this.carpeta = carpeta;
        foreach (var n in Permitidos)
        {
            var f = Path.Combine(carpeta, n + ".scs");
            if (!File.Exists(f)) throw new FileNotFoundException($"falta {n}.scs en {carpeta}");
            archivos.Add((n, HashFsReader.Open(f)));
        }
    }

    public IHashFsReader Archivo(string nombre) => archivos.First(a => a.nombre == nombre).fs;
    public bool Existe(string ruta) => archivos.Any(a => a.fs.EntryExists(ruta) == EntryType.File);
    public IHashFsReader Con(string ruta) => archivos.Select(a => a.fs).FirstOrDefault(f => f.EntryExists(ruta) == EntryType.File);

    // En que DLC opcional esta un fichero que falta en el juego base e Iberia (para explicar el error)
    public string EnOtroDlc(string ruta)
    {
        foreach (var f in Directory.GetFiles(carpeta, "dlc_*.scs").Where(f => !Permitidos.Contains(Path.GetFileNameWithoutExtension(f))))
            try { using var fs = HashFsReader.Open(f); if (fs.EntryExists(ruta) == EntryType.File) return Path.GetFileNameWithoutExtension(f); }
            catch (Exception) { otros.Add(f); }     // DLC con otro formato: no se puede mirar
        return null;
    }

    // Copia los ficheros de un sector. Iberia primero: sus sectores sustituyen a los del juego base.
    public void Sector(string sector, string destino)
    {
        foreach (var (_, fs) in archivos.OrderByDescending(a => a.nombre == "dlc_iberia"))
        {
            if (fs.EntryExists($"/map/europe/{sector}.base") != EntryType.File) continue;
            Directory.CreateDirectory(destino);
            foreach (var e in new[] { ".base", ".aux", ".data", ".desc", ".snd", ".layer" })
            {
                if (fs.EntryExists($"/map/europe/{sector}{e}") != EntryType.File) continue;
                using var i = fs.Open($"/map/europe/{sector}{e}"); using var o = File.Create(Path.Combine(destino, sector + e)); i.CopyTo(o);
            }
            return;
        }
        throw new FileNotFoundException("el juego no tiene el sector " + sector);
    }

    // Unidades de definicion ("prefab_model prefab.ibe13") con el texto de su bloque
    public IReadOnlyDictionary<string, string> Unidades => unidades ??= Leer();

    Dictionary<string, string> Leer()
    {
        var r = new Dictionary<string, string>();
        foreach (var (n, fs) in archivos)
            foreach (var dir in new[] { "/def", "/def/world", "/def/country", "/def/city" })
            {
                if (fs.EntryExists(dir) != EntryType.Directory) continue;
                foreach (var x in fs.GetFiles(dir).Where(x => x.EndsWith(".sii") || x.EndsWith(".sui")))
                {
                    using var s = new StreamReader(fs.Open(x.StartsWith('/') ? x : dir + "/" + x));
                    Extraer(s.ReadToEnd(), r);
                }
            }
        return r;
    }

    public static void Extraer(string texto, Dictionary<string, string> r)
    {
        var m = Unidad().Matches(texto);
        for (int i = 0; i < m.Count; i++)
            r.TryAdd($"{m[i].Groups[1].Value} {m[i].Groups[2].Value}", texto[m[i].Index..(i + 1 < m.Count ? m[i + 1].Index : texto.Length)]);
    }

    public static string Campo(string bloque, string campo) => Regex.Match(bloque, $@"^\s*{campo}\s*:\s*""?([^""\r\n]+)", RegexOptions.Multiline) is { Success: true } m ? m.Groups[1].Value.Trim() : null;

    [GeneratedRegex(@"^\s*(\w+)\s*:\s*([\w.]+)\s*(?:(?://|#).*)?\s*\{", RegexOptions.Multiline)]
    private static partial Regex Unidad();

    public void Dispose() { foreach (var (_, f) in archivos) (f as IDisposable)?.Dispose(); }
}
