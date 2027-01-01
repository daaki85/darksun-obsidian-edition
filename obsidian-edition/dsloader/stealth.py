"""Hiding in shadows and moving silently in a fight (RULE_STEALTH): a way to backstab.

The game never rolls hide in shadows, and a backstab needs the thief to stand behind a target
that has turned to face someone else. With the rule on, a thief whose turn comes with no enemy
next to them tries to hide in shadows (the chance halved in daylight: on open ground under
Athas's sun; a Shadowblade even with an enemy beside them), and if they do, to move silently
up to someone. Both succeeding, the thief's next
attack this turn counts as one from behind (DSCLOG's PROBE_STEALTH), and so as a backstab with
a weapon that can backstab; attacking gives them away, and the turn ending ends the hiding.
A turn put off with WAIT isn't over: they stay hidden until it comes round again, unless a foe
attacks or hurts them meanwhile (DiceLog._put_off). There is one try a round, so waiting
gives no second one.
Worn, a cloak adds CLOAK_HIDE to hiding in shadows and boots BOOTS_QUIET to moving silently
(at most MOST), before the light halves it.

The Cloak and Boots of Elvenkind (worldgear.py, worn by thieves and rangers only) do more: the
cloak makes its wearer all but invisible, ELVEN_HIDE_OUT under the open sky and ELVEN_HIDE_IN
under a roof, whatever the light (AD&D's: 95-100% in the wild, 90% among buildings, 95%
underground by torchlight), unless their own chance is better; the boots make them silent,
ELVEN_QUIET (AD&D's 95% in the worst conditions).

Rangers do it too, with AD&D's chances for a ranger (the game gives them no thief skills;
game.ranger_skill_parts), but the other way round for the light: outdoorsmen, they hide with
the full chance under the open sky and half of it indoors (a Stalker, kits.py, the full chance
indoors too). Their attack from behind is no
backstab (DSCLOG's own check keeps that to thieves). Someone with thief levels hides as a thief.

Daylight is the sun on the thief: the day's hours (NIGHT_FROM to NIGHT_UNTIL is night, on the
game's clock as the night tint has it: nighttint.py), under the open sky. With the Options tab's
Day and night off (CLOCK False) every hour is day, as before 2.21. The open sky goes by the region
(the map) the party is in: open desert, rock and the arena are outdoors; the sewers, the caverns
and the other underground or roofed places are not; the roofless slave pens, the Gemfields and the
Serf's trading field (SUN_ONLY: the night tint's open sky) are open to the sun but count as under a
roof for the outdoor kits (GameData.outdoors). A few maps have both: buildings with floors of their
own on open ground. There, it goes by the floor under the thief: the game's map of the region (its
RMAP, one tile number a square) says which, and the tile numbers of those maps' indoor floors are
below. Rangers and the Cloak of Elvenkind go by the sky alone, at any hour (the terrain, not the
light).

Out of a fight, sneaking (sneak_chances) gives the same chances to the slave pens' haystack
(haysneak.py), where a thief may search Merzol's hay unseen by him.
"""

import struct
from typing import Callable, List, Optional, Tuple

from . import game, kits, proficiencies
from .game import GameData

HIDE, MOVE = 4, 3  # thief skill numbers (game.THIEF_SKILLS)
# Regions (RGNxx.GFF) by their maps: open ground, and maps with buildings on open ground (each
# with the tile numbers of its indoor floors); every other map is underground or roofed
OUTDOORS = frozenset((0x02, 0x04, 0x05, 0x07, 0x08, 0x09, 0x0A, 0x0F, 0x12, 0x14, 0x1A, 0x1D, 0x1F,
                      0x21, 0x22, 0x23, 0x2A, 0xFF))
BUILDINGS = {}  # Wake uses the same roof boundaries as nighttint.
INDOOR_TILES = {
    0x03: frozenset((163, 164, 165, 166, 168, 169, 170, 171, 179, 182, 183, 185, 186, 187, 188, 190, 191,
                     192, 193, 194, 195, 198, 199, 200, 201, 202, 204, 205, 206, 207)),
    0x0B: frozenset((66, 70, 71, 72, 73, 74, 75, 76, 78, 79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91,
                     92, 93, 97, 98, 99, 100, 101, 105, 106, 107, 108, 109, 110, 112, 113, 121, 122, 123,
                     125, 139, 140, 162, 168, 189, 190, 191, 192, 193, 194)),
    0x0D: frozenset((13, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 45, 46, 47,
                     48, 54, 55, 57, 58, 60, 61, 62, 63, 64, 65, 66, 67, 69, 76, 77, 78, 79, 81, 87, 143,
                     144, 145, 146, 147)),
}
MAP_PTR = 0x2F4A  # DS: far pointer to the region's map: a tile number a square, MAP_WIDTH to a row
MAP_WIDTH, MAP_HEIGHT = 128, 98
POSITIONS, POSITION_SIZE = 0x669D, 32  # DS: each object's x, y, in 16ths of a square
TSR_STEALTH, TSR_STEALTH_USED = 204, 206  # in DSCLOG's header
STATUS_GONE = (4, 5)  # Dying, Dead: no threat


def square(gd: GameData, combatant: int) -> Tuple[int, int]:
    x, y = struct.unpack("<HH", gd.guest.read(gd.ds * 16 + POSITIONS + combatant * POSITION_SIZE, 4))
    return x >> 4, y >> 4


# The night's hours on the game's clock (nighttint's: its lights and the roofed maps' night table)
NIGHT_FROM, NIGHT_UNTIL = 18, 6
CLOCK = True  # the Options tab's Day and night (the Loader's night_tint): off, every hour is day
SUN_ONLY = frozenset((0x06, 0x26, 0x29))  # (nighttint.OPEN_SKY: open to the sun, not outdoors to the kits)


def hour(gd: GameData) -> int:
    """The game's clock's hour (0-23; 12, midday, with CLOCK off or no clock)."""
    seconds = gd.game_time() if CLOCK else None
    return 12 if seconds is None else game.hour_of(seconds)


def night_hour(h: int) -> bool:
    """Hour H (0-23) is one of the night's (NIGHT_FROM to NIGHT_UNTIL)."""
    return h >= NIGHT_FROM or h < NIGHT_UNTIL


def night(gd: GameData) -> bool:
    """The game's clock is in the night's hours (NIGHT_FROM to NIGHT_UNTIL), with CLOCK on."""
    seconds = gd.game_time() if CLOCK else None
    return seconds is not None and night_hour(game.hour_of(seconds))


LIGHT_OFFSET = 0  # (the light items' object numbers past this: the sequel's 20000, ravlog's; nighttint.carriers)
DROWSY = 10  # at night, out of a fight: moving silently past drowsy guards, picking their pockets (pickpocket.py)


def carried_light(gd: GameData, creature: int) -> Optional[str]:
    """The lit light a party member carries, its name ("torch", "lantern", "Eternal Light coin"), or None: a
    torch held with fuel left, a lantern in its square or at the waist, the coin at the neck (nighttint.carriers), or
    a magic weapon or worn item that shines (Moonlight; "fire weapon", "Fire Ruby": gearlight.py)."""
    from . import gearlight, lightart, lightslot, moonlight, torchfuel
    found = None
    for _, item, _ in gd._worn(creature):
        obj = -struct.unpack_from("<h", item)[0] - LIGHT_OFFSET
        slot = item[game.ITEM_SLOT]
        if obj == lightart.COIN and slot in lightslot.SLOTS[lightart.COIN]:
            return "Eternal Light coin"
        if obj == lightart.LIGHT_LANTERN and slot in lightslot.SLOTS[lightart.LIGHT_LANTERN]:
            return "Continual Light lantern"
        if moonlight.wielded(item, sequel=bool(LIGHT_OFFSET)):
            return "Moonlight"
        if obj == lightart.LANTERN and slot in lightslot.SLOTS[lightart.LANTERN]:
            found = "lantern"
        elif obj == lightart.TORCH and slot in lightslot.SLOTS[lightart.TORCH] and item[torchfuel.CHARGES] \
                and found is None:
            found = "torch"
    if found is None:
        fire = gearlight.shed(gd, creature, sequel=bool(LIGHT_OFFSET))
        found = fire[1] if fire else None
    return found


def sunlit(gd: GameData, combatant: int) -> bool:
    """The sun is on the combatant: day, and under the open sky (daylight, or SUN_ONLY's maps)."""
    return not night(gd) and (gd.region() in SUN_ONLY or daylight(gd, combatant))


def daylight(gd: GameData, combatant: int) -> bool:
    """The thief stands under the open sky: an outdoor map, or open ground on a map with
    buildings (whatever the hour: sunlit adds the clock)."""
    region = gd.region()
    if region in getattr(gd, "area_sky", {}):
        return gd.area_sky[region]
    if region in BUILDINGS:
        x, y = square(gd, combatant)
        if any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in BUILDINGS[region]):
            return False
    if region in OUTDOORS:
        return True
    floors = INDOOR_TILES.get(region)
    if floors is None:
        return False
    x, y = square(gd, combatant)
    if not (0 <= x < MAP_WIDTH and 0 <= y < MAP_HEIGHT):
        return True
    tile = gd.guest.read(game.far_pointer(gd.guest, gd.ds, MAP_PTR) + y * MAP_WIDTH + x, 1)[0]
    return tile not in floors


NO_FOE = 4  # (a creature's side: on no one's in Shattered Lands, the party's own summons in the sequel)


def enemy_beside(gd: GameData, combatant: int) -> Optional[str]:
    """The name of an enemy standing next to the combatant (any of the eight squares around its
    footprint, a big creature's every square counted), if one is: someone up and about on another
    side (not NO_FOE)."""
    me = gd.combatant_creature(combatant)
    if me is None:
        return None
    side = gd.creature(me)[game.CREATURE_SIDE]
    mine = footprint(gd, combatant, me)
    for other, index in gd.combatants().items():
        if other == combatant:
            continue
        rec = gd.creature(index)
        if len(rec) < game.CREATURE_SIZE or rec[game.CREATURE_SIDE] in (side, NO_FOE):
            continue
        if struct.unpack_from("<h", rec, 0)[0] <= 0 or rec[game.CREATURE_STATUS] in STATUS_GONE:
            continue
        if touching(mine, footprint(gd, other, index)):
            return gd.creature_name(index)
    return None


SHEET_FOOTPRINT = 0x3D  # a sheet's byte: the squares a creature covers past its own (FOOTPRINT)


def footprint(gd: GameData, combatant: int, creature: int) -> Tuple[int, int, int, int]:
    """The squares a combatant covers, x0, y0, x1, y1 (inclusive), as the game's distance routine
    (1A0A:2BA5h, through 1A0A:2AB4h) has them: from its square, the sheet's +3Dh & 7 squares to each
    side and +3Dh / 8 squares north (an otyugh, a big beast: more than the one square)."""
    x, y = square(gd, combatant)
    sheet = gd.sheet(creature)
    size = sheet[SHEET_FOOTPRINT] if len(sheet) > SHEET_FOOTPRINT else 0
    side, depth = size & 7, (size >> 3) & 0x1F
    return x - side, y - depth, x + side, y


def touching(a: Tuple[int, int, int, int], b: Tuple[int, int, int, int]) -> bool:
    """Two footprints share a square or touch, diagonals too: the game's distance of 1 or less."""
    return a[0] - 1 <= b[2] and b[0] <= a[2] + 1 and a[1] - 1 <= b[3] and b[1] <= a[3] + 1


def chance(gd: GameData, creature: int, skill: int) -> Optional[int]:
    """A thief's chance before what it wears (turn adds that, and says so), at most MOST (even
    without RULE_THIEF_TABLE: these rolls are the rule's own)."""
    if not gd.class_awake(creature, (game.THIEF,)):  # (a human's thief class asleep: issue #568)
        return None
    skills = gd.thief_skills_now(creature, (skill,), gear=False)
    return min(MOST, skills[0][1]) if skills else None


def ranger_chance(gd: GameData, creature: int, skill: int) -> Optional[int]:
    """A ranger's chance (or a Wilderness Avenger's) before what it wears; None if neither, or with the
    ranger class asleep (a human who has changed class, until the new class's level passes it: issue #568)."""
    if gd.ranger_level(creature) and not gd.class_awake(creature, game.RANGER_CLASSES):
        return None
    return gd.ranger_skill_now(creature, skill, gear=False)


CLOAK_HIDE, BOOTS_QUIET = 10, 10  # worn, a cloak helps hide in shadows and boots move silently
MOST = game.THIEF_MOST  # (AD&D's most for a thief skill)
ELVEN_HIDE_OUT, ELVEN_HIDE_IN, ELVEN_QUIET = 95, 90, 95  # the Cloak and Boots of Elvenkind
# what's worn as a cloak, on the feet and as a belt (an item type's +09h); the plain ones cost
# GEAR_VALUE while they help (the game's Leather Cloak is 20). Magic ones (a plus, or a price above
# PLAIN_MOST: the game's own magic gear) keep theirs; PLAIN_MOST takes in what an earlier version
# priced plain ones at (100)
WORN_CLOAK, WORN_FEET, WORN_BELT, TYPE_WORN = 8, 4, 2, 0x09
GEAR_VALUE, PLAIN_MOST, ITEM_VALUE = 24, 100, 0x06
DEARER = 29  # a fifth more, left as it is: Draj's cloak seller to a party that walked out of the arena (draj-market.json)


def reprice(gd: GameData) -> int:
    """Plain cloaks, boots and belts anywhere in the region (carried, in a container, on the
    ground, in a shop) priced GEAR_VALUE, but Koeatl's Cloak, 100 in the game. How many were changed."""
    from . import itemprices, ring
    it = ring.Items(gd)
    done = set()
    for thing in range(ring.THING_COUNT):
        for index, rec in it.chain(thing):
            if index in done or len(rec) < game.ITEM_SIZE or itemprices.is_koeatls_cloak(rec) \
                    or struct.unpack_from("<H", rec, game.ITEM_TYPE)[0] >= game.GAME_TYPES + 8:
                continue  # (past the game's types and the Loader's: no type record)
            value, = struct.unpack_from("<H", rec, ITEM_VALUE)
            if gd.item_type_record(rec)[TYPE_WORN] in (WORN_CLOAK, WORN_FEET, WORN_BELT) \
                    and rec[game.ITEM_PLUS] == 0 and value <= PLAIN_MOST and value not in (GEAR_VALUE, DEARER):
                gd.guest.write(it.items + index * game.ITEM_SIZE + ITEM_VALUE, struct.pack("<H", GEAR_VALUE))
                done.add(index)
    return len(done)


def worn_bonus(gd: GameData, creature: int, slot: int, bonus: int, name: str) -> Tuple[int, str]:
    """BONUS (and its note) when the character wears something in SLOT, else nothing."""
    if any(item[game.ITEM_SLOT] == slot for _, item, _ in gd._worn(creature)):
        return bonus, f" +{bonus} {name}"
    return 0, ""


def wears(gd: GameData, creature: int, type_: int, slot: int) -> bool:
    return any(item[game.ITEM_SLOT] == slot and struct.unpack_from("<H", item, game.ITEM_TYPE)[0] == type_
               for _, item, _ in gd._worn(creature))


def hide_chance(gd: GameData, creature: int, combatant: int, gear: bool = True,
                beside: Optional[str] = None) -> Optional[Tuple[int, str, bool]]:
    """A thief's or a ranger's chance to hide in shadows where the combatant stands, with a worn cloak's
    bonus if GEAR, the light (sunlit) or the roof (a ranger's), the Cloak of Elvenkind and a Swashbuckler's
    bad luck: (need, why, ranger); None if neither. BESIDE: the enemy next to a Shadowblade (said)."""
    hide = chance(gd, creature, HIDE)
    ranger = hide is None
    if ranger:
        hide = ranger_chance(gd, creature, HIDE)
    if hide is None:
        return None
    elven_cloak = wears(gd, creature, game.ELVEN_CLOAK_TYPE, game.CLOAK_SLOT)
    extra, note = worn_bonus(gd, creature, game.CLOAK_SLOT, CLOAK_HIDE, "cloak") \
        if gear and not elven_cloak else (0, "")
    shown = f"{hide}{note} = {max(hide, min(MOST, hide + extra))}" if extra else f"{hide}"
    hide = max(hide, min(MOST, hide + extra))  # (as gd.gear_skill)
    sky = daylight(gd, combatant)
    # (open to the sun but no wilderness: the pens, where a thief beside the ranger was "halved in daylight")
    indoors = "away from the wilds" if gd.region() in SUN_ONLY else "indoors"
    if ranger and not sky and kits.STALKER in gd.kit_ids(creature):  # (kits.py: not halved indoors)
        need, why = hide, f"{shown}, not halved {indoors} for a Stalker"
    elif ranger:  # at home under the open sky (a Wilderness Avenger too: game.ranger_skill_parts)
        need = hide if sky else hide // 2
        kind = "a ranger" if gd.ranger_level(creature) else "a Wilderness Avenger"
        why = f"{shown}, {kind} under the open sky" if sky else f"{shown}, halved {indoors} for {kind}"
    else:
        sun = sunlit(gd, combatant)
        whole = kits.not_halved_by_sun(gd.kit_ids(creature), gd.own_race(creature))  # (kits.py)
        if sun and whole:
            need, why = hide, f"{shown}, not halved in daylight for {whole}"
        elif sun:
            need, why = hide // 2, f"{shown}, halved in daylight"
        else:
            need = hide
            why = f"{shown}, " + ("in the dark of night" if night(gd) and (sky or gd.region() in SUN_ONLY)
                                  else "out of the sun")
    elven = ELVEN_HIDE_OUT if sky else ELVEN_HIDE_IN
    if sky and creature in getattr(gd, "camouflaged", ()):  # (its check made as the fight began, whatever it hides with: proficiencies.py)
        better = min(MOST, need + proficiencies.HIDE_BONUS)
        if better > need:
            need, why = better, f"{why}; +{proficiencies.HIDE_BONUS} {proficiencies.CAMOUFLAGE}"
    if elven_cloak and elven > need:  # all but invisible, whatever the light
        need, why = elven, f"Cloak of Elvenkind, {'under the open sky' if sky else 'under a roof'}"
    if night(gd):  # a lit light at night gives the hider away, wherever they stand (the user's pick, 2026-12-06)
        light = carried_light(gd, creature)
        if light:
            need, why = need // 2, f"{why}; halved, a lit {light} in the dark"
    if beside:
        why += f"; a Shadowblade, with {beside} beside them"
    if kits.SWASHBUCKLER in gd.kit_ids(creature):  # (its bad luck, rolled each time: kits.bad_luck)
        luck = kits.bad_luck(gd.kit_ids(creature))
        need, why = max(0, need - luck), f"{why}; - {luck}, a Swashbuckler's bad luck"
    return need, why, ranger


def quiet_chance(gd: GameData, creature: int, ranger: bool, gear: bool = True) -> Tuple[int, str]:
    """A thief's (a ranger's, RANGER) chance to move silently, with worn boots if GEAR, the Boots of
    Elvenkind and a Swashbuckler's bad luck: (need, its note: " (33 +10 boots)" or "")."""
    quiet = (ranger_chance if ranger else chance)(gd, creature, MOVE) or 0
    if wears(gd, creature, game.ELVEN_BOOTS_TYPE, game.FOOT):
        boots = " (Boots of Elvenkind)"
        quiet = max(quiet, ELVEN_QUIET)
    else:
        extra, note = worn_bonus(gd, creature, game.FOOT, gd.boots_quiet(creature), "boots") if gear else (0, "")
        boots = f" ({quiet}{note})" if extra else ""
        quiet = max(quiet, min(MOST, quiet + extra))
    if kits.SWASHBUCKLER in gd.kit_ids(creature):
        luck = kits.bad_luck(gd.kit_ids(creature))
        boots, quiet = f"{boots} (- {luck}, a Swashbuckler's bad luck)", max(0, quiet - luck)
    return quiet, boots


def initiative(gd: GameData, combatant: int) -> int:
    """The combatant's initiative this round: -1 once their turn is over (59288h, the sequel's 5D9BDh), and
    1 less, 10 at most, each time they put it off with WAIT (59208h, 5D93Dh)."""
    creature = gd.combatant_creature(combatant)
    return gd.initiative(creature + 1)[creature][0] if creature is not None else -1


def from_behind(gd: GameData, creature: int, ranger: bool) -> str:
    """What a hidden member's next attack is: a ranger's is no backstab, nor a Military Scout's under a roof."""
    stabs = all(kits.backstabs(k, gd.outdoors(creature)) for k in gd.kit_ids(creature))
    return "from behind" if ranger or not stabs else "from behind (a backstab, if the weapon can do one)"


def turn_again(gd: GameData, combatant: int, hidden: bool) -> List[str]:
    """The log's line as a turn put off with WAIT comes round again, for one who tried to hide this round:
    HIDDEN still, or not (the roll failed, they attacked, a foe found them), with no second try."""
    creature = gd.combatant_creature(combatant)
    who = gd.creature_name(creature)
    if not hidden:
        return [f"{who} can't try to hide again this round"]
    return [f"{who} is still hidden: their next attack this turn is "
            + from_behind(gd, creature, chance(gd, creature, HIDE) is None)]


def turn(gd: GameData, combatant: int, roll: Callable[[], int], gear: bool = True) -> Tuple[List[str], bool]:
    """A party member's turn has come in a fight: if a thief or a ranger, the hiding and moving
    silently, with a worn cloak's and boots' bonuses if GEAR.
    (log lines, whether their next attack is from behind)."""
    creature = gd.combatant_creature(combatant)
    if creature is None or creature >= game.PARTY_SIZE:
        return [], False
    if chance(gd, creature, HIDE) is None and ranger_chance(gd, creature, HIDE) is None:
        return [], False
    who = gd.creature_name(creature)
    enemy = enemy_beside(gd, combatant)
    if enemy and kits.SHADOWBLADE not in gd.kit_ids(creature):  # (a Shadowblade hides even so: kits.py)
        return [f"{who} can't hide in shadows: {enemy} is right beside them"], False
    need, why, ranger = hide_chance(gd, creature, combatant, gear, enemy)
    d100 = roll()
    hidden = d100 <= need
    lines = [f"{who} hides in shadows: d100 = {d100}, needs {need} or less ({why}) -> "
             + ("hidden" if hidden else "seen")]
    if not hidden:
        return lines, False
    quiet, boots = quiet_chance(gd, creature, ranger, gear)
    d100 = roll()
    unheard = d100 <= quiet
    behind = from_behind(gd, creature, ranger)
    lines.append(f"  {who} moves silently: d100 = {d100}, needs {quiet}{boots} or less -> "
                 + (f"unheard: their next attack this turn is {behind}" if unheard else "heard"))
    return lines, unheard
