using System.Numerics;
using TruckLib.ScsMap;

// Mapa suelto, pequeno y a escala 1, para mirar una prueba en el editor sin cargar Europa.
static class Vista
{
    public static void Crear(string carpetaMap, string nombre, string sectores, string x, string y, string z, string rumboGrados, string escala = null, string escalaCiudad = null)
    {
        float F(string s) => float.Parse(s, System.Globalization.CultureInfo.InvariantCulture);
        var m = new Map(nombre) { NormalScale = F(escala ?? "1"), CityScale = F(escalaCiudad ?? escala ?? "1"), StartPosition = new(F(x), F(y), F(z)),
            StartRotation = Quaternion.CreateFromYawPitchRoll(F(rumboGrados) * MathF.PI / 180, escala == null ? -0.25f : 0, 0) };
        m.Save(carpetaMap, false);
        var d = Directory.CreateDirectory(Path.Combine(carpetaMap, nombre)).FullName;
        foreach (var f in Directory.GetFiles(sectores)) File.Copy(f, Path.Combine(d, Path.GetFileName(f)), true);
        Console.WriteLine($"{nombre}: {Directory.GetFiles(d, "*.base").Length} sectores");
    }
}
