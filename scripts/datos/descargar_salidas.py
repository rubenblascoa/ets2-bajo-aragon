"""Baja de OSM las carreteras de las seis salidas hasta su enlace, fuera del recorte de carreteras.json. ODbL."""
import json, urllib.parse, urllib.request
q = '[out:json][timeout:90];way["highway"~"^(motorway|trunk|primary|secondary)(_link)?$"]["ref"~"(^|;) *(N-232|N-211|N-420|N-211a|N-232a|A-226|A-23|AP-2|AP-7|A-7|N-2|N-II|N-340|N-234|A-68|C-12|A-2)([a-z])? *(;|$)"](40.15,-1.45,41.70,1.35);out tags geom;'
r = urllib.request.Request("https://overpass-api.de/api/interpreter", urllib.parse.urlencode({"data": q}).encode(), {"User-Agent": "map-tools/1.0"})
d = json.load(urllib.request.urlopen(r, timeout=100))
for w in d["elements"]: w["geometry"] = [{"lat": round(p["lat"], 5), "lon": round(p["lon"], 5)} for p in w["geometry"]]; w.pop("bounds", 0)
json.dump(d, open("data/osm/salidas.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(len(d["elements"]), d.get("remark"))
