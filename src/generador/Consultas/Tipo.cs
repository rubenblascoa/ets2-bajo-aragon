// Metodos y propiedades publicos de un tipo de TruckLib. Uso: ba11 tipo <nombre>
static class Tipo
{
    public static void Ver(string n)
    {
        foreach (var t in new[] { typeof(TruckLib.Models.Model), typeof(TruckLib.ScsMap.Map) }.SelectMany(a => a.Assembly.GetTypes()).Distinct().Where(t => t.IsPublic && (t.FullName == n || n.EndsWith('*') && t.FullName.StartsWith(n[..^1]))))
            Console.WriteLine($"{t.FullName}: " + string.Join("; ", t.GetProperties().Select(p => $"{p.Name}:{p.PropertyType.Name}")) + " | " + string.Join("; ", t.GetMethods().Where(m => m.DeclaringType == t && !m.IsSpecialName).Select(m => $"{m.Name}({string.Join(",", m.GetParameters().Select(p => p.ParameterType.Name))})")));
    }
}
