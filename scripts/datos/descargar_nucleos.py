"""Nucleos de poblacion de toda la zona, hasta los seis enlaces. OSM, ODbL."""
import json, urllib.parse, urllib.request
q = '[out:json][timeout:60];node["place"~"^(city|town|village|hamlet)$"](40.25,-1.30,41.60,1.10);out;'
d = json.load(urllib.request.urlopen(urllib.request.Request("https://overpass-api.de/api/interpreter", urllib.parse.urlencode({"data": q}).encode(), {"User-Agent": "map-tools/1.0"}), timeout=80))
json.dump(d, open("data/osm/nucleos.json", "w", encoding="utf-8"), ensure_ascii=False); print(len(d["elements"]))
