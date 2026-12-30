using System.Numerics;
using System.Text.Json;
using TruckLib.ScsMap;
using Xunit;

// Pruebas que no necesitan archivos del juego: son las que ejecuta GitHub Actions.
public class Pruebas
{
    static readonly string Raiz = Buscar();
    static string Buscar()
    { var d = new DirectoryInfo(AppContext.BaseDirectory); while (!File.Exists(Path.Combine(d.FullName, "mod", "manifest.sii"))) d = d.Parent; return d.FullName; }

    static readonly HashSet<ulong> Nada = [];
    static Map Mapa() => new("t");
    static Validador Revisar(Map m) { var v = new Validador(); v.Enlaces(m, Nada, Nada); v.Duplicados(m, Nada); return v; }

    static (string dir, string sector) Guardar(Map m, Dictionary<ulong, ulong> ids = null)
    {
        foreach (var i in m.MapItems.Values) Comun.Caja(i, 10);
        var d = Directory.CreateTempSubdirectory("ba11t").FullName; m.Save(d, false);
        var e = Path.Combine(d, "t");
        if (ids != null) foreach (var f in Directory.GetFiles(e)) File.WriteAllBytes(f, Identificador.Aplicar(File.ReadAllBytes(f), ids));
        return (e, Path.GetFileNameWithoutExtension(Directory.GetFiles(e, "*.base").Single()));
    }

    [Fact] public void Carretera_correcta_no_da_errores()
    {
        var m = Mapa(); Road.Add(m, new(10, 0, 10), new(100, 0, 10), "ibe14").Append(new(200, 0, 10));
        var v = Revisar(m); Assert.Empty(v.Errores); Assert.Equal(2, v.Avisos.Count);
    }

    [Fact] public void Detecta_nodo_suelto()
    { var m = Mapa(); m.AddNode(new Vector3(5, 0, 5)); Assert.Contains(Revisar(m).Errores, e => e.StartsWith("nodo suelto")); }

    [Fact] public void Detecta_carreteras_sin_unir()
    {
        var m = Mapa(); Road.Add(m, new(10, 0, 10), new(100, 0, 10), "ibe14"); Road.Add(m, new(101, 0, 10), new(200, 0, 10), "ibe14");
        Assert.Contains(Revisar(m).Errores, e => e.StartsWith("carreteras sin unir"));
    }

    [Fact] public void Detecta_referencia_rota()
    {
        var m = Mapa(); var r = Road.Add(m, new(10, 0, 10), new(100, 0, 10), "ibe14"); m.MapItems.Remove(r.Uid);
        Assert.Contains(Revisar(m).Errores, e => e.StartsWith("referencia rota"));
    }

    [Theory] [InlineData(0f, true)] [InlineData(.02f, true)] [InlineData(3f, false)]
    public void Detecta_duplicados(float separacion, bool duplicado)
    {
        var m = Mapa(); Model.Add(m, new(10, 0, 10), "a", "default", "default"); Model.Add(m, new(10 + separacion, 0, 10), "a", "default", "default");
        Assert.Equal(duplicado, Revisar(m).Errores.Any(e => e.StartsWith("duplicado")));
    }

    // El camion se quedaba clavado en la calzada por estos muros (v0.1)
    [Theory] [InlineData(true)] [InlineData(false)]
    public void Detecta_terreno_con_muro(bool muro)
    {
        var m = Mapa(); var t = Terrain.Add(m, new(0, 0, 0), new(0, 0, -64), "1", 47, 47); t.Boundary = muro;
        Assert.Equal(muro, Muros.Estorban(m.MapItems.Values).Contains(t));
    }

    [Theory] [InlineData(20f, true)] [InlineData(90f, false)]
    public void Detecta_muro_de_carretera_que_corta_otra(float separacion, bool corta)
    {
        var m = Mapa(); var a = Road.Add(m, new(0, 0, 0), new(40, 0, 0), "ibe14"); a.Right.Terrain.Size = a.Left.Terrain.Size = 17;
        var b = Road.Add(m, new(0, 0, separacion), new(40, 0, separacion), "ibe14"); b.Right.Terrain.Size = b.Left.Terrain.Size = 17;
        Assert.Equal(corta, Muros.Estorban(m.MapItems.Values).Contains(a)); a.Boundary = b.Boundary = false; Assert.Empty(Muros.Estorban(m.MapItems.Values));
    }

    [Fact] public void Insercion_conserva_lo_original_y_une_la_carretera()
    {
        var a = Mapa(); var vieja = Road.Add(a, new(10, 0, 10), new(100, 0, 10), "ibe6"); Model.Add(a, new(50, 0, 50), "x", "default", "default");
        var (da, s) = Guardar(a); var fin = vieja.ForwardNode;
        var b = Mapa(); var nueva = Road.Add(b, new(100, 0, 10), new(200, 0, 10), "ibe14"); var (db, sb) = Guardar(b); Assert.Equal(s, sb);
        byte[] L(string d, string e) => File.ReadAllBytes(Path.Combine(d, s + e));
        var o = Directory.CreateTempSubdirectory("ba11t").FullName;
        foreach (var f in Directory.GetFiles(da)) File.Copy(f, Path.Combine(o, Path.GetFileName(f)));
        File.WriteAllBytes(Path.Combine(o, s + ".base"), Insercion.Mezclar(L(da, ".base"), L(db, ".base"), (nueva.Node.Uid, fin.Uid)));
        File.WriteAllBytes(Path.Combine(o, s + ".aux"), Insercion.Mezclar(L(da, ".aux"), L(db, ".aux"), null));
        File.WriteAllBytes(Path.Combine(o, s + ".data"), Insercion.MezclarDatos(L(da, ".data"), L(db, ".data")));
        var m = Insercion.Abrir(o, s);
        Assert.Equal(3, m.MapItems.Count); Assert.Equal(4, m.Nodes.Count);
        Assert.Equal(nueva.Uid, m.Nodes[fin.Uid].ForwardItem.Uid); Assert.Equal(vieja.Uid, m.Nodes[fin.Uid].BackwardItem.Uid);
        Assert.Empty(Revisar(m).Errores);
    }

    [Fact] public void Mismo_mapa_da_mismos_ficheros()
    {
        byte[] Uno() { var m = Mapa(); Road.Add(m, new(10, 0, 10), new(100, 0, 10), "ibe14").Append(new(200, 0, 10)); var (d, s) = Guardar(m, Identificador.Tabla(m)); return File.ReadAllBytes(Path.Combine(d, s + ".base")); }
        Assert.Equal(Uno(), Uno());
    }

    // Con 36 siempre, el juego lee mal los vertices de las piezas con varias capas y las paredes salen estiradas
    [Theory] [InlineData(1, 36)] [InlineData(2, 44)] [InlineData(3, 52)]
    public void Cada_pieza_lleva_sus_bytes_por_vertice(int capas, int bytes)
    {
        var m = new TruckLib.Models.Model(); m.Parts.Clear(); m.Looks.Clear(); m.Variants.Clear(); var parte = new TruckLib.Models.Part { Name = "cuerpo" }; m.Parts.Add(parte);
        var p = new TruckLib.Models.Piece { UseTextureCoordinates = true, TextureCoordinateWidth = capas, TextureCoordinateMask = capas == 1 ? 0xfffffff0 : capas == 2 ? 0xffffff10 : 0xfffff210 };
        foreach (var v in new Vector3[] { new(0, 0, 0), new(1, 0, 0), new(0, 0, 1) }) p.Vertices.Add(new(v, Vector3.UnitY) { TextureCoordinates = [.. Enumerable.Repeat(Vector2.Zero, capas)] });
        p.Triangles.Add(new(0, 1, 2)); parte.Pieces.Add(p); var look = new TruckLib.Models.Look { Name = "default" }; look.Materials.Add("/model/ba11/x.mat"); m.Looks.Add(look);
        var va = new TruckLib.Models.Variant("default"); va.Attributes.Add(new() { Tag = "visible", Value = 1 }); m.Variants.Add(va);
        var d = Directory.CreateTempSubdirectory("ba11t").FullName; m.Save(d, "x"); var f = Path.Combine(d, "x.pmg"); Modelos.Pasos(f);
        var b = File.ReadAllBytes(f); Assert.Equal(bytes, BitConverter.ToInt32(b, BitConverter.ToInt32(b, 84) + 60));
    }

    [Fact] public void Registro_solo_saca_los_errores_nuevos()
    {
        string[] sin = ["00:00:01.000 : <ERROR> a", "00:00:02.000 : normal"], con = ["00:00:09.500 : <ERROR> a", "00:00:09.600 : <ERROR> a", "00:00:10.000 : <ERROR> b"];
        Assert.Equal(["<ERROR> b"], Registro.Nuevos(sin, con));
    }

    [Fact] public void Ficheros_del_mod_correctos()
    { var v = new Validador(); var u = v.Ficheros(Path.Combine(Raiz, "mod")); Assert.Empty(v.Errores); Assert.Contains("city_data city.ba11_alcaniz", u.Keys); }

    [Fact] public void Ciudad_sin_posiciones_es_error()
    {
        var d = Directory.CreateTempSubdirectory("ba11t").FullName;
        File.WriteAllText(Path.Combine(d, "x.sii"), "SiiNunit\n{\ncity_data : city.ba11_x\n{\n\tcity_name: \"X\"\n}\n}\n"); File.Copy(Path.Combine(Raiz, "mod", "manifest.sii"), Path.Combine(d, "manifest.sii"));
        var v = new Validador(); v.Ficheros(d); Assert.Contains(v.Errores, e => e.Contains("map_x_offsets"));
    }

    [Fact] public void Ruta_sin_saltos_ni_curvas_imposibles()
    {
        var j = JsonDocument.Parse(File.ReadAllText(Path.Combine(Raiz, "data", "ruta_escala.json"))).RootElement;
        var p = j.GetProperty("nodos").EnumerateArray().Select(v => new Vector2(v[0].GetSingle(), v[1].GetSingle())).ToList();
        for (int i = 1; i < p.Count; i++) Assert.InRange(Vector2.Distance(p[i - 1], p[i]), 40, 120);
        for (int i = 2; i < p.Count; i++)
        { var a = p[i - 1] - p[i - 2]; var b = p[i] - p[i - 1]; Assert.True(MathF.Acos(Math.Clamp(Vector2.Dot(a, b) / a.Length() / b.Length(), -1, 1)) < .6f, $"giro brusco en el nodo {i}"); }
    }
}
