"""Radares fijos de la zona segun OpenStreetMap (ODbL). Uso: python scripts/datos/radares.py salida.json"""
import json, sys, urllib.parse, urllib.request
Q = '[out:json][timeout:40];(node["highway"="speed_camera"](40.40,-1.00,41.40,0.30);relation["type"="enforcement"](40.40,-1.00,41.40,0.30););out body center;'
r = urllib.request.Request("https://overpass-api.de/api/interpreter", urllib.parse.urlencode({"data": Q}).encode(), {"User-Agent": "map-tools/1.0"})
d = json.load(urllib.request.urlopen(r, timeout=50))
json.dump(d, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for e in d["elements"]: print(e["type"], e["id"], e.get("lat"), e.get("lon"), e.get("tags"))
print(len(d["elements"]), "elementos")
