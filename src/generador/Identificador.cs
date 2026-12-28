using System.Numerics;
using System.Security.Cryptography;
using System.Text;
using TruckLib.ScsMap;

// TruckLib da identificadores al azar. Aqui salen de lo que es cada cosa y donde esta, para que
// el mismo codigo genere siempre el mismo mod y las partidas no pierdan la referencia entre versiones.
static class Identificador
{
    public static ulong De(string clave) => BitConverter.ToUInt64(SHA256.HashData(Encoding.UTF8.GetBytes("ba11/" + clave)), 0) >> 1 | 1;

    static string P(Vector3 v) => $"{MathF.Round(v.X * 256)},{MathF.Round(v.Y * 256)},{MathF.Round(v.Z * 256)}";

    // Tabla azar -> fijo. Dos elementos iguales en el mismo sitio dan el mismo numero: es un duplicado y se rechaza.
    public static Dictionary<ulong, ulong> Tabla(Map m)
    {
        var t = new Dictionary<ulong, ulong>(); var usados = new HashSet<ulong>();
        void Pon(ulong uid, string clave) { var n = De(clave); if (!usados.Add(n)) throw new InvalidDataException("elemento duplicado: " + clave); t[uid] = n; }
        foreach (var n in m.Nodes.Values)
            Pon(n.Uid, $"nodo/{P(n.Position)}/{(n.ForwardItem as MapItem)?.ItemType}/{(n.BackwardItem as MapItem)?.ItemType}");
        foreach (var i in m.MapItems.Values) Pon(i.Uid, $"{i.ItemType}/{Validador.Nombre(i)}/{string.Join("/", Validador.Nodos(i).Select(n => P(n.Position)))}");
        return t;
    }

    public static byte[] Aplicar(byte[] b, Dictionary<ulong, ulong> t)
    {
        for (int i = 16; i + 8 <= b.Length; i++)
            if (t.TryGetValue(BitConverter.ToUInt64(b, i), out var n)) { BitConverter.GetBytes(n).CopyTo(b, i); i += 7; }
        return b;
    }
}
