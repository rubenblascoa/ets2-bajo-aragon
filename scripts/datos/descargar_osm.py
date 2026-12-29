"""Descarga de OpenStreetMap lo que falta para la etapa 2: servicios, hitos, puentes, rotondas y agua. ODbL.
Uso: python scripts/datos/descargar_osm.py [capa ...]"""
import json, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
B = "(40.45,-0.80,41.30,0.25)"
Q = {
 "servicios": f'nwr["amenity"~"^(fuel|hospital|police|bus_station|vehicle_inspection)$"]{B};nwr["shop"~"^(car|car_repair|truck|truck_repair|tyres|agrarian|supermarket)$"]{B};nwr["tourism"~"^(hotel|motel|hostel)$"]{B};nwr["highway"~"^(rest_area|services)$"]{B};nwr["landuse"="industrial"]{B};',
 "hitos": f'nwr["historic"]["name"]{B};nwr["tourism"~"^(viewpoint|attraction|museum)$"]["name"]{B};nwr["natural"~"^(peak|cliff|gorge|saddle|rock)$"]["name"]{B};nwr["mountain_pass"="yes"]{B};nwr["amenity"~"^(place_of_worship|townhall)$"]["name"]{B};nwr["highway"="raceway"]{B};',
 "viario": f'way["bridge"]["highway"~"^(trunk|primary|secondary|tertiary|residential|unclassified)"]{B};way["tunnel"="yes"]["highway"~"^(trunk|primary|secondary|tertiary)"]{B};way["junction"="roundabout"]{B};',
 "suelo": 'way["landuse"](40.93,-0.30,41.20,0.02);way["natural"~"^(wood|scrub|heath|grassland|bare_rock|scree|tree_row|water|cliff)$"](40.93,-0.30,41.20,0.02);way["leisure"~"^(park|garden|pitch)$"](40.93,-0.30,41.20,0.02);way["barrier"~"^(wall|fence|hedge|retaining_wall|guard_rail)$"](40.93,-0.30,41.20,0.02);node["highway"="street_lamp"](40.93,-0.30,41.20,0.02);',
 "agua": f'way["waterway"="river"]["name"]{B};nwr["natural"="water"]["name"]{B};',
}
def baja(k):
    q = f"[out:json][timeout:80];({Q[k]});out {'geom' if k in ('viario', 'agua', 'suelo') else 'tags center'};"
    r = urllib.request.Request("https://overpass-api.de/api/interpreter", urllib.parse.urlencode({"data": q}).encode(), {"User-Agent": "map-tools/1.0"})
    try: d = json.load(urllib.request.urlopen(r, timeout=90))
    except Exception as e: return f"{k}: FALLO {e}"
    json.dump(d, open(f"data/{'grande/' if k == 'suelo' else ''}osm/{k}.json", "w", encoding="utf-8"), ensure_ascii=False)
    return f"{k}: {len(d['elements'])} {d.get('remark', '')}"
with ThreadPoolExecutor(2) as p:
    for r in p.map(baja, sys.argv[1:] or Q): print(r)
