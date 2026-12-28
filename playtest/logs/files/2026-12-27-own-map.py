"""own-map.py REPO GAME FILE AREA NAME [WAS|-] [SOURCE]: a small map of a player's own, a copy of area SOURCE, with one item under the key "it" on the way in (GAME: sl or wotr; WAS: the number the map had before)."""
import json, sys
repo, game, file, area, name = sys.argv[1:6]; rav = game == "wotr"
l = {"version": 1, "game": game, "source": int(sys.argv[7]) if len(sys.argv) > 7 else (0x2 if not rav else 0x20), "area": int(area), "name": name.split()[-1] + " map", "flags": {}, "counters": {},
     "items": {"it": {"base": 1033 if not rav else 813, "name": name}}, "actors": [], "objects": [],
     "triggers": [{"rect": r, "actions": [{"give": {"item": "it"}}, {"message": "You find the " + name + "."}]} for r in ([[32, 24, 2, 12]] if not rav else [[34, 26, 12, 2], [36, 20, 1, 6], [42, 20, 1, 6]])]}
if len(sys.argv) > 6 and sys.argv[6] != "-": l["was"] = [int(sys.argv[6])]
open(f"{repo}/obsidian-edition/areas/{game}/{file}", "w").write(json.dumps(l))
