"""Celgor, the defiler of the arena's opening show, a fairer match for the Rampager (Daaki's, 2026-12-14).

In the game the show is hardly a fight: Celgor (the arena's Defiler, object 296: a 9th-level defiler
with 18 hit points and THAC0 18) dies to the Rampager's first claw, whose 20 acid kills him outright,
and he spends his turns stabbing at it with a bone dagger that hits only on a 20 and does half damage
to it. He won 1 show in 13 played. Here he is a gladiator who turned to defiling magic, which is why
the templars throw him to the Rampager:

- a 7th-level fighter dual-classed to a 10th-level defiler (his sheet's classes and levels: a human's
  first class is his current one, the later his old one, counting while its level is below the
  first's), so his spells are cast at the 10th level and he fights with a fighter's THAC0, 14 (the
  creature's own, which the game set from his record as the show began); STR 18 and 3 attacks every
  2 rounds, a 7th-level fighter's; 45 hit points (a fighter's seven d10s and two d4s);
- a human's base AC, 10 (BASE_AC; his record's is -3), and the Ashen Robe (robes.py), worn: AC 1
  better (AC 3 with DEX 25);
- Spirit Armor, Stoneskin, Mirror Image and Blur cast before the fight (SHOW_SPELLS: AC -3, 1d4 + 5
  blows stopped, 1d4 + 3 images, -2 to hit him);
- no dagger, and Erdlu Claw on him for the fight: talons, +1 to hit, 1d6+1, a +1 weapon (full
  damage to the Rampager).

Played: the game's Celgor won 1 of 13 untouched shows, this one 16 of 20 (9 of 20 without Blur).

All of it only in the show: the arena (area 2Ah) with the party's leader on no side (the show's
spectators: in the arena's bouts the party fights on its side, rings.SIDE_NEUTRAL), to a living creature
of object 296 named Defiler; object 296 is also the Defilers of the arena's waves and of the war, and the
game hands a creature's sheet on to the next one, so his sheet is given back as it was once the fight
is over. The game makes the show's fighters afresh as the fight begins (an edit before it is lost), so
this is done as he is first seen in it, before his first turn.

The fight's outcome goes in the game's number RESULT (138; the scripts use 0-136, the Loader 137 and
198-199): WON once the Rampager (object 171) lies dead with Celgor alive, LOST once he is dead, for the
arena's script (script_chunks) to tell after the fight.
"""

import functools
import random
import struct
from typing import Callable, Dict, List, Optional, Set, Tuple

from . import dataitems, game, gpl, itemgate, npcitems, ownsheet, ring, rings, wornpower

AREA = 0x2A  # the arena
OBJECT, RAMPAGER = 296, 171  # the show's Defiler and Rampager (their creatures' objects, negated)
NAME = b"Defiler"
RESULT = 138  # (the game's number: UNDECIDED, WON, LOST)
UNDECIDED, WON, LOST = 0, 1, 2
LOST_GONE = 6  # (LOST, and the pens' defiler taken off their map)
OLD_GONE = 7  # (a game from before the show was the Loader's: the pens' defiler taken off their map)
GONE_FROM = {UNDECIDED: OLD_GONE, LOST: LOST_GONE}  # (RESULT as the pens' master script leaves it: pens_part)
DIED_IN_SHOW = (LOST, LOST_GONE)

DEFILER_CLASS, FIGHTER_CLASS = 18, 9  # (game.CLASS_NAMES' numbers: the sheet's +21h)
CLASSES, LEVELS = bytes((DEFILER_CLASS, FIGHTER_CLASS, 0)), bytes((10, 7, 0))
GAME_LEVEL = 9  # (his record's: a sheet still at it is the game's, or made afresh)
STR, THAC0, HP, ATTACKS = 18, 14, 45, 3  # (attacks a round in halves: 3/2)
DEX = 25  # (the show's Defiler's record: AC -6)
# What the party gets for killing him (the sheet's XP value; Daaki's ask, 2026-12-14): the game's own
# ladder for its people runs 120 (3rd-5th level), 650 (7th-level fighters), 1,400 (the 8th-level
# templar); a fighter-defiler casting at the 10th level is the next step up it.
XP_VALUE = 2000
# His base AC: a human's natural 10 (Daaki's, 2026-12-14), in the show and in the pens alike: with
# DEX 25 (-6) and the Ashen Robe (+1) AC 3, in the pens with Bracers of Defense AC 8 (+2) as well AC 1.
# In the show his spells make up for it (SHOW_SPELLS).
BASE_AC = 10
# What he cast before the show (Daaki's ask, 2026-12-14), on him for the show's fight only, as
# (effect, spell, charges: 1d4 + this, or 0 for none):
# - Spirit Armor (spell 38, effect 56): armour AC 4 from every side, so AC -3 with DEX and the robe,
#   and +3 on saves but paralysis, poison and death;
# - Stoneskin (spell 52, effect 48): 1d4 + 5 blows (one for every two levels at the 10th) stopped whole;
# - Mirror Image (spell 19, Mirror Images, effect 25): 1d4 + 3 images (one for every three levels);
#   each blow that lands strikes an image on a d100 of 75 or less, a miss that takes it (DSCLOG's NS_BLOW);
# - Blur (spell 12, effect 55; Daaki's, 2026-12-14): -2 to hit him, and with the spells as the manual has
#   them +1 on his saves against spells, the rampager's Fear among them (DSCLOG's BLUR_SITE).
SPIRIT_ARMOR, STONESKIN, MIRROR_IMAGE, BLUR = 38, 52, 19, 12
SHOW_SPELLS = ((game.EFFECT_SPIRIT_ARMOR, SPIRIT_ARMOR, None), (game.EFFECT_STONESKIN, STONESKIN, 5),
               (game.MIRROR_EFFECT, MIRROR_IMAGE, 3), (game.BLUR_EFFECT, BLUR, None))

SHEET_STR = 0x1B  # (the sheet's first score)
SEEN = 64  # creature records looked at
BEATEN = (3, 4, 5)  # (game.STATUS_NAMES: Out Cold, Dying, Dead)
CHEST_SLOT = 9  # (champions' CHEST: game.EQUIP_SLOTS)


def _saves() -> Tuple[int, ...]:
    """His five saves (stronger_sheet's doc)."""
    from . import tables
    return tables.class_saves(((tables.PRESERVER, LEVELS[0]), (FIGHTER_CLASS, LEVELS[1])))


def _object(rec: bytes) -> int:
    return -struct.unpack_from("<h", rec, game.CREATURE_OBJECT)[0] if len(rec) >= game.CREATURE_OBJECT + 2 else 0


def _alive(rec: bytes) -> bool:
    """Standing: hit points left, and neither out cold, dying nor dead."""
    return (len(rec) > game.CREATURE_STATUS and struct.unpack_from("<h", rec, 0)[0] > 0
            and rec[game.CREATURE_STATUS] not in BEATEN)


def _whole(rec: bytes) -> bool:
    """A whole creature record: a short read (a live process's memory read in part) tells nothing of who is
    down, so neither fighter is taken as beaten on it (Codex's #936)."""
    return len(rec) >= game.CREATURE_SIZE


def result(gd) -> Optional[int]:
    """RESULT now (None while the numbers have no place in memory)."""
    number = getattr(gd, "number", None)
    return number(RESULT) if number else None


def in_show(gd) -> bool:
    """The arena with the party's leader on no side: the opening show (rings.SIDE_NEUTRAL)."""
    if gd.region() != AREA:
        return False
    leader = gd.creature(0)
    return len(leader) >= game.CREATURE_SIZE and leader[game.CREATURE_SIDE] == rings.SIDE_NEUTRAL


def stronger_sheet(sheet: bytes) -> bytes:
    """His character sheet as the stronger Celgor's (the module's doc): classes, levels, STR, attacks,
    most hit points, his saves, his XP value and his base AC (BASE_AC). The saves as the Player's Handbook has them for a
    human dual-classed past his old class's level, and as the game works out a party member's
    (tables.class_saves): each the better of a 7th-level fighter's and a 10th-level wizard's (the
    defiler a wizard: the game's class groups have no defiler, a class only its people have)."""
    out = bytearray(sheet)
    from .kitpages import KIT_BYTE
    kit = out[KIT_BYTE] & 3
    if kit:  # (his defiler's, npckits.py: with a class before it, the next two bits. The first are the fighter's, and
        # his Arcanist was a Ravager there, issue 2066)
        out[KIT_BYTE] = out[KIT_BYTE] & ~0x0F | kit << 2
    out[game.SHEET_CLASSES:game.SHEET_CLASSES + 3] = CLASSES
    out[game.SHEET_LEVELS:game.SHEET_LEVELS + 3] = LEVELS
    out[SHEET_STR] = STR
    out[game.SHEET_ATTACKS] = ATTACKS
    struct.pack_into("<h", out, game.SHEET_MAX_HP, HP)
    struct.pack_into("<I", out, game.SHEET_XP_VALUE, XP_VALUE)
    out[game.SHEET_SAVES:game.SHEET_SAVES + 5] = bytes(_saves())
    struct.pack_into("b", out, game.SHEET_BASE_AC, BASE_AC)
    return bytes(out)


def robe() -> bytes:
    """His robe: the Ashen Robe (robes.py)."""
    from . import robes
    return robes.item(robes.ASHEN)


class Show:
    """Each pass: Celgor made the stronger one as he is first seen in the show's fight; the fight's
    outcome kept in RESULT; his sheet given back once it is over."""

    def __init__(self):
        self.done: Set[Tuple[int, int]] = set()  # (creature, sheet) made stronger, this fight
        self.dressed: Set[int] = set()  # (creature) dagger taken, robe on
        self.cast: Set[int] = set()  # (creature) Shield and Mirror Image put on, this fight
        self.charges: Optional[List[int]] = None  # (SHOW_SPELLS' charges, rolled once a fight)
        self.sheets: Dict[int, bytes] = {}  # sheet number -> the game's sheet, to give back
        self.lines: List[str] = []  # (what was done, for tests)
        self.fighters: Optional[Tuple[int, int]] = None  # (Celgor's creature, the Rampager's), this show
        self.outcome: Optional[int] = None  # (the show's end, WON or LOST, not written yet: the numbers' table
        # away for a pass; written once it is back, unless the game decided it already: Codex's #892)
        self.figure_ready: Optional[bool] = None  # (the game's SEGOBJEX copy has his pictures: own_figure; None: not looked yet)
        self.request_redraw: Optional[Callable[[], None]] = None  # (the view drawn again: shadows.redraw)
        self.off_asked = False  # (the pens' defiler of a game saved in the pens named to DSCLOG: gone_on_load)

    def reset(self) -> None:
        """A game loaded: forget the fight (its sheet back first, if one is changed)."""
        self.done.clear()
        self.dressed.clear()
        self.cast.clear()
        self.charges = None
        self.sheets.clear()
        self.fighters = None
        self.outcome = None
        self.off_asked = False

    def _give_back(self, gd) -> None:
        if not self.sheets:
            return
        base = game.table_pointer(gd.guest, gd.ds, game.SHEETS_PTR)
        for number, sheet in list(self.sheets.items()):
            gd.guest.write(base + number * game.SHEET_SIZE, sheet)
            del self.sheets[number]
        self.done.clear()
        self.dressed.clear()

    def _find(self, gd) -> Tuple[Optional[int], Optional[bytes], Optional[int]]:
        """(Celgor's creature, his record, the Rampager's creature) among the first SEEN."""
        table = gd.creatures(SEEN)
        size = game.CREATURE_SIZE
        celgor = rec_c = rec_r = None
        for index in range(game.PARTY_SIZE, len(table) // size):
            rec = table[index * size:(index + 1) * size]
            obj = _object(rec)
            if obj == OBJECT and rec[game.CREATURE_NAME:game.CREATURE_NAME + len(NAME) + 1] == NAME + b"\0":
                celgor, rec_c = index, rec
            elif obj == RAMPAGER and _alive(rec):
                rec_r = index
        return celgor, rec_c, rec_r

    def watch(self, gd, tsr_hdr: Optional[int] = None) -> List[str]:
        rename(gd)
        self.gone_on_load(gd, tsr_hdr)
        if self.figure_ready and own_figure(gd) and self.request_redraw is not None:
            self.request_redraw()
        if not gd.in_combat():
            if self.fighters is not None:  # (the fight over: told by his record, which stays in its place)
                rec = gd.creature(self.fighters[0])
                if _whole(rec):  # (a short read: the fighters kept, told at the next whole one)
                    self.outcome = WON if _alive(rec) else LOST  # (told now, while the record is his)
                    self.fighters = None
            if self.outcome is not None and self._result(gd, self.outcome):
                self.outcome = None
            self._give_back(gd)
            return []
        if not in_show(gd):
            return []
        if self.fighters is None:
            celgor, rec, rampager = self._find(gd)
            if celgor is None or rampager is None:
                return []
            self.fighters = (celgor, rampager)
        celgor, rampager = self.fighters
        rec, rec_r = gd.creature(celgor), gd.creature(rampager)
        if not (_whole(rec) and _whole(rec_r)):
            return []  # (a short read: nothing decided on it, the next pass looks again)
        if not _alive(rec):  # (a dead creature's object is 0 at once: he is told by his number)
            self._result(gd, LOST)
            return []
        if not _alive(rec_r):
            self._result(gd, WON)
            return []
        self._strengthen(gd, celgor, rec)
        return []

    @staticmethod
    def _result(gd, value: int) -> bool:
        """VALUE written to RESULT if it is still UNDECIDED; False if the numbers' table isn't there (try again)."""
        numbers = game.numbers_pointer(gd)
        if not numbers:
            return False
        at = numbers + RESULT * 2  # (read and written at the one table: a second look at the pointer could
        now, = struct.unpack("<h", gd.guest.read(at, 2))  # find it away or moved, Codex's review of #893)
        if game.numbers_pointer(gd) != numbers:
            return False  # (the table moved or went as it was read: tried again next pass)
        if now == UNDECIDED:
            gd.guest.write(at, struct.pack("<h", value))
        return True

    def gone_on_load(self, gd, tsr_hdr: Optional[int]) -> bool:
        """A game saved in the slave pens while the pens' defiler was still to go (RESULT UNDECIDED: a game
        from before the show was the Loader's; LOST: Celgor died in it): the pens' master script takes him
        off their map only as the party comes in (pens_part), and a load runs no master script, so he stood
        in his pen as Kalzith (Daaki's, 2026-12-20: gone at the load). In the pens with RESULT so, his thing
        is named to DSCLOG (THING_GONE), which takes it off the map from the main loop by the game's own
        routine, as the script's 5Eh would; once he is gone, RESULT is what the script leaves (OLD_GONE,
        LOST_GONE), and only then: a map not read in yet (no thing of his) is no sign he went. True when
        anything was written."""
        if tsr_hdr is None or gd.region() != PENS:
            return False
        now = result(gd)
        if now not in GONE_FROM:
            self.off_asked = False
            return False
        thing = next((t for t, c in gd.combatants().items() if _object(gd.creature(c)) == KALZITH_OBJECT), None)
        if thing is not None:
            if struct.unpack("<H", gd.guest.read(tsr_hdr + TSR_THING_GONE, 2))[0] == 0:
                gd.guest.write(tsr_hdr + TSR_THING_GONE, struct.pack("<H", thing))
                self.off_asked = True
                return True
            return False
        if not self.off_asked:
            return False
        numbers = game.numbers_pointer(gd)
        if not numbers:
            return False
        gd.guest.write(numbers + RESULT * 2, struct.pack("<h", GONE_FROM[now]))
        self.off_asked = False
        return True

    def _strengthen(self, gd, celgor: int, rec: bytes) -> None:
        number = struct.unpack_from("<H", rec, game.CREATURE_SHEET_INDEX)[0]
        # (both tables found before any write: a null pointer, the game rebuilding a table, is
        # TableGone and the pass is tried again with nothing half done)
        base = game.table_pointer(gd.guest, gd.ds, game.SHEETS_PTR)
        at = base + number * game.SHEET_SIZE
        sheet = gd.guest.read(at, game.SHEET_SIZE)
        creature = game.table_pointer(gd.guest, gd.ds, game.CREATURES_PTR) + celgor * game.CREATURE_SIZE
        if sheet[game.SHEET_LEVELS] == GAME_LEVEL:  # (the game's sheet: made afresh as the fight began)
            self.sheets.setdefault(number, sheet)
            gd.guest.write(at, stronger_sheet(sheet))
            self.lines.append(f"sheet {number}")
        key = (celgor, number)
        if key not in self.done:  # (marked done only once both writes went in: a refused one is tried
            # again next pass; STR first, the hit points last, so a retry never heals damage taken)
            gd.guest.write(creature + game.CREATURE_ABILITIES, bytes((STR,)))
            gd.guest.write(creature, struct.pack("<h", HP))
            self.done.add(key)
            self.lines.append(f"hit points {HP}")
        if rec[game.CREATURE_THAC0] != THAC0:
            gd.guest.write(creature + game.CREATURE_THAC0, bytes((THAC0,)))
        self._effects(gd, celgor)
        if celgor not in self.dressed:
            self._dress(gd, celgor)

    def _effects(self, gd, celgor: int) -> None:
        """Erdlu Claw on him (the combatant: in the show the creature's own number), as foeset.py
        adds it: no timer, in owner order; and once a fight, SHOW_SPELLS (one used up, Stoneskin with
        its last blow or Mirror Images with the last image, stays ended), each one's charges rolled."""
        combatant = next((c for c, i in gd.combatants().items() if i == celgor), None)
        if combatant is None:
            return
        wanted = [(game.CLAW_EFFECT, game.CLAW_SPELL, 0)]
        if celgor not in self.cast:
            if self.charges is None:
                self.charges = [0 if more is None else random.randint(1, 4) + more for _, _, more in SHOW_SPELLS]
            wanted += [(effect, spell, n) for (effect, spell, _), n in zip(SHOW_SPELLS, self.charges)]
        for effect, spell, charges in wanted:
            added = wornpower.put_on(gd, combatant, effect, spell, charges)
            if added is None:
                return
            if added:
                self.lines.append(f"effect {effect}" + (f" ({charges})" if charges else ""))
        self.cast.add(celgor)

    def _dress(self, gd, celgor: int) -> None:
        """His dagger taken (out of every list he has, back to the game's free items) and the robe
        put on; a later pass if the game is busy with its lists."""
        itemgate.hold(gd)
        it = ring.held(gd)
        rec = gd.creature(celgor)
        for offset in game.CREATURE_ITEM_LISTS:
            for index, item in list(it.chain(struct.unpack_from("<h", rec, offset)[0], inside=False)):
                if struct.unpack_from("<H", item, game.ITEM_TYPE)[0] == game.BONE_DAGGER_TYPE:
                    if not ring.unlink(gd, it, index, "Celgor's dagger", empty=True):
                        return
                    self.lines.append("dagger taken")
        if npcitems.add_to(gd, celgor, robe(), CHEST_SLOT):
            self.lines.append("robe on")
            self.dressed.add(celgor)


# ---------------------------------------------------------------------------------------------
# The show's end in the arena's script (GPL 2), told by RESULT
#
# The game's show (script 2 at 2524h, run again and again while its flag 16 is clear): the
# Announcer's lines and the bout (22h, action 14) the first time; each later time, once the fight
# is over (FIGHTING 0), "Gladiators: Step forward, into the arena!" and flag 16, whoever won. Here the
# test at STEP_TEST becomes a jump to a part of ours (with_show) that goes on to those lines only
# once the Loader has told who won (RESULT; at most WAIT runs, for a game without it): if Celgor
# won, the Announcer says so (WIN_LINE), Celgor is put back on the map (SHOW_SPOT, in view below the
# gate: the game takes a living one off it as the fight ends, and a thing far from the party
# doesn't walk), walks up to the party at the gate (BY_PARTY), has a word for them (PARTY_LINE) and
# goes on through it to the pens: taken off the map there, as the game's own Semyon is (the party
# fills the gate, so a walk on ends where it starts); then the party's turn. A Celgor held up on his
# way is taken off after WALK_WAIT runs.

ARENA_SCRIPT = 2
STEP_TEST, STEP_AT, STEP_END = 0x25F0, 0x25FB, 0x263D  # (its test, its lines, their "end if")
FIGHTING = ("var", 0x89, 32)  # (1 in a fight: haysneak.FIGHTING)
WAITED = 139  # (the game's number: runs of the show's end waited, this stage)
WALKING, GONE = 3, 5  # (RESULT's stages after WON; 4 was a walk on through the gate, which the party fills)
WAIT, WALK_WAIT = 2000, 30000  # (runs: the show's end is run again each pass of the game's loop, a few hundred a second)
SHOW_SPOT = (27, 18)  # (tiles) where he comes back on: the foot of the view at the gate (a far thing does not walk)
BY_PARTY = (30, 12)  # (tiles) before the party at the gate (the game's Semyon walks to it, 3Ch to 30, 11, and is taken off there)
MADE_AS = 6  # (25h's fifth number, as semyon.MADE_AS)
REMOVE, WALK, ARRIVED = 0x5E, 0x3C, 0x6F  # (object, region 255: none, ...); (x, y, object); (offset, script, object)
GONE_AT = (255, 20, 20, 1)
SET_FIELD, SIDE, NEUTRAL = 0x40, 74, 4
MODE, MOVED = 75, 8  # (a creature's field, as script 2 sets Semyon's before his walk out: without it 3Ch does nothing)
ANNOUNCER = 119  # the Announcer's portrait
# His own face (celgorart.py, Codex's painting at Daaki's ask, 2026-12-14): a portrait number no chunk of
# the game's GPLDATA.GFF has, nor speakers.py's tables (Kalzith keeps his, kalzith.PORTRAIT)
FACE = 121
PORTRAIT = FACE


def face_chunk() -> bytes:
    """His portrait's PORT chunk (FACE): Codex's painting (celgorart.face)."""
    from . import celgorart, icons
    return icons.encode(celgorart.face())


# ---------------------------------------------------------------------------------------------
# His own figure (Daaki's ask, 2026-12-14; Codex's drawing, celgorart.py)
#
# The show's Defiler is object 296, which the arena's waves and the war's Defilers share, and the
# pens' defiler is Kalzith's object 1000 (kalzith.py): both drawn with the arena Defiler's picture,
# STOCK (STOCK + 1 in a fight), or npcgear.py's of it with a dagger. So the object keeps it and Celgor's map thing is given FIGURE in
# its place as he is seen, only where he is Celgor: in the show (in_show) and on his walk to the party after it
# (RESULT at WON or WALKING),
# and in the pens once he has come back to them (RESULT at GONE). A map thing names its picture at
# +18h and the picture cache's slot holding it at +0Fh (FFFFh: none yet); with the slot let go the
# game loads FIGURE as it next draws him, and in a fight FIGURE + 1, as for any picture.

STOCK = 2123  # (the arena Defiler's walking picture in SEGOBJEX.GFF; 2124 his fighting one)
FIGURE = 3150  # (his walking picture, FIGURE + 1 his fighting one: numbers the game's SEGOBJEX.GFF lacks)
THING_SLOT, THING_PICTURE, THING_OBJECT = 0x0F, 0x18, 0x1A  # (npclights.SL_THING)
THINGS, THING_SIZE = 0x6694, 32  # (DS: the map things)
NO_SLOT = 0xFFFF


def figure_chunks(chunks) -> Dict[Tuple[str, int], bytes]:
    """For the Loader's SEGOBJEX copy: his two pictures (FIGURE, FIGURE + 1), or none where this
    copy of the game has either number."""
    keys = (("BMP ", FIGURE), ("BMP ", FIGURE + 1))
    if any(k in chunks for k in keys):
        return {}
    walk, fight = _pictures()
    return {keys[0]: walk, keys[1]: fight, **_placeable(chunks)}


def _placeable(chunks) -> Dict[Tuple[str, int], bytes]:
    """Celgor as an object a new area can place (the area editor): the show's Defiler under his name, with his
    own picture. Nothing in the game's own areas uses it. {} where the Defiler or the number isn't free."""
    placed, record = chunks.get(("OJFF", OBJECT)), chunks.get(("RDFF", OBJECT))
    if not placed or not record or any((kind, FIGURE) in chunks for kind in ("OJFF", "RDFF")):
        return {}
    records, end = dataitems.records(record)
    data = bytearray(records[0].data)
    data[game.CREATURE_NAME:game.CREATURE_NAME + 16] = b"Celgor".ljust(16, b"\0")
    records[0] = records[0]._replace(data=bytes(data))
    placed = bytearray(placed)
    struct.pack_into("<H", placed, 12, FIGURE)
    return {("OJFF", FIGURE): bytes(placed),
            ("RDFF", FIGURE): dataitems.renumbered(dataitems.chunk(records, end), FIGURE)}


@functools.lru_cache(maxsize=1)
def _pictures() -> Tuple[bytes, bytes]:
    """His walking and fighting pictures, encoded once."""
    from . import celgorart, sprites
    return sprites.encode_frames(celgorart.walk()), sprites.encode_frames(celgorart.fight())


def figure_in(data: bytes) -> bool:
    """Whether the Loader's SEGOBJEX copy (DATA) holds his two pictures, his own (figure_chunks'), at FIGURE
    and FIGURE + 1: not another mod's at a number its copy of the game had taken (figure_chunks then adds
    none, and a picture there is that game's, #862). On Dark Sun Recompiled the walking one has the frames of
    a figure that moves while it stands after his own (idle.py)."""
    from . import gff, idle
    places = gff.index_places(data, "BMP ")
    for number, own in zip((FIGURE, FIGURE + 1), _pictures()):
        if number not in places:
            return False
        _, offset, length = places[number]
        if not idle.grown_from(data[offset:offset + length], own):
            return False
    return True


def _figure_object(gd) -> Optional[int]:
    """The object whose map thing is Celgor here and now, or None."""
    region = gd.region()
    if region == AREA and (result(gd) in (WON, WALKING) or in_show(gd)):  # (his walk to the party: the
        return OBJECT  # party's leader may be on its side again by then)
    if region == PENS and result(gd) == GONE:
        return KALZITH_OBJECT
    return None


def own_figure(gd) -> bool:
    """Celgor's map thing given his own picture (the section's doc); True when one was changed (the
    view to be drawn again)."""
    obj = _figure_object(gd)
    if obj is None:
        return False
    from . import npcgear
    base = gd.ds * 16 + THINGS
    table = gd.guest.read(base, game.MAP_THING_COUNT * THING_SIZE)
    drawn = npcgear.pictures_of(STOCK)  # (with his dagger in hand, where the Loader drew one)
    changed = False
    for thing in range(game.PARTY_SIZE, game.MAP_THING_COUNT):
        at = thing * THING_SIZE
        picture, number = struct.unpack_from("<Hh", table, at + THING_PICTURE)
        if picture in drawn and number == obj:
            gd.guest.write(base + at + THING_SLOT, struct.pack("<H", NO_SLOT))
            gd.guest.write(base + at + THING_PICTURE, struct.pack("<H", FIGURE))
            changed = True
    return changed
WIN_LINE = ("The rampager falls! The defiler Celgor lives to burn another day. Guards, take him "
            "back to his pen!")
PARTY_LINE = ("Somehow I'm still breathing. The templars may not be happy about that... if you "
              "survive, too, maybe we'll run into each other again in the pens.")  # (Daaki's words)


def _number(n: int) -> tuple:
    return ("var", 0x87, n)


def _set(n: int, value: int) -> tuple:
    return (0x16, ("n", value), ("var", 7, n))


def _test(*parts) -> tuple:
    """PARTS (each a test) joined by "and", or by a word between them ("or")."""
    out: list = []
    for part in parts:
        if isinstance(part, str):
            out.append(part)
            continue
        if out and out[-1] not in ("and", "or"):
            out.append("and")
        out += ["("] + part + [")"]
    return ("expr", out)


def _eq(n: int, value: int) -> list:
    return [_number(n), "==", ("n", value)]


def with_show(script: bytes, field_types: bytes = b"") -> bytes:
    """The arena's script with the show's end told by RESULT (above). Unchanged if the test at
    STEP_TEST isn't the game's."""
    from .kalzith import _Script, CLEAR, MORE
    from .champions import _put
    from . import pensasks
    try:
        ops = gpl.decode(script, field_types)
    except gpl.ScriptError:
        return script
    test = next((o for o in ops if o.at == STEP_TEST), None)
    lines = [o for o in ops if STEP_AT <= o.at < STEP_END]
    if test is None or test.code != 0x18 or test.args != [("expr", ["(", FIGHTING, "==", ("n", 0), ")"])]:
        return script
    if not lines or lines[0].code != 0x54:
        return script
    s = _Script()
    s.label("show")

    def won():
        s.op(*_set(WAITED, 0))
        s.op(0x25, ("n", -OBJECT), ("n", 1), ("n", SHOW_SPOT[0]), ("n", SHOW_SPOT[1]), ("n", MADE_AS), ("n", 0))
        s.op(SET_FIELD, ("field", OBJECT, [SIDE]), ("n", NEUTRAL))
        s.op(0x54, ("n", ANNOUNCER))
        s.say(WIN_LINE)
        s.op(0x4F, ("n", 115), MORE)
        s.op(0x4F, ("n", 115), CLEAR)
        s.op(SET_FIELD, ("field", OBJECT, [MODE]), ("n", MOVED))
        s.op(WALK, ("n", BY_PARTY[0]), ("n", BY_PARTY[1]), ("n", -OBJECT))
        s.op(ARRIVED, ("label", "by party"), ("n", ARENA_SCRIPT), ("n", -OBJECT))
        s.op(*_set(RESULT, WALKING))

    def after_fight():
        s.when(_test(_eq(RESULT, UNDECIDED)), lambda: s.op(0x06, _number(WAITED)))
        s.when(_test(_eq(RESULT, WON)), won)
        s.when(_test(_eq(RESULT, WALKING)), lambda: s.op(0x06, _number(WAITED)))
        s.when(_test(_eq(RESULT, WALKING), [_number(WAITED), ">", ("n", WALK_WAIT)]),
               lambda: (s.op(ARRIVED, ("n", 0), ("n", 0), ("n", -OBJECT)),  # (his 6Fh taken back: as script 14's)
                        s.op(REMOVE, ("n", -OBJECT), *(("n", v) for v in GONE_AT)), s.op(*_set(RESULT, GONE))))
        s.when(_test(_eq(RESULT, LOST), "or", _eq(RESULT, GONE), "or",
                     ["("] + _eq(RESULT, UNDECIDED) + [")", "and", "(", _number(WAITED), ">", ("n", WAIT), ")"]),
               lambda: [s.op(o.code, *o.args) for o in lines])

    s.when(_test([FIGHTING, "==", ("n", 0)]), after_fight)
    s.op(0x15)
    s.label("by party")  # (run as he gets there: 6Fh)
    s.when(_test(_eq(RESULT, WALKING)), lambda: (
        s.op(0x54, ("n", PORTRAIT)), s.say(PARTY_LINE), s.op(0x4F, ("n", 115), MORE), s.op(0x4F, ("n", 115), CLEAR),
        s.op(REMOVE, ("n", -OBJECT), *(("n", v) for v in GONE_AT)), s.op(*_set(RESULT, GONE))))
    s.op(0x31)
    added = s.bytes(base=len(script), end=False)
    out = bytearray(script) + added
    _put(out, STEP_TEST, STEP_AT - STEP_TEST, (0x64, [("n", s.at["show"])]))
    return bytes(out) if len(out) <= pensasks.LONGEST else script


def script_chunks(chunks, field_types: bytes, out) -> Dict[Tuple[str, int], bytes]:
    """For the Loader's copy of GPLDATA: the arena's script with the show's end, and the pens'
    master script with the defiler gone if Celgor died (on OUT's changes)."""
    from . import kalzith
    new: Dict[Tuple[str, int], bytes] = {}
    for key, change in ((("GPL ", ARENA_SCRIPT), with_show), (("MAS ", kalzith.MASTER), with_pens)):
        if key in chunks:
            was = out.get(key, chunks[key])
            changed = change(was, field_types)
            if changed != was:
                new[key] = changed
    return new



# ---------------------------------------------------------------------------------------------
# The slave pens: Celgor in Kalzith's place (Daaki's, 2026-12-14)
#
# Kalzith (kalzith.py) is the pens' defiler in every game the Loader made, put there by the pens'
# entity table the first time the party comes. Once Celgor has won the show (RESULT GONE) that
# defiler is Celgor: the Loader names the creature so in the pens (rename), and his talk tells his
# own story (kalzith.conversation). Once Celgor has died in it (LOST), the pens' master script
# takes him off their map as the party first comes (with_pens: no defiler, no scroll shop), and
# RESULT becomes LOST_GONE. A game from before (RESULT 0, its show the game's own) has no defiler in the
# pens either: he is taken off their map as the party comes, and RESULT becomes OLD_GONE (Daaki's, 2026-12-15:
# no Kalzith anywhere).

PENS = 0x29
KALZITH_OBJECT = 1000  # (kalzith.OBJECT)
TSR_THING_GONE = 196  # DSCLOG's THING_GONE: a thing to be taken off the map (Show.gone_on_load)


# The pens' other prisoners as the game has them (the Trustee, Gilal, Mirlon, Dinos and Scar's three henchmen: one
# sheet for them all, its word SLAVES): 3rd-level gladiators. Until 2026-12-27 the pens' defiler had that sheet
# too, so they were defilers of the 5th level with Kalzith, and as strong as Celgor once he had won.
SLAVES, SLAVES_HP = -78, 16


def slave_sheet(sheet: bytes) -> bytes:
    """SHEET with the game's numbers for those prisoners wherever kalzith's record or stronger_sheet has others."""
    out = bytearray(sheet)
    out[game.SHEET_CLASSES:game.SHEET_CLASSES + 3] = bytes((game.GLADIATOR_CLASS, 0, 0))
    out[game.SHEET_LEVELS:game.SHEET_LEVELS + 3] = bytes((3, 0, 0))
    out[SHEET_STR], out[game.SHEET_ATTACKS] = 13, 2
    struct.pack_into("<h", out, game.SHEET_MAX_HP, SLAVES_HP)
    struct.pack_into("<I", out, game.SHEET_XP_VALUE, 120)
    out[game.SHEET_SAVES:game.SHEET_SAVES + 5] = bytes((13, 15, 14, 16, 16))
    struct.pack_into("b", out, game.SHEET_BASE_AC, 10)
    return bytes(out)


def mend_slaves(gd) -> bool:
    """In a game saved while the pens' defiler had the other prisoners' sheet: theirs as the game has it, and none
    of them with more hit points than it allows. True when anything was written."""
    sheets = game.table_pointer(gd.guest, gd.ds, game.SHEETS_PTR)
    creatures = game.table_pointer(gd.guest, gd.ds, game.CREATURES_PTR)
    table, size = gd.guest.read(sheets, ownsheet.COUNT * game.SHEET_SIZE), game.SHEET_SIZE
    for number in range(ownsheet.FIRST, len(table) // size):
        sheet = table[number * size:(number + 1) * size]
        if ownsheet.word(sheet) != SLAVES or sheet[game.SHEET_CLASSES] != DEFILER_CLASS:
            continue
        for index in ownsheet.users(gd, number):  # (the sheet last: it says the job is still to do)
            if struct.unpack_from("<h", gd.creature(index))[0] > SLAVES_HP:
                gd.guest.write(creatures + index * game.CREATURE_SIZE, struct.pack("<h", SLAVES_HP))
        gd.guest.write(sheets + number * size, slave_sheet(sheet))
        return True
    return False


def rename(gd) -> bool:
    """In the pens: the defiler (object KALZITH_OBJECT) on a sheet of his own (ownsheet.py) and the other
    prisoners' as the game has it. With RESULT at GONE he is Celgor. Named so
    once (the creature named Kalzith), at the arena's strength then: the stronger sheet, full hit points, STR 18,
    THAC0 14 (Daaki's, 2026-12-14); the
    sheet and THAC0 put right on any later pass that finds them otherwise (a save from before).
    True when anything was written now."""
    from . import kalzith
    if gd.region() != PENS:
        return False
    table = gd.creatures(kalzith.CREATURES_SEEN)
    size = game.CREATURE_SIZE
    index = next((i for i in range(game.PARTY_SIZE, len(table) // size)
                  if _object(table[i * size:(i + 1) * size]) == KALZITH_OBJECT
                  and kalzith.named(table[i * size:(i + 1) * size])), None)
    number = ownsheet.give(gd, index, -KALZITH_OBJECT) if index is not None else None
    if index is not None and number is None:
        return False  # (no sheet free: he still has theirs, so nobody is changed till a later pass finds one, #1857)
    wrote = mend_slaves(gd)
    if number is None or result(gd) != GONE:
        return wrote
    # (both tables found before any write: TableGone, the pass tried again)
    creatures = game.table_pointer(gd.guest, gd.ds, game.CREATURES_PTR)
    sheets = game.table_pointer(gd.guest, gd.ds, game.SHEETS_PTR)
    rec = table[index * size:(index + 1) * size]
    creature = creatures + index * size
    at = sheets + number * game.SHEET_SIZE
    sheet = gd.guest.read(at, game.SHEET_SIZE)
    if stronger_sheet(sheet) != sheet:
        gd.guest.write(at, stronger_sheet(sheet))
        wrote = True
    if rec[game.CREATURE_THAC0] != THAC0:
        gd.guest.write(creature + game.CREATURE_THAC0, bytes((THAC0,)))
        wrote = True
    if rec[game.CREATURE_ABILITIES + 1] != DEX:
        gd.guest.write(creature + game.CREATURE_ABILITIES + 1, bytes((DEX,)))
        wrote = True
    if rec[game.CREATURE_NAME:game.CREATURE_NAME + 8] == kalzith.NAME.encode("ascii") + b"\0":
        # (named last: a write refused before it leaves him Kalzith, and all is tried again)
        gd.guest.write(creature + game.CREATURE_ABILITIES, bytes((STR,)))
        gd.guest.write(creature, struct.pack("<h", HP))
        gd.guest.write(creature + game.CREATURE_NAME, kalzith.CELGOR.encode("ascii").ljust(8, b"\0"))
        wrote = True
    return wrote


def pens_part(base: int) -> bytes:
    """For the end of the pens' master script, at offset BASE: the defiler taken off the map once
    Celgor has died in the show (RESULT LOST, then LOST_GONE), or in a game from before the show was
    the Loader's (RESULT UNDECIDED, then OLD_GONE)."""
    from .kalzith import _Script
    s = _Script()
    s.when(_test(_eq(RESULT, LOST)), lambda: (
        s.op(REMOVE, ("n", -KALZITH_OBJECT), *(("n", v) for v in GONE_AT)), s.op(*_set(RESULT, LOST_GONE))))
    s.when(_test(_eq(RESULT, UNDECIDED)), lambda: (
        s.op(REMOVE, ("n", -KALZITH_OBJECT), *(("n", v) for v in GONE_AT)), s.op(*_set(RESULT, OLD_GONE))))
    return s.bytes(base=base, end=False)


def with_pens(master: bytes, field_types: bytes = b"") -> bytes:
    """The pens' master script with pens_part (once), just before its end."""
    from . import kalzith
    ops = gpl.decode(master, field_types)
    if ops[-1].code != kalzith.END:
        raise gpl.ScriptError("the master script doesn't end as expected")
    end = ops[-1].at
    if gpl.encode_op((0x16, [("n", LOST_GONE), ("var", 7, RESULT)])) in master:  # (there already)
        return master
    return master[:end] + pens_part(end) + master[end:]
