"""Grey Isles art and local creature records. The shipped art contains no game data."""
import json
import struct
from functools import lru_cache
from pathlib import Path

from . import art, dataitems, game, icons, islesrules, ravager, ravdress, ravportraits, zdragon

ROOT = Path(__file__).resolve().parents[1] / "art" / "grey-isles"
# Object numbers, not picture numbers. SL object 84 wears picture 280.
BASES = {
    "ruler": (84, 432),
    "doppelganger": (84, 432), "dirssa": (84, 432), "warrior": (84, 432),
    "female": (84, 432), "chief": (84, 432), "patriarch": (78, 131),
    "matriarch": (118, 132), "daughter": (118, 111), "guard": (105, 54),
    "agent": (105, 60), "druid": (17, 11), "kivssan": (84, 432),
    "floater": (177, 422), "giant": (308, 370), "kank": (149, 403), "erdlu": (159, 415),
    "wall-walker": (53, 403), "watcher": (114, 432),
}
# Figures that are art alone: stock records until an encounter supplies its rules. Shattered Lands' number, Wake's.
ART_BASES = {"silt-runner": (114, 432), "silt-spearman": (114, 432), "silt-leader": (84, 432),
            "salt-trader": (118, 132), "salt-guard": (105, 54), "survivor": (78, 131),
            "captain": (55, 54), "heir": (78, 131), "shaman": (84, 432), "young": (84, 432), "relic-trader": (284, 131)}
OUTER_FIGURES = {"wood-golem": (35, 540), "silt-spawn": (157, 523)}
MORE_FIGURES = {"heir-well": (78, 131), "survivor-well": (114, 131), "chief-giant": (308, 370),
                "obsidian-golem": (35, 540),  # (Draj's, of black glass)
                "kalkin": (26, 131),  # (Draj's Count Kalkin; the game's own 26 wears a cloak too)
                "kalkin-unarmed": (26, 131),  # (in his cell: the same without the dagger in his strikes)
                # Draj's people, each on the record of the one whose figure they wore before.
                "maxtlixoco": (37, 131), "jaguar-warrior": (272, 131), "tionaca": (24, 131), "tlotipec": (257, 131),
                "cocoton": (181, 131), "chimali": (118, 131),
                "jaguar": (166, 521),  # (Draj's, on the records of SL's Sand Howler and Wake's Aurumvorax)
                # The judge in the cursed ruins' tomb and the guards of its court, on SL's own zombie.
                "meorty": (114, 432), "court-guard": (266, 432),
                "braxat": (151, 198),  # (the arena's, on those of SL's Mountain Stalker and Wake's Beasthead Giant)
                "cell-guard": (105, 54),
                # The side stories': each on a record of the game's that wears the same body.
                "ular-lael": (208, 131), "citlali": (118, 131), "ohtli": (87, 131), "tochtli": (95, 131),
                "cipac": (32, 131), "white-jaguar": (166, 521)}  # (the house guard with empty hands: the maze's prisoner)
# Horrors of the silt and what hunts the floaters: on the records of the silt spawn's and the floater's.
SILT_FIGURES = {"white-horror": (119, 523), "red-horror": (157, 523), "black-horror": (157, 523), "razorwing": (177, 422)}
ART_BASES.update(OUTER_FIGURES)
ART_BASES.update(SILT_FIGURES)
ART_BASES.update(MORE_FIGURES)
# Those with a spear, a staff or a long axe in one hand. Both games stand a picture on its middle, so a weapon held out to one
# side would push its bearer to the other, up to 7 dots in a blow. These stand on their foot points instead (flag 40h):
# where the game stands the original each is drawn on.
BEARERS = ("guard", "cipac", "silt-spearman", "silt-leader", "shaman", "druid", "captain")
# Those drawn after the books' pictures, on their foot points too: a body stays where it is while an arm or a wing goes out.
# Their blows have six drawings: for each facing a moment before, between and after the three that everybody has (combat 11 on),
# and each is shown for so many 96ths of a second: slow to gather, quick to land, a moment on the blow, and back.
BLOWS = {"red-horror": (9, 12, 5, 4, 10, 8), "black-horror": (7, 10, 4, 4, 9, 7), "white-horror": (10, 12, 5, 4, 12, 9),
         "razorwing": (7, 9, 4, 4, 8, 8), "silt-spawn": (7, 9, 4, 4, 8, 7), "wall-walker": (6, 9, 4, 4, 8, 7),
         "wood-golem": (11, 14, 6, 4, 13, 10), "obsidian-golem": (10, 13, 5, 4, 13, 10)}
PLACED = {*BEARERS, *BLOWS, *zdragon.FIGURES.values()}
# Figures drawn lying down: placed on a bed or the ground, talked to from beside it, no shadow thrown (no_shadow).
LYING = ("heir", "survivor")
# The heir and Toma never leave their beds, so they only toss and turn: the frame and its wait, over and over,
# as the game's own sick patient has them (SCMD 17).
TOSSING = ((0, 60), (1, 10), (2, 30), (3, 20), (4, 110), (5, 20), (4, 20), (3, 40), (2, 100), (4, 30), (5, 50),
           (3, 100), (2, 20), (1, 20), (5, 85))
RESTLESS = {"heir": TOSSING, "survivor": TOSSING}
FIGURES = (*BASES, *ART_BASES)
# Optional SSI figures stay out of the Isles picker. Local records supply editable defaults.
SSI_BASES = dict.fromkeys(zdragon.FIGURES.values(), (151, 198))  # Mountain Stalker, Beasthead Giant
MORE_FACES = ("salt-trader", "salt-guard", "survivor", "shaman", "relic-trader")
EXTRA_FACES = ("captain", "son", "giant-chief", "elder", "ruler", "watcher")
DRAJ_FACES = ("kalkin", "maxtlixoco", "tionaca", "chimali", "tectuktitlay",  # (some have no figure of our own)
              "ydris", "balint", "izel", "xicotencatl", "nauhyotl", "tlotipec", "cocoton",
              "obsidian-smith", "weaver", "bartender", "dyer", "potter", "fruit-seller", "cloak-seller", "hungry-woman",
              "deserter", "draj-serf", "sick-wizard", "kitchen-slave", "draj-cook",
              "jaguar-warrior", "moon-priest", "villa-guard", "draj-slave", "market-captive", "pens-captive",
              "garden-captive", "hired-knife")
# The people of the Isles who had none: a figure among them speaks under its own, the rest are named in the layouts.
KIND_FACES = ("gardener", "maze-trader", "guard", "skimmer-pilot", "old-pilot", "salt-hauler", "giant", "giant-herder",
              "warrior", "female", "young")
LATE_FACES = ("meorty",
              "papan", "braxat",  # (Draj's arena: its new announcer, and what she feeds)
              "ular-lael", "citlali", "ohtli", "tochtli", "cipac")  # (Draj's side stories)
FACES = (*EXTRA_FACES, "dirssa", "patriarch", "matriarch", "daughter", "druid", "kivssan", *MORE_FACES, *DRAJ_FACES,
         *KIND_FACES, *LATE_FACES)
FIRST_FACE = 180  # the number the first of FACES has in both games, past all of their own: add new faces at the end
LIMITS = {"level": (1, 30), "hp": (1, 32767), "ac": (-20, 10), "thac0": (-20, 20),
          "attacks": (1, 12), "dice": (1, 20), "sides": (1, 100), "bonus": (-99, 99),
          "xp": (0, 2147483647), "side": (0, 7)}


def base_object(stock, name):
    return {**BASES, **ART_BASES, **SSI_BASES}[name][stock.game == "wotr"]


@lru_cache(maxsize=2)
def wake_colours(source):
    """{Shattered Lands' colour number on the maps of area SOURCE: Wake's nearest that no map changes}. Most of our art
    keeps to colours that are the same on every map, where any source will do. The table is made from the two
    games' palettes (tests/test_isles_wake.py makes it again)."""
    table = json.loads((ROOT / "wr" / "colours.json").read_text(encoding="ascii"))[str(source)]
    return dict(enumerate(table))


def chunk(path, rav, source=6):
    """A picture of ours, by its path in a game's folder. Wake takes Shattered Lands' where it has none of its own."""
    folder, file = path.rpartition("/")[::2]
    own = ROOT / folder.replace("*", "wr" if rav else "sl") / file
    if own.exists() or not rav:
        return own.read_bytes()
    return icons.recolour_frames((ROOT / folder.replace("*", "sl") / file).read_bytes(), wake_colours(source))


def key(ref):
    if ref["art"] == "ssi/giant":
        return "giant"
    if ref["art"] in zdragon.FIGURES:
        return zdragon.FIGURES[ref["art"]]
    name = ref["art"][len("grey-isles/"):]
    if name not in FIGURES or ref["art"] != "grey-isles/" + name:
        raise ValueError(f"Unknown creature art {ref['art']}")
    return name


def reference(stock, name):
    return {"art": "grey-isles/" + name, "base": base_object(stock, name)}


def records(stock, ref, objects):
    name = key(ref)
    base = base_object(stock, name)
    if ref.get("base", base) != base or set(ref) - {"art", "base", "stats"}:
        raise ValueError(f"Use base object {base} for {name} in {stock.game}")
    rows, end = dataitems.records(objects["RDFF", base])
    if rows[0].kind != 2 or rows[1].kind != (3 if stock.game == "wotr" else 4):
        raise ValueError(f"Missing character sheet for {name}")
    return rows[:2], end


def profile(ref):
    # The unrelated SSI giant shares a template, not the island giant's rules.
    name = key(ref)
    # The village hatchling shares the picture, but is not one of the captives.
    if name == "young" and isinstance(ref.get("stats"), dict) and ref["stats"].get("name") == "Ssurran Young":
        return islesrules.PENS_YOUNG
    return islesrules.PROFILES.get(name) if ref["art"].startswith("grey-isles/") else None


def stats(stock, ref):
    """Attacks are counted in half attacks, including a native 3/2 rate."""
    rows, _ = records(stock, ref, stock.objects)
    c, s = (r.data for r in rows)
    rav = stock.game == "wotr"
    a = ravager.creature_field if rav else int
    b = ravager.sheet_field if rav else int
    name = "Dragon" if ref["art"] in zdragon.FIGURES else key(ref).title()
    out = dict(name=name, level=s[b(game.SHEET_LEVELS)], hp=struct.unpack_from("<h", c)[0],
               ac=struct.unpack_from("b", s, b(game.SHEET_BASE_AC))[0],
               thac0=struct.unpack_from("b", c, a(game.CREATURE_THAC0))[0],
               attacks=s[b(game.SHEET_NATURAL_HALVES)] or s[b(game.SHEET_ATTACKS)] or 2,
               dice=s[b(game.SHEET_NATURAL_COUNT)], sides=s[b(game.SHEET_NATURAL_SIDES)],
               bonus=struct.unpack_from("b", s, b(game.SHEET_NATURAL_BONUS))[0],
               xp=struct.unpack_from("<I", s, game.SHEET_XP_VALUE)[0], side=1 if rav else 4)
    at = b(game.SHEET_ABILITIES)
    out["abilities"] = list(s[at:at+6])
    rules = profile(ref)
    if rules:
        out.update(rules.defaults(), abilities=list(rules.abilities))
    edits = ref.get("stats", {})
    if not isinstance(edits, dict) or set(edits) - out.keys():
        raise ValueError("Unknown creature stats")
    out.update(edits)
    name = out["name"].strip()[:15]
    if not name.isprintable() or not name:
        raise ValueError("Give the creature a printable name")
    name.encode("cp437")
    out["name"] = name
    for k, (low, high) in LIMITS.items():
        if type(out[k]) is not int:
            raise ValueError(f"Enter a whole number for {k}")
        out[k] = min(high, max(low, out[k]))
    # STR, DEX, CON, INT, WIS, CHA, as the sheet keeps them; the game's tables run 3 to 25.
    if (not isinstance(out["abilities"], list) or len(out["abilities"]) != 6
            or not all(type(v) is int and 3 <= v <= 25 for v in out["abilities"])):
        raise ValueError("Give six abilities from 3 to 25")
    return out


def apply_profile(c, s, a, b, rules, values):
    """Replace donor defences and class data in both copies of the stats."""
    if a is int:
        struct.pack_into("<H", c, 0x16, rules.sl_kind)
    else:
        c[0x0e:0x10] = bytes((0, rules.wake_resist))
    struct.pack_into("<H", c, game.CREATURE_PSP, rules.psp)
    struct.pack_into("<H", s, 0x0c, rules.psp)
    c[a(0x1b)] = s[b(0x28)] = rules.move
    s[b(game.SHEET_MAGIC_RESISTANCE)] = rules.resistance
    # These are selectors, independent of PSP and class. In particular,
    # do not let a merchant cast from the donor Sage's spell list.
    s[b(0x3e)] = 0
    s[b(0x46)] = rules.psionics if a is int else 0
    if rules == islesrules.WALL_WALKER:
        s[b(0x3d)] = 0  # One square, even on SL's larger Dark Spider sheet.
    s[b(game.SHEET_RACE)] = rules.race
    s[b(0x1a)] = rules.alignment
    for buf, at in ((c, a(game.CREATURE_ABILITIES)), (s, b(game.SHEET_ABILITIES))):
        buf[at:at+6] = bytes(rules.abilities)
    struct.pack_into("<H", s, b(game.SHEET_FLAGS), 8 if rules.profession == 6 else 32)
    for offset, value in ((game.SHEET_CLASSES, rules.profession), (game.SHEET_LEVELS, values["level"]),
                          (game.SHEET_LEVELS_BEFORE, values["level"])):
        at = b(offset)
        s[at:at+3] = bytes((value, 0, 0))
    at = b(game.SHEET_SAVES)
    s[at:at+5] = bytes(rules.saves(values["level"]))
    # A renamed creature keeps its different bite or claw. An explicit
    # change of attack rate instead uses the editor's single damage set.
    if len(rules.strikes) > 1 and values["attacks"] == rules.defaults()["attacks"]:
        s[b(game.SHEET_NATURAL_HALVES)] = 2 * rules.strikes[0][0]
        first = 1 if len(rules.strikes) == 3 else 2
        for slot, (n, dice, sides, bonus) in enumerate(rules.strikes[1:], first):
            for offset, value in ((game.SHEET_NATURAL_HALVES, n*2), (game.SHEET_NATURAL_COUNT, dice),
                                  (game.SHEET_NATURAL_SIDES, sides), (game.SHEET_NATURAL_BONUS, bonus)):
                s[b(offset)+slot] = value
        if rules.armed:
            # One blow by weapon (Terrors of the Desert, Silt Runner, PDF p. 82), the bite on its own set.
            s[b(game.SHEET_ATTACKS)] = 2 * rules.strikes[0][0]


def creature(stock, objects, ref, number, sheets=None):
    rows, end = records(stock, ref, objects)
    c, s = (bytearray(r.data) for r in rows)
    rav = stock.game == "wotr"
    a = ravager.creature_field if rav else int
    b = ravager.sheet_field if rav else int
    values = stats(stock, ref)
    at = a(game.CREATURE_NAME)
    c[at:at+16] = values["name"].encode("cp437").ljust(16, b"\0")
    for offset in game.CREATURE_ITEM_LISTS:
        struct.pack_into("<H", c, offset, 9999 if rav else 0)
    for buf, at in ((c, 0), (s, game.SHEET_MAX_HP), (s, game.SHEET_HP_BASE)):
        struct.pack_into("<h", buf, at, values["hp"])
    c[a(game.CREATURE_SIDE)] = values["side"]
    c[a(game.CREATURE_THAC0)] = values["thac0"] & 255
    c[a(0x1a)] = s[b(game.SHEET_BASE_AC)] = values["ac"] & 255
    s[b(game.SHEET_LEVELS)] = s[b(game.SHEET_LEVELS_BEFORE)] = values["level"]
    struct.pack_into("<I", s, game.SHEET_XP_VALUE, values["xp"])
    s[b(game.SHEET_ATTACKS)] = values["attacks"]
    for offset, k in ((game.SHEET_NATURAL_HALVES, "attacks"), (game.SHEET_NATURAL_COUNT, "dice"),
                      (game.SHEET_NATURAL_SIDES, "sides"), (game.SHEET_NATURAL_BONUS, "bonus")):
        s[b(offset):b(offset)+3] = bytes([values[k] & 255, 0, 0])
    rules = profile(ref)
    if rules:
        apply_profile(c, s, a, b, rules, values)
    for buf, at in ((c, a(game.CREATURE_ABILITIES)), (s, b(game.SHEET_ABILITIES))):
        buf[at:at+6] = bytes(values["abilities"])
    # Both games intern sheets by the signed entity word, independently
    # of the creature number. Reusing the donor lets the last one loaded
    # change all the others' max HP, attacks, saves and defences.
    identity = number
    if rules and sheets is not None:
        identity = sheets.setdefault((rules, tuple(values[k] for k in LIMITS if k != "side"),
                                      tuple(values["abilities"])), number)
    struct.pack_into("<h", s, b(0x10), -identity)
    data = dataitems.chunk([r._replace(data=bytes(buf)) for r, buf in zip(rows, (c, s))], end)
    return dataitems.renumbered(data, number)


@lru_cache(maxsize=4)
def anchors(path, mtime):
    return json.loads(path.read_text(encoding="utf-8"))


def bank(name, rav=False):
    if name == "dragon":
        return zdragon.POINTS
    # New SL poses have their own feet. Wake still uses the original banks.
    shared, own = (anchors(path, path.stat().st_mtime_ns) for path in (ROOT / "anchors.json", ROOT / "sl" / "anchors.json"))
    return shared[name] if name not in own or (rav and (ROOT / "wr" / name / "base.chunk").exists()) else own[name]


# SL shadow and highlight ramp. Clean the old donor colours from hands,
# heads and fallen limbs without changing any runs, poses or anchors.
GREY_SKIN = {16: 208, 60: 50, 63: 217, 69: 17, 129: 17, 130: 23, 132: 21, 139: 24,
             140: 212, 141: 50, 142: 27, 143: 214, 150: 29, 151: 30, 155: 52,
             158: 17, 188: 208, 189: 17, 196: 22, 199: 30, 204: 17}


def no_shadow(data):
    """A picture's frames with their top row listed last. DSCLOG and DSCLOG2 throw a figure's shadow from the
    last row listed (FEET_ROW), down and to the right, as a standing figure's: under one lying down it is a gap,
    and the figure floats. From the top row it falls behind the figure. The games draw each row by its number."""
    data = bytearray(data)
    count, = struct.unpack_from("<H", data, 4)
    for start in struct.unpack_from(f"<{count}I", data, 6):
        start = end = start + 4
        top = None
        while data[end] != 0xFF:
            end += 1
            last = False
            while not last:
                last = data[end + 1] & 0x80
                end += 4 + data[end + 3]
            top = top or end
        if top:
            data[start:end] = data[top:end] + data[start:top]
    return bytes(data)


def picture(name, part, rav):
    data = zdragon.picture(part, rav) if name == "dragon" else chunk(f"*/{name}/{part}.chunk", rav)
    count, = struct.unpack_from("<H", data, 4)
    if count != len(bank(name, rav)[part]):
        raise ValueError(f"Incomplete picture bank for {name}")
    if not rav and name in ("doppelganger", "ruler"):
        return icons.recolour_frames(data, GREY_SKIN)
    return no_shadow(data) if name in LYING else data


def frame_widths(data):
    count, = struct.unpack_from("<H", data, 4)
    return [struct.unpack_from("<H", data, start)[0] for start in struct.unpack_from(f"<{count}I", data, 6)]


def motion(name, rav, change=False):
    """SCMD. Eight compass points, four slots per direction, then death.
    West uses the mirror flag: the engine turns the picture round and leaves the foot point where the step names it.
    Diagonals use the east bank but advance on both axes.
    """
    points = bank(name, rav)
    widths = {part: frame_widths(picture(name, part, rav)) for part in points} if name in PLACED else {}
    slots = [0] * 36
    steps = bytearray()

    def sequence(slot, frames, dx=0, dy=0, waits=()):
        slots[slot] = len(steps) // 8
        # Each facing has eight slots. +1 walks straight, +7 walks
        # diagonally. +5 stays in place.
        walking = slot % 8 in (1, 7)
        for i, (part, frame) in enumerate(frames):
            x, y = points[part][frame]
            if name in PLACED and dx < 0:
                x = widths[part][frame] - x
            flags = (4 if dx < 0 else 0) | (32 if part == "combat" else 0) | (64 if name in PLACED else 0)
            if i == len(frames)-1:
                flags |= 2
            steps.extend(struct.pack("<BBBbbBBB", frame, 7 if walking else waits[i] if i < len(waits) else 0, flags,
                                     dx*4 if walking else 0, dy*4 if walking else 0, x, y, 0))

    for slot, facing, dx, dy in ((0, 1, 0, -1), (8, 2, 1, 0), (16, 0, 0, 1), (24, 2, -1, 0)):
        stance = ("change", facing*4) if change else ("base", facing)
        sequence(slot, [stance], dx)
        walk = [("change", facing*4+i) if change else ("base", 3+facing*4+i) for i in range(4)]
        sequence(slot+1, walk, dx, dy)
        if not change:
            sequence(slot+3, [("combat", facing*3), stance], dx)
            blow = [facing*3+i for i in range(3)]
            if name in BLOWS:
                before, between, after = (11+facing*3+i for i in range(3))
                blow = [before, blow[0], between, *blow[1:], after]
            sequence(slot+4, [*(("combat", frame) for frame in blow), stance], dx, waits=BLOWS.get(name, ()))
            # +5 is a shot, as in the game's own scripts: frames 11-13 for who has a bow, by facing.
            sequence(slot+5, [("combat", 11+facing if len(points["combat"]) > 11 and name not in BLOWS else 9), stance], dx)
        diagonal = [("change", 8+i) if change else ("base", 11+i) for i in range(4)]
        sequence(slot+7, diagonal, 1 if slot < 16 else -1, -1 if slot in (0, 24) else 1)
    if not change:
        sequence(32, [("combat", 10)])
    if name in RESTLESS:
        x, y = points["base"][0]
        slots = [0] * 36  # (one way only, as the games' own sleepers)
        steps = b"".join(struct.pack("<BBBbbBBB", frame, wait, 0, 0, 0, x, y, 0) for frame, wait in RESTLESS[name])
        steps += struct.pack("<BBBbbBBB", 0, 0, 1, 0, 0, x, y, 0)  # (1: back to the first)
    data = struct.pack("<36H", *slots) + steps
    return ravdress.wr_script(data, b"") if rav else data


def build(imports, ref, change=False):
    name = key(ref)
    rav = imports.stock.game == "wotr"
    base_object(imports.stock, name)
    part = "change" if change else "base"
    obj = imports.allocate(f"figure {name} {part}", creature=True)
    pic = imports.figures.setdefault((name, part), obj)
    if pic == obj:
        imports.chunks["BMP ", pic] = picture(name, part, rav)
        imports.chunks["SCMD", pic] = motion(name, rav, change)
        if not change:
            combat = ("CBMP", pic) if rav else ("BMP ", pic+1)
            imports.chunks[combat] = picture(name, "combat", rav)
    x, y = bank(name, rav)[part][0]
    imports.chunks["OJFF", obj] = struct.pack("<Hhh6xHH", 16, x, y, pic, 0 if rav else pic)
    imports.chunks["RDFF", obj] = creature(imports.stock, imports.objects, ref, obj, imports.sheets)
    return obj


def face_number(name):
    """The portrait number a figure or face of ours speaks under, the same on every map; 0 without one."""
    name = "son" if name == "heir" else name
    return FIRST_FACE + FACES.index(name) if name in FACES else 0


def portrait(stock, chunks, name):
    """Put NAME's face in CHUNKS under its number, and return that; 0 without one."""
    number = face_number(name)
    if not number:
        return 0
    name = FACES[number - FIRST_FACE]
    face = chunk(f"sl/{name}/talk.chunk", False)
    if stock.game == "wotr":
        template = next(v for (k, n), v in chunks.items() if k == "PORT")
        border = ravportraits._rows(template)
        width, height = len(border[0]), len(border)
        mapped = (art.decode_frame(chunk(f"*/{name}/talk.chunk", True))[2]
                  if name in EXTRA_FACES + MORE_FACES else mapped_face(face))
        inside = (32, 32) if width == ravportraits.WIDTH else (56, 58)
        for y in range(inside[1]):
            for x in range(inside[0]):
                border[7+y][8+x] = mapped[y*32//inside[1]][x*32//inside[0]]
        face = art.plnr_frames([border])
    chunks["PORT", number] = face
    return number


def mapped_face(face):
    mapping = json.loads((ROOT / "wr" / "talk-map.json").read_text(encoding="ascii"))
    return [[mapping[str(p)] if p else None for p in row] for row in art.decode_frame(face)[2]]


class Catalogue:
    """Use the same object browser as a game folder, without loading any stats."""
    game = "isles"

    def __init__(self, stock):
        self.names, self.objects, self.refs, self.ids = {}, {}, {}, {}
        for name in BASES if stock.game == "wotr" else FIGURES:  # (Wake's others come after its scenery: islesart.catalogue)
            if name not in OUTER_FIGURES and name not in MORE_FIGURES and name not in SILT_FIGURES:
                self.add_figure(stock, name)

    def add_figure(self, stock, name):
        i = len(self.ids) + 1
        self.names[i] = name.title()
        self.ids[name] = i
        self.refs[i] = reference(stock, name)
        self.objects["BMP ", i] = picture(name, "base", stock.game == "wotr")
        x, y = bank(name, stock.game == "wotr")["base"][0]
        self.objects["OJFF", i] = struct.pack("<Hhh6xHH", 16, x, y, i, i)


def lying(ref):
    return isinstance(ref, dict) and ref.get("art") in {"grey-isles/" + name for name in LYING}
