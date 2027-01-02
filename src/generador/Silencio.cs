using System.Globalization;
using System.Numerics;
using System.Text;
using System.Text.Json;
using TruckLib.ScsMap;

// Ruta del Silencio: casas de los pueblos, Organos de Montoro y su choque (scripts/silencio). Los sitios vienen ya en metros del juego: x, alto, z
static class Silencio
{
    static List<JsonElement> Lee(string dir, string f) => [.. JsonDocument.Parse(File.ReadAllText(Path.Combine(dir, f))).RootElement.EnumerateArray()];
    static float N(JsonElement e, string k) => e.GetProperty(k).GetSingle();
    public static void Poner(Map m, string dir)
    {
        int casas = 0, choques = 0;
        foreach (var q in Lee(dir, "colocacion.json"))
        {
            var t = q.GetProperty("t").GetString(); var o = Model.Add(m, new(N(q, "x"), N(q, "y"), N(q, "z")), t, "default", "default"); o.ViewDistance = (ushort)(t.StartsWith("sil_org") ? 2000 : 1200);
            o.Node.ForwardCountry = o.Node.BackwardCountry = 42; Comun.Caja(o, N(q, "r") + 60); casas++;
        }
        foreach (var q in Lee(dir, "choque.json"))      // aqui la y es el norte y la z el alto, como lo escribe choque.py
        { var o = TruckLib.ScsMap.Sign.Add(m, new(N(q, "x"), N(q, "z"), -N(q, "y")), q.GetProperty("t").GetString(), ""); o.Node.ForwardCountry = o.Node.BackwardCountry = 42; Comun.Caja(o, N(q, "r") + 5); choques++; }
        Console.WriteLine($"silencio: {casas} modelos y {choques} cuadros con choque");
    }
    // Definicion de las senales invisibles que llevan el choque, igual que en la ciudad
    public static void Ficheros(string dir, string mod)
    {
        var ch = new StringBuilder("SiiNunit\n{\n");
        foreach (var x in Lee(dir, "choque.json")) { var t = x.GetProperty("t").GetString(); ch.Append($"sign_model : sign.{t}\n{{\n\tsign_name: \"ba11 choque {t}\"\n\tmodel_desc: \"/model/sign/navigation/stand/stand_invisible_single.pmd\"\n\tmodel_coll: \"/model/ba11/{t}.pmc\"\n\tlook_name: \"default\"\n\tcategory: \"signs/es\"\n\tdynamic: false\n\tmass: 200\n\troad_model: false\n\tinstanced: false\n}}\n\n"); }
        File.WriteAllText(Path.Combine(Directory.CreateDirectory(Path.Combine(mod, "def", "world")).FullName, "sign.ba11_choque_silencio.sii"), ch.Append("}\n").ToString(), new UTF8Encoding(false)); Console.WriteLine("silencio: choques definidos");
    }
}
