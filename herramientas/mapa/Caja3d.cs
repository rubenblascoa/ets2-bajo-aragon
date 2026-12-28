using TruckLib.HashFs;

static class Caja3d
{
    public static void Ver(string scs, string pmd)
    {
        using var fs = HashFsReader.Open(scs);
        var m = TruckLib.Models.Model.Open(pmd, fs);
        var b = m.BoundingBox; foreach (var q in b.GetType().GetProperties()) Console.WriteLine($"{q.Name} = {q.GetValue(b)}"); foreach (var q in b.GetType().GetFields()) Console.WriteLine($"{q.Name} = {q.GetValue(b)}");
    }
}
