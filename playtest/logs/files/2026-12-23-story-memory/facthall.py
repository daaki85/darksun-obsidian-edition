# facthall.py full|laps: writes the two test maps of the story memory play into this checkout's areas/ (area 97 of
# Shattered Lands, 72 of Wake of the Ravager; a throwaway copy, never committed). Each row down the hall runs a
# trigger of the builder's own actions: every new flag cleared, asked, set, asked, then the even bits, then the odd.
# full: every place of the long numbers a flag, the counts in words. laps: the last long numbers are counters.
import json, os, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[4]; sys.path.insert(0, str(REPO / "obsidian-edition"))
from dsloader import areas, areastory
WORK = Path(os.environ.get("PLAYTEST_WORK", "/tmp/playtest")); GAMES = {"sl": WORK / "inst", "wotr": WORK / "rav"}


def make(game, src, dst, col, row, counting):
    stock = areas.Stock(GAMES[game], game, GAMES["wotr" if game == "sl" else "sl"])
    file = areas.LAYOUTS / game / "fact-hall.json"
    taken = areastory.reservations(game, file)
    halves = [n for n in areastory.places(stock) if n >= 200]
    words = areastory.free_counters(stock, taken, {})
    if counting:
        longs = halves[-2::-2][:3 if game == "sl" else 1]
        halves = [n for n in halves if n & ~1 not in longs]
        counters = dict(zip(("Laps", "Right 1", "Right 2"), longs + words))
    else:
        counters = {"Right 1": words[0], "Right 2": words[1]}
    name = "F{}.{}".format
    flags = {name(n, b): {"number": n, "bit": b} for n in halves for b in range(16)}

    def write(on, first):
        acts = [{"set" if on(b) else "clear": name(n, b)} for n in halves for b in range(16)]
        always = {"count": ["Right 1", ">=", 0]}  # (a trigger's script holds only so many actions outside a "when")
        start = [{"setcount": ["Right 1", 0]}, {"setcount": ["Right 2", 0]}] if first else []
        return start + [{"when": {"if": always, "actions": acts[i:i+60]}} for i in range(0, len(acts), 60)]

    def ask(on, counter, worth):
        out = []
        for n in halves:
            tests = {"if": [name(n, b) for b in range(16) if on(b)], "unless": [name(n, b) for b in range(16) if not on(b)]}
            out.append({"when": {**{k: v for k, v in tests.items() if v}, "actions": [{"add": [counter, worth]}]}})
        return out

    triggers, r = [], row
    for i, (on, counter, worth) in enumerate(((lambda b: False, "Right 1", 1), (lambda b: True, "Right 1", 100),
                                              (lambda b: b % 2 == 0, "Right 2", 1), (lambda b: b % 2 == 1, "Right 2", 100))):
        for actions in (write(on, i == 0), ask(on, counter, worth)):
            r += 1
            triggers.append({"rect": [col - 3, r, 7, 1], "actions": actions})
    last = [{"add": ["Laps", 1000]}] if counting else []
    triggers.append({"rect": [col - 3, r + 1, 7, 1], "actions": last + [{"message": "You have come to the end of the hall."}]})
    quest = {"name": "The long count", "place": "Hall of facts", "told": "Turn them all on.", "ended": "Every one was on.",
             "given": [name(halves[0], 15)], "done": [name(halves[0], 15), name(halves[-1], 14)],
             "steps": [name(n, 15) for n in halves[:4]] + ([["Laps", 2000]] if counting else [])}
    file.write_text(json.dumps({"version": 1, "game": game, "source": src, "area": dst, "name": "Hall of facts",
                                "arrivals": [[col, row]], "flags": flags, "counters": counters, "objects": [],
                                "triggers": triggers, "quests": [quest]}))
    print(f"{file}: {len(flags)} flags, {counters}; startat.py {dst} {col} {row}, then nine steps down")


counting = sys.argv[1:] == ["laps"]
make("sl", 2, 97, 61, 56, counting)
make("wotr", 50, 72, 76, 86, counting)
