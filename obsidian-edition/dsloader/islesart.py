"""Shipped Grey Isles scenery and tile banks. No installed pictures in layouts."""
import json
import struct
from functools import lru_cache

from . import art, dataitems, icons, isles, ravshine

# Positive editor donor keys above the stock area range. Save only names.
SETS = ("shore", "tunnel", "market", "house", "tribe", "druid", "ruins", "maze", "giants")
DONORS = {name: i for i, name in enumerate(SETS, 256)}
SCENERY = ("tent", "lodge", "totem", "drying-rack", "fruit-stall", "pottery-stall",
           "crate", "jars", "skimmer", "collapse", "standing-stones", "obelisk",
           "bed", "table", "chest", "strongbox", "cleared", "brazier", "fire-pit",
           "lit-brazier", "lit-fire-pit", "orb", "lit-orb", "skimmer-intact")
LAMP_SWITCHES = ("lamp-switch-1", "lamp-switch-2", "lamp-switch-3")
# Allocate from the high end to keep existing object numbers stable.
RETROFITS = LAMP_SWITCHES + ("crawl-seal", "crawl-open")
SL_SCENERY = RETROFITS + (
    "salt-stack", "salt-sledge", "tsalaxa", "warehouse", "house-gate",
    "spice-stall", "spice-stall-shut", "silk-stall", "silk-stall-shut",
    "relic-stall", "relic-stall-shut", "moored-skimmer", "halfling-stair",
    "keepers-stone", "keepers-bell", "pallet", "pen-bars", "glyph-door",
    "glyph-open", "olom", "driftweed", "reed-hut", "shaman-hut", "horn-totem",
    "chief-seat", "kivssan-stone",
    "hall-arch", "freight-arch", "hold-bars", "hold-open", "water-trough",
)
LIGHTS = {"lit-brazier": 8100, "lit-fire-pit": 8101, "lit-orb": 8102}
# Two-frame scenery a script switches with `toggle` (22h 5): closed or full first, then open or shut.
TOGGLES = ("crawl-seal", "glyph-door", "hold-bars", "spice-stall", "silk-stall", "relic-stall")


def toggle_script():
    """SCMD for a two-frame toggle, as the Sewers' secret wall and grate have (SL SCMD 153 and 147):
    every slot shows frame 0 and holds; slot 34, which 22h 5 plays, shows frame 1 and holds. A second
    22h 5 plays the object's slot 0 again."""
    slots = [0] * 36
    slots[34] = 1
    hold = 2  # (byte 2: stay on this step)
    return struct.pack("<36H", *slots) + bytes([0, 0, hold, 0, 0, 0, 0, 0]) + bytes([1, 0, hold, 0, 0, 0, 0, 0])


def variant(game):
    return "wr" if game == "wotr" else "sl"


@lru_cache(maxsize=18)
def tiles(game, donor):
    if donor not in DONORS.values():
        raise ValueError("Unknown Isles tile set")
    path = isles.ROOT / "tiles" / variant(game) / (SETS[donor-256] + ".json")
    bank = json.loads(path.read_text(encoding="ascii"))
    # A bank may reserve numbers for artwork shipping separately.
    for key, pixels in bank.get("fills", {}).items():
        n = int(key)
        bank["tiles"].extend([None] * (n - len(bank["tiles"])))
        if bank["tiles"][n-1] is not None:
            raise ValueError(f"Isles fill {n} overlaps another tile")
        bank["tiles"][n-1] = pixels
    return bank


def tile_numbers(game, donor):
    return [n for n, pixels in enumerate(tiles(game, donor)["tiles"], 1) if pixels]


@lru_cache(maxsize=512)
def tile(game, donor, number, palette, alternate=False):
    bank = tiles(game, donor)
    if not 1 <= number <= len(bank["tiles"]) or not bank["tiles"][number-1]:
        raise ValueError("Unknown Isles tile")
    indices = bytes.fromhex(bank["alternates"][str(number)] if alternate else bank["tiles"][number-1])
    skip = ravshine.CYCLED if game == "wotr" else {p for run, _ in ravshine.SL_RUNS for p in run}
    choices = [(i, rgb) for i, rgb in enumerate(art.palette_colours(palette)) if i and i not in skip]
    mapping = {}
    for i in set(indices):
        r, g, b = bank["colours"][i]
        mapping[i] = min(choices, key=lambda c: (r-c[1][0])**2 + (g-c[1][1])**2 + (b-c[1][2])**2)[0]
    return icons.encode([[mapping[p] for p in indices[j:j+16]] for j in range(0, 256, 16)])


def scenery(ref):
    if isinstance(ref, dict) and ref.get("art", "").startswith("grey-isles/"):
        name = ref["art"].split("/", 1)[1]
        if name in SCENERY + SL_SCENERY and len(ref) == 1:
            return name


def label(name):
    return name.replace("-", " ").title() + (" (blocks)" if name != "cleared" else "")


def place(chunks, game, name, obj, pic):
    if name in SL_SCENERY and game != "sl":
        raise ValueError(f"{name} requires Shattered Lands")
    data = (isles.ROOT / "scenery" / variant(game) / (name + ".chunk")).read_bytes()
    width, height = art.decode_frame(data)[:2]
    chunks["BMP ", pic] = data
    script = 0
    if name in TOGGLES:
        script = pic
        chunks["SCMD", script] = toggle_script()
    chunks["OJFF", obj] = struct.pack("<Hhh6xHH", 16, width//2, height-3, pic, script)


def build(imports, name):
    obj = imports.allocate(retrofit=name in RETROFITS)
    pic = LIGHTS.get(name, obj)
    place(imports.chunks, imports.stock.game, name, obj, pic)
    if name in LAMP_SWITCHES:
        # Native switch, ready for a separate Use hook at each lamp.
        imports.chunks["RDFF", obj] = dataitems.renumbered(imports.objects["RDFF", 2243], obj)
    for key in (("BMP ", pic), ("SCMD", pic)):
        for source in (imports.stock.resources, imports.objects):
            if key in imports.chunks and key in source and source[key] != imports.chunks[key]:
                raise ValueError(f"Picture {pic} already in use")
    return obj


def catalogue(stock):
    result = isles.Catalogue(stock)
    names = SCENERY + SL_SCENERY if stock.game == "sl" else SCENERY
    for i, name in enumerate(names, len(result.ids)+1):
        result.ids[name] = i
        result.names[i] = label(name)
        result.refs[i] = {"art": "grey-isles/" + name}
        place(result.objects, stock.game, name, i, i)
    return result
