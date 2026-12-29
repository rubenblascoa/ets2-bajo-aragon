using System.Diagnostics;
using System.Runtime.InteropServices;
// Cuenta los fotogramas nuevos que llegan a la pantalla durante unos segundos (duplicacion de escritorio de Windows; no toca el juego).
// El techo es la frecuencia del monitor. Uso: ba11 fps <segundos> [etiqueta]   -> media, 1 % bajo (media del 1 % de fotogramas mas lentos)
static unsafe class Fps
{
    [DllImport("d3d11.dll")] static extern int D3D11CreateDevice(nint adaptador, int tipo, nint sw, uint flags, nint niveles, uint n, uint sdk, out nint disp, nint nivel, out nint ctx);
    static nint V(nint o, int i) => (*(nint**)o)[i];
    static void Bien(int hr, string que) { if (hr < 0) throw new InvalidOperationException($"{que}: 0x{hr:x8}"); }
    static nint Pide(nint o, string iid) { var g = new Guid(iid); Bien(Marshal.QueryInterface(o, in g, out var r), iid); return r; }
    [StructLayout(LayoutKind.Sequential)] struct Info { public long Presentado, Raton; public uint Acumulados; public int Unidos, Protegido, X, Y, Visible; public uint Meta, Forma; }

    public static void Medir(double segundos, string etiqueta)
    {
        Bien(D3D11CreateDevice(0, 1, 0, 0, 0, 0, 7, out var disp, 0, out _), "D3D11"); nint a, s, d;
        Bien(((delegate* unmanaged<nint, nint*, int>)V(Pide(disp, "54ec77fa-1377-44e6-8c32-88fd5f44c84c"), 7))(Pide(disp, "54ec77fa-1377-44e6-8c32-88fd5f44c84c"), &a), "adaptador");
        Bien(((delegate* unmanaged<nint, uint, nint*, int>)V(a, 7))(a, 0, &s), "pantalla"); var s1 = Pide(s, "00cddea8-939b-4b83-a340-a685226666cc");
        Bien(((delegate* unmanaged<nint, nint, nint*, int>)V(s1, 22))(s1, disp, &d), "duplicar");
        var T = new List<double>(); long antes = 0; var reloj = Stopwatch.StartNew(); uint saltos = 0;
        while (reloj.Elapsed.TotalSeconds < segundos)
        {
            Info i; nint r; int hr = ((delegate* unmanaged<nint, uint, Info*, nint*, int>)V(d, 8))(d, 250, &i, &r);
            if (hr == unchecked((int)0x887A0027)) continue; Bien(hr, "fotograma");
            if (i.Presentado != 0) { if (antes != 0) { double ms = (i.Presentado - antes) * 1000.0 / Stopwatch.Frequency; uint n = Math.Max(1, i.Acumulados); saltos += n - 1; for (int k = 0; k < n; k++) T.Add(ms / n); } antes = i.Presentado; }
            Marshal.Release(r); ((delegate* unmanaged<nint, int>)V(d, 14))(d);
        }
        if (T.Count < 10) { Console.WriteLine($"{etiqueta};sin fotogramas"); return; }
        var peor = T.OrderDescending().Take(Math.Max(1, T.Count / 100)).Average(); Console.WriteLine(FormattableString.Invariant($"{etiqueta};{1000 / T.Average():F1};{1000 / peor:F1};{T.Count};{saltos}"));
    }
}
