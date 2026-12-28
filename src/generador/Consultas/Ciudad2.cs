using System.Reflection;
using TruckLib.ScsMap;

// Compara todos los campos de las areas de ciudad, incluidos los internos de la caja k-DOP
static class Ciudad2
{
    const BindingFlags F = BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public;
    static string Texto(object v) => v switch { float[] f => "[" + string.Join(" ", f.Select(x => x.ToString("0.#"))) + "]", null => "-", _ => v.ToString()! };
    public static void Ver(string mbd)
    {
        var map = Map.Open(mbd);
        foreach (var a in map.MapItems.Values.OfType<CityArea>().Take(500))
        {
            Console.WriteLine($"{a.Name} {a.Width}x{a.Height} nombre {a.ShowInUi} visita {a.TriggerVisit} pos {a.Node.Position} giro {a.Node.Rotation}");
            Console.WriteLine("   nodo rojo " + a.Node.IsRed + " fwd " + (a.Node.ForwardItem == a) + " pais " + a.Node.ForwardCountry + "/" + a.Node.BackwardCountry);
            for (var t = a.GetType(); t != null; t = t.BaseType)
                foreach (var p in t.GetProperties(F | BindingFlags.DeclaredOnly).Where(p => p.Name is "Kdop" or "ViewDistance"))
                {
                    var k = p.GetValue(a);
                    Console.WriteLine($"   {p.Name}: " + (p.Name == "Kdop" ? string.Join("; ", k!.GetType().GetProperties(F).Select(q => q.Name + "=" + Texto(q.GetValue(k)!))) : k));
                }
        }
    }
}
