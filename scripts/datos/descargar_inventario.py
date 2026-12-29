"""Baja de OpenStreetMap (ODbL) todo lo etiquetado junto a la N-232 y la N-211 en Alcañiz, para el inventario.
Uso: python scripts/datos/descargar_inventario.py"""
import json, os, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
B = "(40.94,-0.33,41.17,0.02)"
Q = {
 "inv_nodos": f'node["highway"]{B};node["traffic_sign"]{B};node["traffic_calming"]{B};node["barrier"]{B};node["power"~"tower|pole|substation|transformer"]{B};node["man_made"]{B};node["amenity"]{B};node["shop"]{B};node["tourism"]{B};node["historic"]{B};node["natural"]{B};node["public_transport"]{B};node["railway"]{B};node["enforcement"]{B};node["information"]{B};node["advertising"]{B};node["office"]{B};node["craft"]{B};',
 "inv_vias": f'way["highway"~"^(motorway|trunk|primary|secondary|tertiary|unclassified|residential|service|living_street)"]{B};',
 "inv_lineas": f'way["barrier"]{B};way["power"~"line|minor_line"]{B};way["waterway"]{B};way["man_made"]{B};way["railway"]{B};way["natural"]{B};relation["type"="enforcement"]{B};',
 "inv_zonas": f'way["landuse"]{B};relation["landuse"]{B};way["amenity"]{B};way["shop"]{B};way["tourism"]{B};way["historic"]{B};way["building"]["name"]{B};way["building"~"church|chapel|silo|industrial|warehouse|ruins|farm|hangar"]{B};way["office"]{B};way["leisure"]{B};way["ruins"]{B};',
}
def baja(k):
    d = urllib.parse.urlencode({"data": f"[out:json][timeout:55];({Q[k]});out meta geom;"}).encode()
    for u in ("https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"):
        try:
            j = json.load(urllib.request.urlopen(urllib.request.Request(u, d, {"User-Agent": "map-tools/1.0"}), timeout=60))
            if j.get("remark"): raise RuntimeError(j["remark"])
            for e in j["elements"]:
                for c in ("user", "uid", "changeset", "version"): e.pop(c, None)  # sin datos de personas
            json.dump(j, open(f"data/{'grande/' if k in ('inv_zonas', 'inv_lineas') else ''}osm/{k}.json", "w", encoding="utf-8"), ensure_ascii=False)
            return f"{k}: {len(j['elements'])} ({j['osm3s']['timestamp_osm_base']})"
        except Exception as e: f = e
    return f"{k}: FALLO {f}"
if __name__ == "__main__":
    os.makedirs("data/grande/osm", exist_ok=True)
    with ThreadPoolExecutor(2) as p: [print(r) for r in p.map(baja, Q)]
