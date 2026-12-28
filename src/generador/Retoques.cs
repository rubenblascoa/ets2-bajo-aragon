using System.Numerics;
using System.Reflection;
using TruckLib;
using TruckLib.ScsMap;

// Cambios puntuales en elementos de SCS: se sustituyen solo sus bytes y el resto del fichero queda igual.
static class Retoques
{
    static readonly MethodInfo Fabrica = typeof(Map).Assembly.GetType("TruckLib.ScsMap.Serialization.MapItemSerializerFactory").GetMethod("Get");

    static byte[] Bytes(MapItem i)
    {
        using var s = new MemoryStream(); using var w = new BinaryWriter(s);
        var f = Fabrica.Invoke(null, [i.ItemType]);
        f.GetType().GetMethod("Serialize", [typeof(BinaryWriter), typeof(MapItem)]).Invoke(f, [w, i]);
        return s.ToArray();
    }

    // Exige encontrar los bytes originales exactamente una vez: si TruckLib no los reproduce, se para.
    public static void Cambiar(byte[] fichero, MapItem i, Action cambio)
    {
        var a = Bytes(i); cambio(); var b = Bytes(i);
        var sp = fichero.AsSpan(); int p = sp.IndexOf(a);
        if (a.Length != b.Length || p < 0 || sp[(p + 1)..].IndexOf(a) >= 0) throw new InvalidDataException($"no se puede retocar {i.GetType().Name} {i.Uid:x}");
        b.CopyTo(fichero, p);
    }

    // Baja 500 m los nodos de un elemento suelto (muros invisibles y decorado que estorban)
    public static void Hundir(byte[] fichero, IEnumerable<INode> nodos, ulong duenio)
    {
        foreach (var n in nodos)
        {
            if (new[] { n.ForwardItem, n.BackwardItem }.Any(x => x != null && x.Uid != 0 && x.Uid != duenio)) throw new InvalidDataException("nodo compartido");
            var clave = new byte[20]; BitConverter.GetBytes(n.Uid).CopyTo(clave, 0);
            int[] pos = [(int)MathF.Round(n.Position.X * 256), (int)MathF.Round(n.Position.Y * 256), (int)MathF.Round(n.Position.Z * 256)];
            for (int k = 0; k < 3; k++) BitConverter.GetBytes(pos[k]).CopyTo(clave, 8 + 4 * k);
            var sp = fichero.AsSpan(); int p = sp.IndexOf(clave);
            if (p < 0 || sp[(p + 1)..].IndexOf(clave) >= 0) throw new InvalidDataException($"nodo {n.Uid:x} no encontrado una sola vez");
            BitConverter.GetBytes(pos[1] - 500 * 256).CopyTo(fichero, p + 12);
        }
    }

    // Distancia de un punto a la planta de mountain5 (caja medida en su .pmd), contando giro y escala
    public static float AMontana(Model m, Vector3 centro, Vector3 p)
    {
        var l = Vector3.Transform(p - centro, Quaternion.Inverse(m.Node.Rotation)); var s = m.Scale;
        float dx = MathF.Max(MathF.Max(-190.6f * s.X - l.X, l.X - 188.5f * s.X), 0), dz = MathF.Max(MathF.Max(-95f * s.Z - l.Z, l.Z - 94.6f * s.Z), 0);
        return MathF.Sqrt(dx * dx + dz * dz);
    }
}
