"""Edificios, farolas y aceras de las afueras. La ciudad pone los suyos (scripts/replica); aqui, de momento, nada. -> data/tramo_vestido.json"""
import json
json.dump(dict(edificios=[], farolas=[], objetos=[], curvas=[], acera=[]), open("data/tramo_vestido.json", "w", encoding="utf-8"), indent=0)
