using System.Text.RegularExpressions;
// Archivos de choque (.pmc) de los modelos del juego: cuales lo tienen y que llevan dentro. Uso: ba11 pmc <juego> <carpeta con defs> [filtro]
// Estructura segun ConverterPIX (structs/pmc.h, M. Wojtowicz), comprobada leyendo los del juego.
static class Pmc
{
    static int I2(Juego j, string c) { var b = j.Con(c).Extract(c)[0]; int o = BitConverter.ToInt32(b, BitConverter.ToInt32(b, 36)); return BitConverter.ToInt32(b, o + 4); }      // 0 o menos: sin cajas en la primera variante
    public static void Ver(string juegoDir, string defs, string filtro)
    {
        using var j = new Juego(juegoDir); var tipos = new Dictionary<string, int>(); int hay = 0, sin = 0, malos = 0, vistos = 0;
        var L = Directory.GetFiles(defs, "*.sii", SearchOption.AllDirectories).SelectMany(f => Regex.Matches(File.ReadAllText(f), "\"(/[^\"]+)\\.pmd\"").Select(m => m.Groups[1].Value)).Distinct().Order();
        foreach (var p in L)
        {
            var c = p + ".pmc"; if (!j.Existe(c)) { sin++; continue; } hay++; var b = j.Con(c).Extract(c)[0]; bool ver = Regex.IsMatch(p, filtro) && I2(j, c) > 0 && vistos++ < 9; int I(int o) => BitConverter.ToInt32(b, o); float F(int o) => BitConverter.ToSingle(b, o);
            if (I(0) != 6) { malos++; continue; }
            if (ver) Console.WriteLine($"{c} {b.Length} bytes; cabecera {string.Join(' ', Enumerable.Range(0, 10).Select(k => I(k * 4)))}");
            if (ver) { Console.WriteLine($"  bytes 40 a {I(36) + 4 * I(8)}: {string.Join(' ', Enumerable.Range(10, (I(36) + 4 * I(8) - 40) / 4).Select(k => I(k * 4).ToString("x")))}; final {string.Join(' ', Enumerable.Range(Math.Max(0, b.Length / 4 - 6), 6).Select(k => I(k * 4).ToString("x")))}");
                var pmg = p + ".pmg"; if (j.Existe(pmg)) { var g = j.Con(pmg).Extract(pmg)[0]; float G(int o) => BitConverter.ToSingle(g, o); Console.WriteLine($"  caja del modelo (pmg, bytes 28 a 68): {string.Join(' ', Enumerable.Range(7, 12).Select(k => G(k * 4).ToString("F2")))}"); } }
            for (int k = 0; k < I(16) && ver && k < 2; k++) { int o = I(32) + k * 16; Console.WriteLine($"  pieza {k}: aristas {I(o)} vertices {I(o + 4)} en {I(o + 8)} caras en {I(o + 12)}: {string.Join(' ', Enumerable.Range(0, Math.Min(8, I(o + 4))).Select(v => $"({F(I(o + 8) + v * 12):F2},{F(I(o + 8) + v * 12 + 4):F2},{F(I(o + 8) + v * 12 + 8):F2})"))} | {string.Join(' ', Enumerable.Range(0, Math.Min(36, I(o))).Select(v => BitConverter.ToUInt16(b, I(o + 12) + v * 2)))}"); }
            for (int v = 0; v < I(8); v++) for (int o = I(I(36) + v * 4), n = 0; ; n++)
            {
                int t = I(o), s = I(o + 4); if (s <= 0) break; if (ver && n < 4) Console.WriteLine($"  variante {v} {BitConverter.ToUInt64(b, I(24) + v * 8):x} en {o}: tipo {t} largo {s} alias {I(o + 8)} peso {(o + 16 <= b.Length ? F(o + 12) : 0)} {(s > 0 ? $"nombre {BitConverter.ToUInt64(b, o + 16):x} datos {string.Join(' ', Enumerable.Range(6, (s - 24) / 4).Select(k => k * 4 == 52 && s == 56 ? "pieza " + I(o + 52) : F(o + k * 4).ToString("F3")))}" : "")}");
                if (s <= 0) break; var q = $"tipo {t} largo {s}"; tipos[q] = tipos.GetValueOrDefault(q) + 1; o += s;
            }
        }
        Console.WriteLine($"con choque {hay}, sin choque {sin}, otra version {malos}; piezas: {string.Join(", ", tipos.Select(t => $"{t.Key}: {t.Value}"))}");
    }
}
