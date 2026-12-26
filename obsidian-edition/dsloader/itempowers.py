"""An item's powers as Dark Sun Recompiled's wide item box lists them (Daaki's ask, 2026-12-26: "if an item increases
saving throws", "if it increases an attribute or has another power like adding the shapeshifting"): rows of a label
and what it does, under the box's own rows.

They are read from the item's own record and its type's, as the game and the helpers read them, so an item the area
editor makes has its rows too, and two items of one name (the sequel's four Rods, its two Ioun Stones) each their own.
The game's box says the plus, the AC, the damage and the charges itself, and the helpers' lines the thief skills.
"""

import re
import struct
from typing import Dict, List, Tuple

from . import game, gearlight, lightart, restrict, robes, spellarrows, tome, worldgear, worldlights

Row = Tuple[str, str]
LABEL, VALUE, ROWS = 14, 96, 6  # (bytes, each with its NUL, and the most rows an item has)
KEY = struct.Struct("<HHHhh")  # an item's type, name, power, charges and plus: what its rows are found by
BLOCK = b"PWR1"  # (after the item rows of widesheet.item_rows: a program that doesn't know it stops before it)
CHARGES = 0x0E
HELPFUL = 5  # (a spell record's first byte, as areacasts reads it: the game puts such a spell on the item's wearer)
SCENERY = 0x60  # (an item type's +08h: a door, a mirror, a crank, whose spell and charges are something else)

# What a spell kept on its wearer does (both games' spell texts, their SPIN chunks): what it adds to saving throws (as
# game.save_modifiers and the sequel's count it), and the rest. A spell not in it is told by its name.
KEPT: Dict[str, Tuple[str, str]] = {
    "bless": ("+1", ""),
    "barkskin": ("+1", ""),
    "protection from cold": ("+3 against cold", "half damage from cold"),
    "protection from lightning": ("+4 against lightning", "half damage from lightning"),
    "resist fire": ("+3 against fire", "half damage from fire"),
    "protection from fire": ("+3 against fire", "half damage from fire"),
    "resist cold": ("+3 against cold", "half damage from cold"),
    "protection from evil": ("+2 against evil foes", "AC 2 better against evil foes"),
    "protection from evil, 10' radius": ("+2 against evil foes", "AC 2 better against evil foes, for friends beside you too"),
    "cloak of bravery": ("+4 against fear", ""),
    "blur": ("+1", "harder to hit"),
    "free action": ("", "Slow, holds and webs don't work"),
    "gaze reflection": ("", "gaze attacks turn back on the attacker"),
    "detect invisibility": ("", "you see invisible foes"),
    "protection from normal missiles": ("", "missiles that aren't magical do no harm"),
    "inertial barrier": ("", "half damage from breath weapons, missiles, acid and gas"),
    "biofeedback": ("", "AC 1 better, and 2 less damage from each attack"),
    "displacement": ("", "AC 2 better"),
    "mind bar": ("", "75% resistance to spells on the mind"),
    "psionic mind bar": ("", "75% resistance to spells on the mind"),
}
# Unseen by the caster, a target saves better: in Shattered Lands from a spell at one target, in the sequel from one of
# short range (ravlog.UNSEEN_RANGE). By whether the game is the sequel.
UNSEEN = {False: "+4 when a foe who can't see you casts at you alone",
          True: "+4 against close spells by foes who can't see you"}
UNSEEN_UNDEAD = {False: "+4 when an undead foe who can't see you casts at you alone",
                 True: "+4 against close spells by undead who can't see you"}
HIDES = {"invisibility": UNSEEN, "invisibility to undead": UNSEEN_UNDEAD, "invisible to undead": UNSEEN_UNDEAD}
# The names the games cut short, whole; and a Roman number (game.title gives "Iii").
WHOLE = {"prot'n from normal missiles": "Protection from Normal Missiles",
         "protection from missiles": "Protection from Normal Missiles",
         "protection from evil 10": "Protection from Evil, 10' Radius",
         "m. globe of invulnerability": "Minor Globe of Invulnerability",
         "m globe of invulnerability": "Minor Globe of Invulnerability"}
NUMERAL = re.compile(r"\b[IVX][ivx]+$")
USED = {"fruit": "Eating it", "potion": "Drinking it"}  # (by widesheet's blurb: any other thing in the pack "Casts" it)
LIGHTS = {gearlight.TORCH: "As far as a torch", gearlight.LANTERN: "As far as a lantern",
          worldlights.COOL_TORCH: "As far as a torch", worldlights.COOL_LANTERN: "As far as a lantern"}
SL_SCORES, RAV_SCORES, RAV_MOVEMENT = 250, 0x140, 0x147  # (the powers from which the six ability scores are; +0Eh how much)
SL_RESTORE, RAV_RESTORE = 249, 0x146  # (the Lemon's and the Psionic Powerstone's)
RAV_BOOKS = {318: "+1 WIS for good", 317: "+1 DEX for good"}  # (ravtransfer.WOTR_TOME_SPELL and WOTR_MANUAL_SPELL, and one)
PROMERE = {802: 3, 803: 2, 804: 2}  # (the sequel's objects: the movement they take, whatever their +0Eh)
BLOODLETTER = 13  # (the sequel's item type, of that sword alone)
METAL_WAND = 30120  # (Shattered Lands' Wand of Metal Detection, whose power the game's scripts are)
# The objects a member learns the spell of, where any other scroll casts it (DSUN.EXE 8B6A3h; the sequel's 999A9h)
TAUGHT = {False: (range(1400, 1500),), True: (range(31000, 31200), range(31400, 31500))}
RAV_FIRE = "+4 against fire"  # (where Shattered Lands' spells give +3: ravlog.PROT_KINDS)
RAV_MONSTERS = range(269, 320)  # (its monsters' powers, on the blades and bows some spells make)
HOOK = 243  # (the sequel's own name of its Grappling hook, whose power is Armor's number, which it never casts)
AC = "AC bonus"  # (the games' box's own line, which it doesn't print for these: the program leaves out a label it has)
UNARMORED = "AC counts", "Only without armor or a helm"  # (bracers of defense and the robes: the helpers' BRACERS_AX)
HAND, CLOAK = 5, 8  # (an item type's slot, +09h, as widesheet's)
WIELDED = HAND, 11, 12  # (... and the quiver's and the missile weapons')


def key(rec: bytes) -> bytes:
    """What the program finds an item's rows by, from its record REC."""
    return KEY.pack(struct.unpack_from("<H", rec, game.ITEM_TYPE)[0], struct.unpack_from("<H", rec, game.ITEM_NAME)[0],
                    game.item_power(rec), struct.unpack_from("b" if game.POWER_BYTES == 1 else "<h", rec, CHARGES)[0],
                    struct.unpack_from("b", rec, game.ITEM_PLUS)[0])


def _score(amount: int) -> str:
    """An ability item's +0Eh: under 10h added, from there the least the score is (its ability routine's)."""
    return f"+{amount}" if amount < 0x10 else f"At least {amount}"


def _joined(plain: int, against: str) -> str:
    """A saving throws' row: PLAIN on every save, and AGAINST ("+3 against fire") on top of it."""
    if not plain or not against:
        return f"+{plain}" if plain else against
    amount, rest = against.split(" ", 1)
    return f"+{plain}, or +{plain + int(amount)} {rest}"


def spell_name(gd, spell: int) -> str:
    name = gd.spell_name(spell)
    return WHOLE.get(name.lower()) or NUMERAL.sub(lambda found: found[0].upper(), name)


def _own(rec: bytes, item_type: int, plus: int, mod) -> Tuple[int, str, List[Row]]:
    """What the mod's own items do by their types: (what they add to every save, to some, the other rows)."""
    from . import ravlog
    ring, cloak = ((game.RING_TYPE, game.CLOAK_TYPE) if mod is int else (ravlog.PROT_RING, ravlog.PROT_CLOAK))
    if plus > 0 and item_type == ring:  # (its save counts with any armor; of two, game.protection takes the better)
        return plus, "", [(AC, f"{plus}, or none with magical armor"), ("With another", "Only the better ring counts")]
    if plus > 0 and item_type == cloak:
        return plus, "", [(AC, str(plus)), ("Not with", "A shield, or armor that is metal or magical")]
    if item_type == mod(game.ROBE_TYPE):
        if plus == robes.ASHEN_PLUS:
            return 0, "+1 against spells", [UNARMORED]
        power = game.item_power(rec)
        if robes.changes(plus, power):
            return 1, "", [UNARMORED, ("Druid", "+1 Shapeshift a day")]
        return (1, "", [UNARMORED, ("Wizard", "+1 spell a day at each level you can cast, 1 to 3")]) if plus >= robes.VEILED_PLUS else (0, "", [])
    if plus > 0 and item_type == mod(game.BRACERS_TYPE):
        return 0, "", [UNARMORED]
    # (the first three are the sequel's own by now in its games: ravlog.layout)
    does = {game.BACK_GIRDLE_TYPE: ("While worn", "No bonus to hit you from behind, and no backstab"),
            game.URNST_GIRDLE_TYPE: ("While worn", f"AC {worldgear.URNST_AC} better against swords"),
            game.MR_AMULET_TYPE: ("While worn", f"+{worldgear.AMULET_PERCENT}% magic resistance"),
            mod(game.SPEED_BOOTS_TYPE): ("In a fight", "Twice the movement, and AC 2 better"),
            mod(game.MOONLIGHT_TYPE): ("At night", "+4 instead of +2, and a second damage die")}.get(item_type)
    return 0, "", [does] if does else []


def rows(gd, rec: bytes, typ: bytes, name: str, blurb: str = "") -> List[Row]:
    """The rows of the item of record REC, its type's record TYP, its name NAME and widesheet's BLURB for it."""
    from . import ravager
    if len(typ) < game.ITEM_TYPE_SIZE or typ[8] & SCENERY == SCENERY:
        return []
    sequel = game.POWER_BYTES > 1
    mod = ravager.mod_type if sequel else int
    item_type, = struct.unpack_from("<H", rec, game.ITEM_TYPE)
    plus, = struct.unpack_from("b", rec, game.ITEM_PLUS)
    name_number, = struct.unpack_from("<H", rec, game.ITEM_NAME)  # (what the helpers know the mod's own by: an area's
    # item may have any words for its name)
    power, charges = game.item_power(rec), rec[CHARGES]
    obj = -struct.unpack_from("<h", rec)[0]
    slot = typ[9]
    weapon = slot in WIELDED and restrict.is_weapon(typ)
    every, some, out = _own(rec, item_type, plus, mod)
    first = RAV_SCORES if sequel else SL_SCORES
    own_name = ravager.mod_name if sequel else int
    arrow = next((a for a in spellarrows.ARROWS if own_name(a.name) == name_number), None)
    held = "While held" if weapon or restrict.is_shield(typ) else "While worn"
    tomes = sequel and slot == 0 and power in RAV_BOOKS or not sequel and (tome.is_book(rec, tome.TOME) or tome.is_book(rec, tome.MANUAL))
    taught = power and not tomes and any(obj in objects for objects in TAUGHT[sequel])
    casts = "Teaches" if taught else USED.get(blurb, "Casts")
    if taught:  # (the mod's spells have the numbers of the scores and Psionic Restore)
        out.append((casts, spell_name(gd, power - 1)))
    elif sequel and obj in PROMERE:
        out.append(("Movement", f"-{PROMERE[obj]}"))
    elif sequel and item_type == BLOODLETTER:
        out.append(("Cursed", "AC 4 worse while held"))
    elif sequel and power == RAV_MOVEMENT:
        out += [("Movement", f"+{charges}")] if charges else []
    elif first <= power < first + len(game.ABILITY_NAMES):
        out += [(game.ABILITY_NAMES[power - first], _score(charges))] if charges else []
    elif power == (RAV_RESTORE if sequel else SL_RESTORE):
        out.append((USED.get(blurb, "Casts"), "Psionic Restore: all psionic strength back"))
    elif tomes:
        out.append(("Reading it", RAV_BOOKS[power] if sequel else
                    RAV_BOOKS[318 if tome.is_book(rec, tome.TOME) else 317]))
    elif arrow:
        out.append(("On a hit", arrow.spell_name))
    elif power and not (sequel and power - 1 in RAV_MONSTERS) and not (sequel and name_number == HOOK):
        spell = spell_name(gd, power - 1)
        helpful = gd.spell_record(power - 1)[:1] == bytes((HELPFUL,))
        if slot == 0:
            out.append((casts, spell))
        elif helpful:
            save, does = KEPT.get(spell.lower(), ("", ""))
            if sequel and "against fire" in save:
                save = RAV_FIRE
            elif spell.lower() in HIDES:
                save = HIDES[spell.lower()][sequel]
            if spell.lower() == "displacement" and slot == CLOAK:  # (the Cloak of Displacement: game.displaced)
                every, does = game.DISPLACED_SAVE, "the first attack in a fight misses, then AC 2 better"
            elif spell.lower() == "free action" and slot == CLOAK:  # (the Cloak of Arachnida: game.arachnida)
                save = f"+{game.ARACHNIDA_SAVE} against paralysis, poison and death magic"
            if save and " " not in save:
                every += int(save)
            else:
                some = save or some
            out.insert(out[:1] == [UNARMORED], (held, f"{spell}: {does}" if does else spell))
        else:
            out.append(("On a hit" if weapon else "Casts", spell))
    if every or some:
        out.insert(1 if out and out[0][0] in (AC, UNARMORED[0]) else 0, ("Saving throws", _joined(every, some)))
    if sequel and name_number == ravager.FINE_BOW_NAME:  # (Shattered Lands' own box says it: DSCLOG's IB_MATERIAL)
        out.insert(0, ("Hit", f"+{game.FINE_TO_HIT}"))
    light = _light(rec, typ, sequel)
    if light:
        out.append(("Light", light))
    if _is(rec, sequel, lightart.DARK_LANTERN):
        out += [("While worn", "Magical darkness around you, by day too"),
                ("In the dark", "All are 4 worse to hit and 4 easier to hit, and can't shoot or backstab")]
    elif _is(rec, sequel, METAL_WAND):
        out.append(("Using it", "Detects metal"))
    return out[:ROWS]


def _is(rec: bytes, sequel: bool, *objects: int) -> bool:
    """Whether the item is one of Shattered Lands' OBJECTS, or in the sequel the Loader's own of one."""
    from . import ravitems
    obj = -struct.unpack_from("<h", rec)[0]
    return ravitems.plain(obj) in map(ravitems.own_object, objects) if sequel else obj in objects


def _light(rec: bytes, typ: bytes, sequel: bool) -> str:
    """How far the item's light reaches where it is worn or wielded (the continual lights', gearlight's), "" for none.
    A torch and a hooded lantern say nothing: that is what they are."""
    from . import ravager
    if _is(rec, sequel, *lightart.CONTINUAL) or struct.unpack_from("<H", rec, game.ITEM_TYPE)[0] == (
            ravager.mod_type(game.MOONLIGHT_TYPE) if sequel else game.MOONLIGHT_TYPE):
        return "Farther than a lantern"
    for slot in (game.WEAPON_HANDS[0], game.MISSILE_SLOT, game.FINGER, gearlight.NECK):
        there = bytearray(rec)
        there[game.ITEM_SLOT] = slot
        found = gearlight.light(bytes(there), typ, sequel)
        if found:
            return LIGHTS[found[0]]
    return ""


def block(found: Dict[bytes, List[Row]]) -> bytes:
    """What goes after the item rows: BLOCK, how many items, then each item's key and its ROWS rows."""
    out = [BLOCK, struct.pack("<H", len(found))]
    for at, lines in sorted(found.items()):
        out.append(at)
        for label, value in (*lines, *[("", "")] * (ROWS - len(lines))):
            out.append(struct.pack(f"{LABEL}s{VALUE}s", label.encode("ascii", "replace")[:LABEL - 1],
                                   value.encode("ascii", "replace")[:VALUE - 1]))
    return b"".join(out)
