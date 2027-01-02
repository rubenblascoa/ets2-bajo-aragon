"""Uso del suelo del Maestrazgo para la Ruta del Silencio (OpenStreetMap, ODbL). -> data/grande/osm/suelo_silencio.json"""
import json,urllib.parse,urllib.request,time
q='[out:json][timeout:90];(way["landuse"](40.49,-0.68,40.87,-0.37);way["natural"~"^(wood|scrub|heath|bare_rock|grassland|cliff|scree)$"](40.49,-0.68,40.87,-0.37);rel["landuse"](40.49,-0.68,40.87,-0.37);rel["natural"~"^(wood|scrub|heath|bare_rock|grassland)$"](40.49,-0.68,40.87,-0.37););out geom;'
d=json.load(urllib.request.urlopen(urllib.request.Request("https://overpass-api.de/api/interpreter",urllib.parse.urlencode({"data":q}).encode(),{"User-Agent":"map-tools/1.0"}),timeout=110))
json.dump(d,open("data/grande/osm/suelo_silencio.json","w",encoding="utf-8"),ensure_ascii=False)
from collections import Counter
print(len(d["elements"]),Counter((e['type'],e['tags'].get('landuse') or e['tags'].get('natural')) for e in d["elements"]).most_common(20))
