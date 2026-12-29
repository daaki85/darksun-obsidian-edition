"""What each creature on the creatures' page (CREATURES.md, doccreatures.py) carries, as a new game with
the mod has it: read from the copies a start of the Loader makes, every switch at its default, so an item
a rule moves from one person to another is with the one who has it now.

People of one name and race are often several objects with packs of their own (thirteen kinds of Guard,
Tyr's Salespersons): a row has what all of them carry, then what only some do. An object that stands on no map
is left out. The people and creatures the area layouts add (areas/sl: the Grey Isles and Draj) have packs of
their own (`Carried.places`), with what they turn out to carry later in the story and what they give."""

import copy
import glob
import json
import os
import re
import shutil
import struct
import tempfile
from collections import Counter, defaultdict
from typing import Callable, Dict, Iterator, List, NamedTuple, Optional, Tuple
from unittest import mock

from . import areaitems, areamade, areanumbers, areapowers, areas, areastory, dataitems, game, gff, itemtables, launch, ravager, ravgear, ravitems

Key = Tuple[str, int]  # (a creature's name and race)
HAND, HEAD, SLOT_AMMO, SLOT_MISSILE = 5, 6, 11, 12  # (item types' slots: an arrow's word at +2 is how many, not a power)
SHEET_KIND = (4, 3)  # (an object's sheet's record: Shattered Lands', the sequel's)
PSIONIC_SCROLL = 99  # (Shattered Lands' item type, each named for its power alone)
LEMON, LEMON_POWER = 31990, "Psionic Restore"  # (the sequel's: its number is in no table of spells)
TIMES = "\u00a0×"  # (a hard space: the number stays on its item's line)
WEAPON, ARMOUR, WORN, OTHER = range(4)  # the order a cell lists them in
ARMOUR_PARTS = {1: "chest", 3: "arms", 10: "legs"}
# the games' shortened names (25 letters at most in Shattered Lands, 15 in the sequel), written out as ITEMS.md does
FULL = {"Cloak/Protectn": "Cloak of Protection", "Ring/Protection": "Ring of Protection", "- Shimmer Armor": "Shimmer Armor",
        "Girdle/Back Def": "Girdle of Back Defense", "Helm/Contempltn": "Helm of Contemplation", "pick": "Pick",
        "Slavepen key": "Slave pen key", "Lantern/Dark": "Lantern of Continual Darkness", "Talisman Venom": "Talisman of Venom",
        "Bow/Accuracy": "Bow of Accuracy", "Twohand Sword": "Two-handed Sword", "Longsword": "Long Sword",
        "Helm of domination": "Helm of Domination", "Circlet of clarity": "Circlet of Clarity",
        "Javelin lightning": "Javelin of Lightning", "Staff paralysis": "Staff of Paralysis", "Arrow": "Arrows",
        "Arrow of binding": "Arrows of Binding", "Arrow of harm": "Arrows of Harm", "StalkerCloak": "Stalker Cloak",
        "Beast club": "Beast Club", "Chatchka": "Chatkcha", "Crystal rod": "Crystal Rod", "Ioun stone": "Ioun Stone",
        "Grappling hook": "Grappling Hook", "Fountain": "Coins"}  # (the sequel names one heap of coins, object 908, so)
FULL.update({"Ring/FireResist": "Ring of Fire Resistance", "Manual/Quicknss": "Manual of Quickness in Action",
             "Cloak/Arachnida": "Cloak of Arachnida", "Cloak/Displacmt": "Cloak of Displacement",
             "Amulet/MagicRes": "Amulet of Magic Resistance"})  # (the layouts' own)
UNNAMED = {("sl", 1505): "Gem"}  # (the Announcer's green one: it has no name entry)
SUITS = ("Brigandine Armor", "Grey's Scale")  # (pieces that share one name, besides the plain armour)
HELMED = "Grey's Scale"  # (its helm has the suit's name too)
SPELLS = ("Scroll", "One-use Scroll", "Spellbook", "Bracelet", "Potion", "Fruit")  # named with their spell
ISLES, DRAJ = "The Grey Isles", "The City of Draj"
TRUE_FORMS = ("figure doppelganger base", "figure ruler base")  # (a mask's own shape, once the story shows it)
# one person the layouts place more than once, with a pack in one of the places alone: where they have nothing
WITHOUT = {(ISLES, "Captain"): "until the party frees the young in his cellar", (ISLES, "House agent"): "in the ruler's court",
           (DRAJ, "Pehtucl"): "in a cell", (DRAJ, "Kurzak"): "in chains", (DRAJ, "Kalkin"): "in a cell"}


class Item(NamedTuple):
    name: str
    group: int  # (WEAPON..OTHER)
    part: Optional[str] = None  # (plain armour's: "chest", "arms", "legs"; its suit is one entry)
    many: int = 1


class Carried:
    """One game's packs: `text` is a creature's cell."""

    def __init__(self, folder: str, sequel: bool, objects: gff.Chunks, types: bytes, names: List[str],
                 spell: Callable[[int, int], str]):
        self.sequel, self.types, self.names, self.spell = sequel, types, names, spell
        self.objects, self.place = objects, ""
        self.packs: Dict[Key, List[List[Item]]] = {}
        self.gifts: Dict[Key, Counter] = {}  # (what they hand the party in the layouts' talk)
        self.figures: Dict[Key, int] = {}  # (the layouts' people: the object each is drawn from)
        raw = {key: found for key, found in _people(objects, sequel)}
        self.materials = self._materials(r for found in raw.values() for _, records in found for r in records)
        stands = _placed(folder)
        with open(os.path.join(folder, areamade.OBJECTS["wotr" if sequel else "sl"]), "rb") as f:
            stock = {n for kind, n in gff.read_gff(f.read()) if kind == "RDFF"}
        for key, found in raw.items():
            met = [records for obj, records in found if obj in stands or obj not in stock]
            self.packs[key] = [[self.item(r) for r in records] for records in met or [r for _, r in found]]

    def _fields(self, record: bytes) -> Tuple[int, str, bytes]:
        """(type number, the game's name or "", the type's record from its material on: the games' alike there)."""
        kind, = struct.unpack_from("<H", record, ravitems.ITEM_TYPE)
        name, = struct.unpack_from("<H", record, ravitems.ITEM_NAME if self.sequel else game.ITEM_NAME)
        size, skip = (ravager.TYPE_SIZE, 4) if self.sequel else (game.ITEM_TYPE_SIZE, 8)
        return kind, self.names[name] if name < len(self.names) else "", self.types[kind * size + skip:(kind + 1) * size]

    def _material(self, kind: int) -> int:
        return (ravitems.wotr_material if self.sequel else ravitems.sl_material)(self.types, kind)

    def _materials(self, records) -> Dict[str, set]:
        """{name: the materials the things of that name are carried in}: one alone isn't worth telling."""
        out: Dict[str, set] = defaultdict(set)
        for record in records:
            kind, name, _ = self._fields(record)
            out[name].add(self._material(kind))
        return out

    def item(self, record: bytes) -> Item:
        kind, raw, typ = self._fields(record)
        slot, dice = typ[1], typ[4]  # (SL's +9 and +0Ch)
        picture = -struct.unpack_from("<h", record)[0]
        plus, = struct.unpack_from("b", record, ravitems.ITEM_PLUS if self.sequel else game.ITEM_PLUS)
        word, = struct.unpack_from("<H", record, 2)
        power = struct.unpack_from("<H", record, ravgear.ITEM_POWER)[0] if self.sequel else record[0x0F]
        material = self._material(kind)
        made_of = f"{game.MATERIALS[material]} " if material in range(len(game.MATERIALS)) else ""
        if slot in (SLOT_AMMO, SLOT_MISSILE) or slot == HAND and dice:
            group = WEAPON
        elif slot == HAND and raw == "Torch" or not slot:
            group = OTHER
        else:
            group = ARMOUR if slot in (HAND, HEAD, *ARMOUR_PARTS) else WORN
        if raw == HELMED and slot == HEAD:
            return Item(f"{raw} helm {plus:+}", ARMOUR)
        if raw == "Bracers/Defns":
            return Item(f"Bracers of Defense (AC {10 - plus})", ARMOUR)
        suit = re.fullmatch(r"(?:(Brgnd|Ring|Scale|Chain)\.? ?)?(?:Chst|Chest|Arm|Leg)? ?Armor", raw)
        if suit and slot in ARMOUR_PARTS:
            kind_of = {"Brgnd": "Brigandine"}.get(suit[1], suit[1])
            return Item(f"{kind_of or made_of.strip()} Armor" + (f" {plus:+}" if plus else ""), ARMOUR, ARMOUR_PARTS[slot])
        name = UNNAMED.get(("wotr" if self.sequel else "sl", picture)) or FULL.get(raw, raw)
        whole = "Warden's Plate" if raw.startswith("Warden's ") else "Moonscale" if raw.startswith("Moonscale ") \
            else name if raw in SUITS else None
        if whole and slot in ARMOUR_PARTS:
            return Item(whole + (f" {plus:+}" if plus else ""), ARMOUR, ARMOUR_PARTS[slot])
        if raw in SPELLS and power:
            return Item(f"{name} ({self.spell(power, picture)})", group)
        if raw in ("Helm", "Shield") or group == WEAPON and len(self.materials[raw]) > 1:
            name = made_of + name
        if kind == PSIONIC_SCROLL and not self.sequel:
            name = f"Psionic scroll ({name})"
        if plus and not name.endswith(f"{plus:+}"):
            name += f" {plus:+}"
        many = word if slot in (SLOT_AMMO, SLOT_MISSILE) and not power and word else 1
        return Item(name, group, many=many)

    def places(self) -> Dict[str, "Carried"]:
        """{place: this game's packs of the people and creatures the shipped layouts put there}."""
        book = areanumbers.read(areanumbers.shipped_file("sl"))
        shared = book[str(areanumbers.SHARED)][areanumbers.ITEM]
        people = {obj: (key, records) for key, found in _people(self.objects, False, layouts=True)
                  for obj, records in found}
        out = {}
        for place in (ISLES, DRAJ):
            there = out[place] = copy.copy(self)
            there.place, there.packs, there.gifts, there.figures = place, {}, {}, {}
        for path in sorted((areas.LAYOUTS / "sl").glob("*.json")):
            layout = json.loads(path.read_text(encoding="utf-8"))
            if str(layout.get("area")) not in book:  # (the numbers' own file)
                continue
            there, numbers = out[DRAJ if path.name.startswith("draj-") else ISLES], book[str(layout["area"])]
            objects, items = numbers[areanumbers.OBJECT], {**shared, **numbers[areanumbers.ITEM]}
            items.update({key: book[str(spec["of"])][areanumbers.ITEM][key]  # (another map's item, given here as well)
                          for key, spec in layout.get("items", {}).items() if "of" in spec})
            found = [(obj, {}) for part, obj in objects.items() if part.partition(" #")[0] in TRUE_FORMS]
            for actor in layout.get("actors", []):
                x, y, what = actor["at"]
                if isinstance(what, dict):
                    what = " ".join(filter(None, (what.get("art"), what.get("stats", {}).get("name"))))
                found.append((objects.get(f"{what} @{x},{y}"), actor))
            for obj, actor in found:
                if obj in people:
                    key, records = people[obj]
                    there.packs.setdefault(key, []).append([self.item(r) for r in records])
                    if key not in there.figures or records and not people[there.figures[key]][1]:
                        there.figures[key] = obj  # (the first with a pack, drawn with what it holds)
                    there.gifts[key] = there.gifts.get(key, Counter()) | self._given(actor, items)
        return out

    def _given(self, actor: dict, items: Dict[str, int]) -> Counter:
        """What ACTOR, a person of a layout, hands the party in talk (ITEMS: the layout's own items' slots)."""
        paid: Dict[str, Counter] = {}  # (by what they take for it: gifts for two different things can both be had)

        def walk(node):
            if isinstance(node, dict):
                refs = node.get("give", [])
                taken = [a["take"] for a in node.get("actions", []) if isinstance(a, dict) and "take" in a]
                paid.setdefault(repr(taken), Counter()).__ior__(
                    Counter(self._named(ref, items) for ref in (refs if isinstance(refs, list) else [refs])))
            for value in node.values() if isinstance(node, dict) else node if isinstance(node, list) else ():
                walk(value)
        walk(actor)
        return sum(paid.values(), Counter())

    def _named(self, ref, items: Dict[str, int]) -> Item:
        """A layout's item REF (an object, one of its own items or a world gift)."""
        if isinstance(ref, dict) and "gift" in ref:
            return self.item(areastory.gift_owner(ref["gift"])[1])
        return self.item(areastory.item(self.objects, areaitems.OBJECT_FIRST + items[ref["item"]]
                                        if isinstance(ref, dict) else ref))

    def text(self, key: Key) -> str:
        """The Carries cell: what everyone of that name and race has, then what only some of them do, then what
        they give."""
        without = WITHOUT.get((self.place, key[0]))
        cell = _packs_text([p for p in self.packs[key] if p or not without])
        if without:
            cell += f"; nothing {without}"
        gifts = self.gifts.get(key)
        return cell + (f"; gives: {', '.join(_listed(gifts))}" if gifts else "")


def _packs_text(packs: List[List[Item]]) -> str:
    """What each of PACKS has, then what only some of them do."""
    counts = []
    for pack in packs:
        count: Counter = Counter()
        for item in pack:
            count[item._replace(many=1)] += item.many
        counts.append(count)
    everyone = counts[0].copy()
    some: Counter = Counter()  # (the most any one of them has past what all do)
    for count in counts[1:]:
        everyone &= count
    for count in counts:
        some |= count - everyone
    parts = [", ".join(_listed(everyone))] if everyone else []
    if some:
        more = {(item._replace(name=f"another {item.name}") if item in everyone else item): n
                for item, n in some.items()}
        parts.append(("some also: " if everyone else "some: ") + ", ".join(_listed(more)))
    return "; ".join(parts) or "nothing"


def _listed(count: Dict[Item, int]) -> List[str]:
    """COUNT's items as a cell names them: weapons, armour (the pieces of a suit together), the rest."""
    suits: Dict[str, List[str]] = defaultdict(list)
    for item, n in count.items():
        if item.part:
            suits[item.name].append(item.part + (f"{TIMES}{n}" if n > 1 else ""))
    order = {part: i for i, part in enumerate(ARMOUR_PARTS.values())}
    out = []
    for item, n in sorted(count.items(), key=lambda c: c[0].group):
        if item.part:
            pieces = suits.pop(item.name, None)
            if pieces:
                out.append(f"{item.name} ({', '.join(sorted(pieces, key=lambda p: order[p.split()[0]]))})")
        else:
            out.append(item.name + (f"{TIMES}{n}" if n > 1 else ""))
    return out


def _people(objects: gff.Chunks, sequel: bool, layouts: bool = False) -> Iterator[Tuple[Key, List[Tuple[int, List[bytes]]]]]:
    """(name and race, [(object, its items' records)]) of every person and creature in OBJECTS: the game's own, or
    those the LAYOUTS add."""
    size, name_at, race_at = (ravager.CREATURE_SIZE, ravager.creature_field(game.CREATURE_NAME),
                              ravager.sheet_field(game.SHEET_RACE)) if sequel else \
        (game.CREATURE_SIZE, game.CREATURE_NAME, game.SHEET_RACE)
    found: Dict[Key, List[Tuple[int, List[bytes]]]] = defaultdict(list)
    for (tag, obj), data in sorted(objects.items()):
        if tag != "RDFF" or (obj >= areaitems.OBJECT_FIRST) != layouts:
            continue
        recs, _ = dataitems.records(data)
        creature = next((r.data for r in recs if r.kind == 2 and len(r.data) == size), None)
        sheet = next((r.data for r in recs if r.kind == SHEET_KIND[sequel]), None)
        if creature is None or sheet is None:
            continue
        name = creature[name_at:name_at + 16].split(b"\0", 1)[0].decode("cp437").strip()
        found[name, sheet[race_at]].append((obj, [r.data for r in recs if r.kind == dataitems.ITEM]))
    yield from found.items()


def _placed(folder: str) -> set:
    """The objects that stand on the maps of the game in FOLDER."""
    out = set()
    for path in glob.glob(os.path.join(glob.escape(folder), "RGN*.GFF")):
        with open(path, "rb") as f:
            for (tag, _), data in gff.read_gff(f.read()).items():
                if tag == "ETAB":
                    whole = len(data) // dataitems.ENTITY.size * dataitems.ENTITY.size
                    out |= {abs(row[-1]) for row in dataitems.ENTITY.iter_unpack(data[:whole])}
    return out


def _copies(names: Tuple[str, ...], make: Callable[[str], Optional[str]]) -> List[gff.Chunks]:
    """Files NAMES of what the start MAKE writes into a folder of its own."""
    with tempfile.TemporaryDirectory() as dos:
        for program in glob.glob(os.path.join(glob.escape(launch.DOS_DIR), "*")):
            if program.upper().endswith((".EXE", ".COM")) and os.path.basename(program).upper() != launch.PATCHED_EXE:
                shutil.copy(program, dos)
        with mock.patch.object(launch, "DOS_DIR", dos):
            problem = make(dos)
        if problem:
            raise RuntimeError(problem)
        out = []
        for name in names:
            with open(os.path.join(dos, name), "rb") as f:
                out.append(gff.read_gff(f.read()))
        return out


def _text(names: List[bytes]) -> List[str]:
    return [n.split(b"\0", 1)[0].decode("cp437").strip() for n in names]


def shattered_lands(folder: str) -> Carried:
    objects, scripts = _copies(("SEGOBJEX.GFF", "GPLDATA.GFF"),
                               lambda dos: launch.prepare_patched_game(folder, dict(launch.SWITCH_DEFAULTS)))
    raw, size = scripts[itemtables.NAMES_CHUNK], itemtables.NAME_SIZE
    names = _text([raw[i:i + size] for i in range(0, len(raw), size)])
    stock = areas.Stock(folder, "sl")
    return Carried(folder, False, objects, scripts[itemtables.TYPES_CHUNK], names,
                   lambda power, _: areapowers.spell_name(stock, power - 1))


def wake(folder: str, sl_folder: str) -> Carried:
    objects, = _copies((ravager.OBJECTS_COPY,),
                       lambda dos: ravager.prepare(folder, dos, dict(launch.SWITCH_DEFAULTS), sl_folder))
    stock = areas.Stock(folder, "wotr", sl_folder)
    types, names = areamade.tables(stock, objects)
    names = list(names)
    for entry, (_, name, _) in ravager.KEY_NAMES.items():  # (the list as the game's copy has it: each key its own name)
        names[entry] = name
    named = {LEMON: LEMON_POWER}
    named.update({book.object: key.rpartition(" ")[0] for key, book in ravgear.BOOKS.items()})
    return Carried(folder, True, objects, types, _text(names),
                   lambda power, picture: named.get(picture) or areapowers.spell_name(stock, power - 1))
