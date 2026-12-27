"""The creatures' table (CREATURES.md): every creature the game defines (its objects' records, RDFF,
with a creature record and a sheet: monsters.RDFF_SIZES), one row a name and race, the default party
left out, each with its figure as the game draws it standing (the object's picture, OJFF +0Ch: its
first frame), whether the cahulaks can tangle it (cahulaks.why_not) and what it carries (doccarried).
`python -m dsloader.doccreatures GAME_FOLDER [WOTR_FOLDER]` writes docs/creatures/*.png (twice their size, the rest
transparent, as docicons' items) and CREATURES.md, from the game's SEGOBJEX.GFF and palette."""

import os
import re
import struct
import sys
from typing import Dict, Iterable, List, NamedTuple, Optional, Tuple

from . import art, cahulaks, doccarried, docicons, game, gff, monsters, sizes

PICTURE = 0x0C          # an object's picture (OJFF +0Ch, as sprites.OJFF_PICTURE)
PARTY = frozenset(("Gerakis", "Cermak", "Cilla", "K'ratchek"))  # (the default party: not foes)
RACES = {**game.RACE_NAMES, 0: "elemental", 9: "undead"}  # (the rest: "monster")
BIG = 64                # (a figure wider than this drawn at its own size, not doubled)
# the creatures that walk under the ground or the silt and come up to fight: drawn with their
# fighting picture (the next number), not the mound or ripple they walk as. Only these: for anyone
# else the next number is another object's picture (Gilal's coffin, an elf on a box)
BURROWERS = frozenset(("Bulette", "Fire Eel", "Silt Horror"))
# where the game's creatures of one name are met (their objects' places in the regions' ETAB, by the
# cluebook's names for the regions), for a name more than one kind of creature has
NOTES = {("Guard", 1): "the towns' and camps' guards", ("Guard", 5): "the slave pens' half-giants",
         ("Guard", 12): "a magera, at the Silt Sea Summoning", ("Slave", 1): "the elven slavers' captives, and others",
         ("Slave", 12): "a magera, in the Wyrm Belly", ("Worker", 12): "a magera, in the Wyrm Belly"}


class Creature(NamedTuple):
    obj: int
    name: str
    race: int


def creatures(chunks) -> List[Creature]:
    """One for each name and race, its lowest object with a picture, sorted people first, then by name."""
    from . import icons
    chunks = {**chunks, **icons.mended_names(chunks)}
    seen: Dict[Tuple[str, int], Creature] = {}
    for (kind, obj), data in sorted(chunks.items()):
        if kind != "RDFF" or len(data) < monsters.RDFF_SHEET + game.SHEET_SIZE:
            continue
        if any(struct.unpack_from("<H", data, at)[0] != size for at, size in monsters.RDFF_SIZES):
            continue
        at = monsters.RDFF_CREATURE + game.CREATURE_NAME
        name = data[at:at + 16].split(b"\0", 1)[0].decode("cp437").strip()
        race = data[monsters.RDFF_SHEET + game.SHEET_RACE]
        if not name or name in PARTY or (name, race) in seen or rows_of(chunks, obj) is None:
            continue
        seen[(name, race)] = Creature(obj, name, race)
    return _sorted(seen.values())


def _sorted(rows: Iterable[Creature]) -> List[Creature]:
    return sorted(rows, key=lambda c: (not is_person(c), c.name.lower(), c.race))


def _first(chunks, number: int) -> Optional[List[List[Optional[int]]]]:
    if ("BMP ", number) not in chunks:
        return None
    try:
        return art.decode_frame(chunks[("BMP ", number)], 0)[2]
    except (ValueError, IndexError, struct.error):
        return None


def _size(rows) -> int:
    return sum(p is not None for row in rows for p in row) if rows else 0


def rows_of(chunks, obj: int, name: str = "") -> Optional[List[List[Optional[int]]]]:
    """Object OBJ's figure as rows of palette numbers: its picture's first frame (standing), or, for
    one of BURROWERS (NAME), its fighting picture's (the next number) where that shows half as much
    again."""
    rec = chunks.get(("OJFF", obj))
    if rec is None or len(rec) < PICTURE + 2:
        return None
    number, = struct.unpack_from("<H", rec, PICTURE)
    walking, fighting = _first(chunks, number), _first(chunks, number + 1)
    if name in BURROWERS and fighting is not None and _size(fighting) * 2 > _size(walking) * 3:
        return fighting
    return walking


def is_person(c: Creature) -> bool:
    return 1 <= c.race <= 8 and not sizes.borrowed(c.name, c.race)


def slug(c: Creature) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", c.name.lower().replace("'", "")).strip("-")
    return f"{base}-{(RACES.get(c.race, 'monster') if not sizes.borrowed(c.name, c.race) else 'monster').replace(' ', '-')}"


def race_name(race: int) -> str:
    return RACES.get(race, "monster")


def size_text(c: Creature) -> str:
    """The size's letter (the intro gives their words), and " ?" for the mod's guess."""
    letter = sizes.size(c.name, c.race)
    unsure = c.race in sizes.UNSURE_RACES if is_person(c) else c.name in sizes.UNSURE
    return f"{letter}{' ?' if unsure else ''}"


def name_text(c: Creature, notes: Dict[Tuple[str, int], str] = NOTES) -> str:
    """The creature's name, and where it is met (NOTES) in brackets after it."""
    note = notes.get((c.name, c.race))
    return f"{c.name} ({note})" if note else c.name


def tangle(c: Creature) -> str:
    why = cahulaks.why_not(c.name, c.race)
    return f"no: {why}" if why else "yes"


INTRO = """# Creatures

*Part of Obsidian Edition's documentation. **Spoilers:** this page names every creature in both games, those met late
in the story too. The mod [needs both games](README.md#requirements).*

Every creature [Shattered Lands](#shattered-lands) and [Wake of the Ravager](#wake-of-the-ravager) define,
each game's in its own tables, with its figure as the game draws it standing, its size, what it carries, and whether
[cahulaks](PLAYER-GUIDE.md#cahulaks) can tangle it (a hit that does damage tangles a man-sized or smaller
creature that fails a save against petrification, and it loses its next turn). The people the party meets
in towns are here too: any of them can be fought. The mod's own people (Shattered Lands' slave pens' and
arena's, and the champions) are on [their own page](PEOPLE.md). Those the mod adds in its two new parts of Shattered
Lands have tables of their own: [the Grey Isles](#the-grey-isles) and [the City of Draj](#the-city-of-draj).

**Size** is AD&D's: T tiny, S small, M man-sized, L large, H huge, G gargantuan. Neither game keeps
one, so the mod gives people theirs by race (a half-giant large, a halfling small) and the rest by name,
from AD&D's and Dark Sun's monster books. A few differ from their book by the mod's own choice (the Xorn and
the Psurlon, man-sized there, are large; so are both mastyrials, smaller there, as the game draws them
taller than a half-giant). A **?** marks the mod's estimate, for the games' own creatures
no book describes. [Creature size](PLAYER-GUIDE.md#size) matters in a fight: a large creature (or
bigger) takes AD&D's large weapon dice, and Hold Person and Charm Person don't hold or charm it (nor, in
Shattered Lands, does Charm Person or Mammal cast on a person). Check the Size column before you try
Hold Person on a big foe.

**Carries** is what each has in a new game with the mod's switches as they come, the mod's own items among them.
A merchant's list is what they sell. Where several people share a name (the Guards, the Templars), the list
starts with what all of them carry. After **some** comes what only one or a few of them do. A number after × is how many,
arrows counted one by one. Two things the list leaves out: [a scroll a defiler may have](FEATURES.md#defilers-scrolls) in a fight, and
the [torches and lanterns](ITEMS.md#carried-lights) some carry at night. The magic items are explained in
[Shattered Lands' items](ITEMS.md) and [the sequel's](ITEMS-RAVAGER.md).

## Shattered Lands

**Alhena** visits the Elven Caravan after the victory. She uses Katura's figure.
Three **Tribesmen** join Ssovan in the salt flats after his vision, using the game's own
Tribesman figure.

Who is too big for the cahulaks is the mod's call: half-giants and anything large or bigger can't be
tangled (nor anyone Enlarged, while the spell lasts), nor anything with nothing a rope could hold, nor
two the mod keeps from being tangled by name (the Sand Howler and the Strine). Names are the game's own,
cut short as the game has them ("Lsr Fire Elem"). A name the game gives more than one kind of creature
says, in brackets, where each is met.
"""


def tables(rows: List[Creature], carried: doccarried.Carried, where: str, folder: str = "",
           notes: Dict[Tuple[str, int], str] = NOTES) -> List[str]:
    """ROWS' two tables, the people's and the monsters' of WHERE, their figures in docs/creatures/FOLDER, their
    names with NOTES."""
    out = []
    for title, people in (("People", True), ("Monsters", False)):
        race = "Race | " if people else ""  # (a monster's race is the figure's name's last word: monster, undead...)
        out += ["", f"### {title} {where}", "", f"| Figure | Creature | {race}Size | Cahulaks can tangle it | Carries |",
                "|---" * (6 if people else 5) + "|"]
        for c in rows:
            if is_person(c) == people:
                cells = [f"![](docs/creatures/{folder}{slug(c)}.png)", name_text(c, notes)] + ([race_name(c.race)] if people else [])
                out.append("| " + " | ".join(cells + [size_text(c), tangle(c), carried.text((c.name, c.race))]) + " |")
    return out


def table(rows: List[Creature], carried: doccarried.Carried) -> str:
    return "\n".join([INTRO.rstrip("\n")] + tables(rows, carried, "in Shattered Lands")) + "\n"


# --- the Grey Isles' and Draj's people and creatures (areas/sl) ---

class Place(NamedTuple):
    folder: str  # (their figures': docs/creatures/FOLDER)
    where: str   # (the tables' headings')
    intro: str


PLACES = {
    doccarried.ISLES: Place("isles/", "of the Grey Isles", """The people and creatures the mod adds on [the Grey Isles](PEOPLE.md#on-the-grey-isles) and on
[the road there](PEOPLE.md#the-grey-isles-road). **Carries** is the most a person has at any point of the story, and
**gives** is what they can hand the party. Some of the people here are doppelgangers in another's shape. In that
shape they carry nothing: what they drop is in the Doppelganger's row or the Ruler's. These foes' levels, hit points
and attacks are in the [Isles' creature ledger](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/reports/grey-isles-stats/README.md)."""),
    doccarried.DRAJ: Place("draj/", "of the City of Draj", """The people and creatures the mod adds in [Draj](PEOPLE.md#the-city-of-draj), after the last battle. **Carries** and
**gives** are as for the Grey Isles."""),
}


ISLES_NOTES = {("Doppelganger", 12): "the lantern is the false patriarch's, the ring the false Dirssa's",
               ("Matriarch", 12): "her double in the maze", ("Old Pilot", 12): "his double in the maze"}


def place_creatures(carried: doccarried.Carried) -> List[Creature]:
    """One for each name and race the layouts of CARRIED's place put there, in the page's order."""
    return _sorted(Creature(obj, name, race) for (name, race), obj in carried.figures.items())


def place_table(place: str, carried: doccarried.Carried) -> str:
    folder, where, intro = PLACES[place]
    return "\n".join([f"## {place}", "", intro] + tables(place_creatures(carried), carried, where, folder,
                                                          ISLES_NOTES if place == doccarried.ISLES else {})) + "\n"


# --- Wake of the Ravager: its creatures (OBJEX.GFF), drawn as the mod draws them ---

RAV_FOLDER = "ravager"  # (their figures: docs/creatures/ravager/*.png)
RAV_PARTY = frozenset(range(32000, 32004))  # (the sequel's own party, Terrannus, Thy-rohk, Gerrakis, Ar'Anda: not foes)
RAV_CREATURE_KIND, RAV_SHEET_KIND = 2, 3  # (an object's records, dataitems: the creature's and its sheet's)
RAV_PALETTE = ("RGN032.GFF", ("PAL ", 50))  # (the sequel's map colours in Tyr, as the figure catalogue draws them: RESOURCE.GFF's PAL 1000 leaves the colours each map sets, 32-95, magenta)
# the creatures the sequel draws in their fights from RESOURCE.GFF's pictures, redrawn there too (ravfigures'
# RESOURCE.GFF chunks: the Tarrasque's halves 11001-11002, whose object's own picture is blank). The halves are
# two map things (the back half, 11001, and the front half with the head and claws, 11002), set side by side by
# the fight and not by the pictures' scripts, so the page shows the front half alone
RAV_FIGHT_DRAWN = {"Tarrasque": 11002}  # (the name, and the picture shown: its fight's front half in RESOURCE.GFF)
# the pictures the redrawing kept as the game has them, judged fit beside Shattered Lands' figures (Garzak's and
# the psurlons', the Bit o'Tarrasque's, the dust devil's, Mordenk's Sword's): "the game's (kept)", not a gap
RAV_KEPT = frozenset((849, 1736, 2395, 3238))
# a picture's script (SCMD, as the game plays it): 36 slots, each the step an animation starts at (FFFFh none),
# then 8-byte steps (byte 0 the frame, byte 2's 20h: from the combat picture, CBMP). Slot 16 stands facing us:
# a redraw that keeps the game's frames and adds its own after them (Ptar's, the giants') points it at its own
RAV_SLOTS, RAV_STEP, RAV_STANDING, RAV_COMBAT = 36, 8, 16, 0x20
RAV_RACES = {**game.RACE_NAMES, 9: "undead", 14: "elemental", 15: "yuan-ti", 16: "illithid"}  # (the rest: "monster")
class RavCreature(NamedTuple):
    obj: int
    name: str
    race: int
    picture: Optional[int]  # (its picture's number as the mod draws it, None for an object with none)


def rav_creatures(chunks, mod=None) -> List[RavCreature]:
    """Wake of the Ravager's creatures in its OBJEX.GFF CHUNKS (an object's records, dataitems, with a
    creature record and a sheet, the game's sizes: ravager.CREATURE_SIZE, GAME_SHEET_SIZE), one for each name
    and race, its lowest object with a picture (in MOD, the chunks as the mod has them), or the lowest
    without; the sequel's party left out; people first, then by name."""
    from . import dataitems, ravager, ravobjects
    chunks = {**chunks, **ravobjects.great_feyr(chunks)}
    mod = mod if mod is not None else chunks
    name_at = ravager.creature_field(game.CREATURE_NAME)
    race_at = ravager.sheet_field(game.SHEET_RACE)
    seen: Dict[Tuple[str, int], RavCreature] = {}
    for (kind, obj), data in sorted(chunks.items()):
        if kind != "RDFF" or obj in RAV_PARTY:
            continue
        try:
            recs, _ = dataitems.records(data)
        except (ValueError, struct.error):
            continue
        creature = [r.data for r in recs if r.kind == RAV_CREATURE_KIND and len(r.data) == ravager.CREATURE_SIZE]
        sheet = [r.data for r in recs if r.kind == RAV_SHEET_KIND and len(r.data) == ravager.GAME_SHEET_SIZE]
        if not creature or not sheet:
            continue
        name = creature[0][name_at:name_at + 16].split(b"\0", 1)[0].decode("cp437").strip()
        race = sheet[0][race_at]
        if not name:
            continue
        rec = mod.get(("OJFF", obj))
        picture = struct.unpack_from("<H", rec, PICTURE)[0] if rec is not None and len(rec) >= PICTURE + 2 else None
        if picture is not None and not _size(rav_standing(mod, picture)):
            picture = None  # (none, or blank: the Tarrasque's, RAV_FIGHT_DRAWN)
        old = seen.get((name, race))
        if old is None or (old.picture is None and picture is not None):
            seen[(name, race)] = RavCreature(obj, name, race, picture)
    return sorted(seen.values(), key=lambda c: (not 1 <= c.race <= 8, c.name.lower(), c.race))


def rav_frame(chunk: bytes, index: int) -> Optional[List[List[Optional[int]]]]:
    """Frame INDEX of a sequel's picture in any of its forms (art's, PLNR, PLAN), None a clear pixel."""
    from . import wotrart
    try:
        offset, = struct.unpack_from("<I", chunk, 6 + 4 * index)
        mark = chunk[offset + 4:offset + 9]
        if mark == art.PLNR:
            rows = wotrart.decode_plnr(chunk, index)
        elif mark == docicons.PLAN:
            rows = docicons.decode_plan(chunk, index)
        else:
            return art.decode_frame(chunk, index)[2]
    except (ValueError, IndexError, struct.error):
        return None
    return [[p or None for p in row] for row in rows]


def rav_standing(chunks, number: int) -> Optional[List[List[Optional[int]]]]:
    """Picture NUMBER's figure standing, facing us, as the game draws it: the frame its script's standing
    animation starts with (RAV_STANDING; from the combat picture where the step says so), or, with no script
    (or none for standing), its first frame."""
    frame, kind = 0, "BMP "
    script = chunks.get(("SCMD", number))
    if script and len(script) >= RAV_SLOTS * 2:
        step = struct.unpack_from("<H", script, RAV_STANDING * 2)[0]
        at = RAV_SLOTS * 2 + RAV_STEP * step
        if step != 0xFFFF and at + RAV_STEP <= len(script):
            frame, kind = script[at], ("CBMP" if script[at + 2] & RAV_COMBAT else "BMP ")
    if (kind, number) not in chunks:
        return None
    return rav_frame(chunks[(kind, number)], frame)


def rav_race_name(race: int) -> str:
    return RAV_RACES.get(race, "monster")


def rav_slugs(rows: List[RavCreature]) -> Dict[int, str]:
    """Each creature's figure's name (by object): its name and race as slug's, and its object's number after
    them for a second of the same ("Guard" of two kinds of monster, "Int. Devourer" and "Int.Devourer")."""
    out: Dict[int, str] = {}
    for c in rows:
        base = re.sub(r"[^a-z0-9]+", "-", c.name.lower().replace("'", "")).strip("-") + "-" + rav_race_name(c.race)
        out[c.obj] = base if base not in out.values() else f"{base}-{c.obj}"
    return out


def rav_size_text(c: RavCreature) -> str:
    """The size's letter by the sequel's table (sizes.RAV_NAMES: people by race, the rest by name, else
    man-sized), and " ?" for the mod's guess (sizes.RAV_UNSURE, a thri-kreen, and any name the table lacks)."""
    from . import sizes
    people = 1 <= c.race <= 8
    if not people and c.name in sizes.RAV_NAMES:
        return sizes.RAV_NAMES[c.name] + (" ?" if c.name in sizes.RAV_UNSURE else "")
    letter = sizes.RACES.get(c.race, "M")
    return letter + (" ?" if (c.race in sizes.UNSURE_RACES if people else True) else "")


def rav_tangle(c: RavCreature) -> str:
    """The cahulaks in the sequel (DSCLOG2's CAH_HIT), as Shattered Lands' cahulaks.why_not: no half-giant, nothing
    shapeless (cahulaks.SHAPELESS and RAV_SHAPELESS: DSCLOG2's UNTANGLED), nothing large or bigger by the sequel's
    table (IS_LARGE), and none kept from being tangled by name (cahulaks.UNTANGLED)."""
    if c.race == 5:
        return "no: too big (a half-giant)"
    if c.name in cahulaks.SHAPELESS or c.name in cahulaks.RAV_SHAPELESS:
        return "no: nothing to tangle"
    if rav_size_text(c)[0] in "LHG":
        return "no: too big"
    if c.name in cahulaks.UNTANGLED:
        return "no: can't be tangled"
    return "yes"


def rav_redrawn(c: RavCreature, chunks, mod, data: Optional[dict] = None) -> bool:
    """C's figure is redrawn: the mod moved its object to a new picture (ravfigures), or draws it standing
    otherwise than the game (CHUNKS, the game's OBJEX.GFF; MOD, the mod's), or it is one of RAV_FIGHT_DRAWN."""
    from . import ravfigures
    if c.name in RAV_FIGHT_DRAWN:
        return True
    if c.picture is None:
        return False
    data = data or ravfigures.load()
    if any(o == c.obj for o, _, _ in data["objects"]):
        return True
    return rav_standing(mod, c.picture) != rav_standing(chunks, c.picture)


RAV_INTRO = """## Wake of the Ravager

**Danya**, Gilad's wife, comes back from hunting on a later visit to the island. Look for
her near the crops after Gilad mentions her. She uses Helmine's figure. **El's spirit** in
the Yuan-ti Tunnels uses the Shadow figure and speaks with El's recorded voice.

**Surrakina's hires** keep their Wake figures when they flee El's Temple.
Fleeing Humans 231 and 232 use warriors 458 and 459 (figures 2419 and 2462,
portraits 99 and 97). Fleeing Dwarf 233 uses warrior 460 (figure 2422,
portrait 86). All three leave without loot or an XP award.

**Feyrs** come out in Tyr's streets at night, one to four together
([day and night](PLAYING-WITH-THE-MOD.md#day-and-night)). They are the mod's: small (S), with the Great
Feyr's figure made smaller, so the cahulaks can tangle them.

Every creature [the sequel](RAVAGER.md) defines (its OBJEX.GFF), each with its figure as the mod draws it
standing and facing you (the pose its animation script stands in, in Tyr's colours): the **Drawn** column
says *redrawn* for the ones [redrawn in Shattered Lands' style](RAVAGER.md#shattered-lands-look-in-the-sequel) (the
Loader puts them in each start), *the game's (kept)* for the few the redrawing looked at and kept as they
are, and *the game's* for the rest. The sequel's own party (Terrannus, Thy'rokh, Gerakis, Ar'Anda) is left
out, and so are the leftovers it defines but never places (no object record, on no map: Jhathar, Jumper, a
halfling Prisoner). A name in two rows is two kinds of creature, each with its own figure, and a
name met in both games is a different creature in each (its own figure and numbers), so it is in each
game's tables. Names are the sequel's own, cut short as it has them ("Grt Air Elem").

**Size** goes by the sequel's own table, as Shattered Lands' does: people by race, the monsters the mod has
looked up by name. A name the table doesn't have is taken as man-sized and marked **?**. The cahulaks in the
sequel spare what Shattered Lands' do: a half-giant or anything large or bigger (nor anyone Enlarged), anything
with nothing a rope could hold (a shadow, a dust devil, an elemental, Mordenkainen's Sword), and the creatures
kept from being tangled by name.
"""


def rav_drawn(c: RavCreature, chunks, mod, data: Optional[dict] = None) -> str:
    """The Drawn column: "redrawn", "the game's (kept)" (RAV_KEPT), "the game's", or "no figure" (no picture to draw)."""
    if c.name in RAV_FIGHT_DRAWN:
        return "redrawn (its fight's figure, the front half of the two the game draws it in; none on the map)"
    if c.picture is None:
        return "no figure"
    if rav_redrawn(c, chunks, mod, data):
        return "redrawn"
    return "the game's (kept)" if c.picture in RAV_KEPT else "the game's"


def rav_table(rows: List[RavCreature], chunks, mod, drawn: frozenset, carried: doccarried.Carried,
              data: Optional[dict] = None) -> str:
    """The sequel's part of CREATURES.md: ROWS, a figure for each object in DRAWN (its PNG written)."""
    out = [RAV_INTRO.rstrip("\n")]
    slugs = rav_slugs(rows)
    for title, people in (("People", True), ("Monsters", False)):
        race = "Race | " if people else ""
        out += ["", f"### {title} in Wake of the Ravager", "",
                f"| Figure | Creature | {race}Size | Cahulaks can tangle it | Drawn | Carries |",
                "|---" * (7 if people else 6) + "|"]
        for c in rows:
            if (1 <= c.race <= 8) != people:
                continue
            figure = f"![](docs/creatures/{RAV_FOLDER}/{slugs[c.obj]}.png)" if c.obj in drawn else "no figure"
            cells = [figure, c.name] + ([rav_race_name(c.race)] if people else [])
            out.append("| " + " | ".join(cells + [rav_size_text(c), rav_tangle(c), rav_drawn(c, chunks, mod, data),
                                                    carried.text((c.name, c.race))]) + " |")
    return "\n".join(out) + "\n"


def rav_mod_chunks(rav_dir: str):
    """The sequel's OBJEX.GFF chunks as the game has them, and as the mod has them (the redrawn figures:
    ravfigures.object_chunks; RESOURCE.GFF's pictures too, for an object whose picture is there)."""
    from . import ravfigures
    with open(os.path.join(rav_dir, "OBJEX.GFF"), "rb") as f:
        chunks = gff.read_gff(f.read())
    mod = dict(chunks)
    mod.update(ravfigures.object_chunks(chunks))
    return chunks, mod


def write_ravager(rav_dir: str, root: str, game_dir: str) -> Tuple[str, int]:
    """docs/creatures/ravager/*.png under ROOT, and the sequel's part of CREATURES.md (returned)."""
    chunks, mod = rav_mod_chunks(rav_dir)
    name, key = RAV_PALETTE
    with open(os.path.join(rav_dir, name), "rb") as f:
        palette = art.palette_colours(gff.read_gff(f.read())[key])
    rows = [c for c in rav_creatures(chunks, mod) if ("OJFF", c.obj) in mod]  # (not the leftovers never placed)
    out_dir = os.path.join(root, "docs", "creatures", RAV_FOLDER)
    os.makedirs(out_dir, exist_ok=True)
    for old in os.listdir(out_dir):
        os.remove(os.path.join(out_dir, old))
    from . import ravfigures
    data = ravfigures.load()
    resource = data["files"].get("RESOURCE.GFF", {})
    slugs, drawn = rav_slugs(rows), set()
    for c in rows:
        if c.name in RAV_FIGHT_DRAWN:
            figure = rav_standing(resource, RAV_FIGHT_DRAWN[c.name])
        else:
            figure = rav_standing(mod, c.picture) if c.picture is not None else None
        if not _size(figure):
            continue
        zoom = 1 if max((len(r) for r in figure), default=0) > BIG else docicons.ZOOM
        with open(os.path.join(out_dir, slugs[c.obj] + ".png"), "wb") as f:
            f.write(docicons.png(figure, palette, zoom))
        drawn.add(c.obj)
    return rav_table(rows, chunks, mod, frozenset(drawn), doccarried.wake(rav_dir, game_dir), data), len(rows)


def draw(rows: List[Creature], chunks, palette, folder: str, clean: bool = False) -> None:
    """ROWS' figures from CHUNKS as FOLDER's PNGs (CLEAN: the ones there before taken out)."""
    os.makedirs(folder, exist_ok=True)
    for old in os.listdir(folder) if clean else ():
        os.remove(os.path.join(folder, old))
    for c in rows:
        figure = rows_of(chunks, c.obj, c.name)
        zoom = 1 if max((len(r) for r in figure), default=0) > BIG else docicons.ZOOM
        with open(os.path.join(folder, slug(c) + ".png"), "wb") as f:
            f.write(docicons.png(figure, palette, zoom))


def write(game_dir: str, root: str, rav_dir: Optional[str] = None) -> int:
    """docs/creatures/*.png and CREATURES.md under ROOT (with RAV_DIR, the sequel's folder, its part too:
    write_ravager); how many creatures."""
    with open(os.path.join(game_dir, "SEGOBJEX.GFF"), "rb") as f:
        chunks = gff.read_gff(f.read())
    with open(os.path.join(game_dir, "GPLDATA.GFF"), "rb") as f:
        palette = art.palette_colours(gff.read_gff(f.read())[("PAL ", 1)])
    rows, folder = creatures(chunks), os.path.join(root, "docs", "creatures")
    draw(rows, chunks, palette, folder)
    carried = doccarried.shattered_lands(game_dir)
    text, count = table(rows, carried), len(rows)
    for place, there in carried.places().items():
        rows = place_creatures(there)
        draw(rows, there.objects, palette, os.path.join(folder, PLACES[place].folder), clean=True)
        text, count = text + "\n" + place_table(place, there), count + len(rows)
    if rav_dir:
        rav_text, rav_count = write_ravager(rav_dir, root, game_dir)
        text, count = text + "\n" + rav_text, count + rav_count
    with open(os.path.join(root, "CREATURES.md"), "w", encoding="utf-8") as f:
        f.write(text)
    return count


if __name__ == "__main__":
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    print(write(sys.argv[1], here, sys.argv[2] if len(sys.argv) > 2 else None), "creatures")
