using System.Reflection;
using TruckLib.ScsMap;
// Todas las propiedades de los terrenos de agua, para comparar los nuestros con los de SCS. Uso: ba11 agua2 <carpeta con mapa> <sector>
static class Agua2
{
    static void Vuelca(object o, string p, int n)
    {
        foreach (var q in o.GetType().GetProperties().Where(q => q.GetIndexParameters().Length == 0))
        {
            object v; try { v = q.GetValue(o); } catch { continue; }
            if (v == null || q.Name is "Uid" or "Node" or "ForwardNode") continue;
            if (n > 0 && v.GetType().Namespace?.StartsWith("TruckLib") == true && v.GetType().IsClass) { Vuelca(v, p + q.Name + ".", n - 1); continue; }
            Console.WriteLine($"{p}{q.Name} = {(v is System.Collections.ICollection c ? $"[{c.Count}] " + string.Join(",", c.Cast<object>().Take(6)) : v)}");
        }
    }
    public static void Ver(string dir, string sector)
    {
        var t = Insercion.Abrir(dir, [sector]).MapItems.Values.OfType<Terrain>().First(t => t.Right.Terrain.QuadData.BrushMaterials.Any(b => b.Name.ToString() == "182"));
        Console.WriteLine($"{t.Node.Position} {t.ForwardNode.Position} giro {t.Node.Rotation}"); var c = Comun.LeerCaja(t); Console.WriteLine($"caja {string.Join(" ", c.Minimums)} | {string.Join(" ", c.Maximums)}"); Vuelca(t, "", 3);
    }
}
