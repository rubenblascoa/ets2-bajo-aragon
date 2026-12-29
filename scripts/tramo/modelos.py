"""Edificios de Iberia elegidos a la vista y con que edificio real se corresponde cada uno. Los usan vestir.py y casco.py."""
import csv
MED = {r["token"]: r for r in csv.DictReader(open("salida/medidas.csv", encoding="utf-8"), delimiter=";")}
# cara: hacia donde mira la fachada en el modelo (visto en scripts/catalogo.sh). tipo: que edificios reales puede representar. plantas aproximadas
C = [("ibe_4", "-z", "casa", 2, ["default", "v1"]), ("ibe_5", "-z", "casa", 2, ["default", "v1"]), ("ibe_1", "-z", "casa", 2, ["default", "v1"]), ("ibe_8", "-z", "casa", 2, ["default", "v1"]),
     ("ibe_0", "-z", "casa", 2, ["default", "v1"]), ("ibe_3", "-z", "casa", 2, ["default", "v1"]), ("ibe_2", "-z", "casa", 2, ["default"]),
     ("ibe_9", "+z", "casa", 2, ["base"]), ("ibe_1m006", "-z", "casa", 1, ["var1", "var2"]),
     ("ibe_22", "+z", "piso", 3, ["orig_close"]), ("ibe_17", "+z", "piso", 4, ["base"]), ("ibe_12", "+z", "piso", 4, ["default"]), ("ibe_20001", "+z", "piso", 4, ["tiles", "brick"]), ("ibe_2r001", "+z", "piso", 3, ["plaster", "brick"]),
     ("ibe_2g003", "+z", "piso", 4, ["win_ends"]), ("ibe_0900k", "+z", "piso", 3, ["default"]), ("ibe_27", "+z", "oficina", 3, ["v1"]), ("ibe_1l001", "-z", "piso", 5, ["default"]),
     ("ibe_16", "+z", "nave", 1, ["base"]), ("ibe_24", "+z", "nave", 1, ["base"]), ("ibe_23", "+z", "nave", 1, ["garage"]), ("ibe_7", "+z", "nave", 1, ["back_full"]), ("ibe_13", "+z", "nave", 2, ["full_house"]), ("ibe_6", "+z", "nave", 2, ["base"]),
     ("ibe_0z001", "-z", "nave", 2, ["shop", "garage"]), ("ibe_0u001", "-z", "tienda", 2, ["default"]), ("ibe_0w007", "-z", "tienda", 2, ["v0", "v1", "v2"]), ("ibe_0v003", "+z", "tienda", 1, ["var1", "var2", "var3"]), ("ibe_1r002", "+z", "tienda", 2, ["es_1", "es_2"]),
     ("ibe_18", "+z", "bar", 1, ["full_house"]), ("ibe_11001", "-z", "hotel", 3, ["default"]), ("ibe_0900i", "-z", "tienda", 2, ["front"]), ("ibe_1l005", "-z", "oficina", 1, ["default"])]
SIRVE = {"residential": {"casa", "piso"}, "industrial": {"nave", "tienda"}, "2_retail": {"tienda", "nave", "bar"}, "1_office": {"oficina", "nave"}, "3_publicServices": {"oficina", "piso"}, "?": {"casa"}}

def caja(t, cara):
    m = MED[t]; x0, z0, w, d = float(m["min_x"]), float(m["min_z"]), float(m["ancho_x"]), float(m["fondo_z"])
    # fachada, fondo, centro a lo largo y distancia del origen a la linea de fachada
    return (w, d, x0+w/2, -z0) if cara == "-z" else (w, d, -(x0+w/2), z0+d)
