using System.Globalization;
using TruckLib.ScsMap;

// Donde y con que ajustes usa SCS un modelo, curva, senal o elemento movil. Uso: ba11 uso <carpeta> <token,token> <sector>...
static class Uso
{
    public static void Ver(string dir, string tokens, string[] sectores)
    {
        CultureInfo.CurrentCulture = CultureInfo.InvariantCulture; var T = tokens.Split(',').ToHashSet();
        var L = Insercion.Abrir(dir, sectores).MapItems.Values.Select(i => (i, t: i switch { Model m => m.Name.ToString(), Curve c => c.Model.ToString(), Sign s => s.Model.ToString(), Mover v => v.Model.ToString(), Buildings b => b.Name.ToString(), Prefab p => p.Model.ToString(), _ => "" })).Where(x => T.Contains(x.t)).ToList();
        foreach (var g in L.GroupBy(x => (x.t, x.i.GetType().Name)).OrderBy(g => g.Key.t))
        {
            Console.WriteLine($"## {g.Key.t} {g.Key.Name}: {g.Count()}");
            foreach (var (i, _) in g.Take(3)) Console.WriteLine("   " + (i switch
            {
                Model m => $"{m.Node.Position:F1} aspecto {m.Look} variante {m.Variant} escala {m.Scale} vista {m.ViewDistance}",
                Curve c => $"{c.Node.Position:F1}->{c.ForwardNode.Position:F1} aspecto {c.Look} partes {c.FirstPart}/{c.CenterPartVariation}/{c.LastPart} escala {c.Scale} vista {c.ViewDistance} paso {c.FixedStep}",
                Mover v => $"nodos {string.Join(' ', v.Nodes.Select(n => n.Position.ToString("F1")))} aspecto {v.Look} velocidad {v.Speed} vista {v.ViewDistance}",
                Sign s => $"{s.Node.Position:F1} aspecto {s.Look} variante {s.Variant}",
                _ => ""
            }));
        }
    }
}
