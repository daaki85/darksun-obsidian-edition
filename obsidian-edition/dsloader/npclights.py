"""Approved NPC lights, keyed by the region's placement number and stock object."""
import struct
from contextlib import nullcontext
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

from . import arealights, dataitems, game, gff, itemgate, lightart, npcitems, ravitems, ring, rings, torchfuel


class Thing(NamedTuple):
    """One game's map things as the lights read them: where the table is, how long a record of it is, and where
    a record keeps each part. The lights are asked for a game (their `ravager`) and go by its layout alone, not
    by the Loader's names of the moment for the same numbers (targeting.MAP_THINGS, MAP_THING_SIZE and MAP_FEET,
    hover.MAP_PICTURE and the rest, which ravlog.apply_layout swaps): a record's length from the one and its
    offsets from the other could disagree."""
    things: int  # (the table, in the game's data segment)
    size: int  # (a record's length)
    slot: int  # (its picture's slot, a word: FFFFh with none loaded)
    feet: int  # (its x and y on the map, two words)
    rise: int  # (a signed byte)
    width: int
    height: int
    picture: int  # (a word)
    obj: int  # (its object's number, a signed word)


SL_THING = Thing(things=0x6694, size=32, slot=0x0F, feet=0x09, rise=0x0D, width=0x12, height=0x13, picture=0x18,
                 obj=0x1A)
RAV_THING = Thing(things=0x67BB, size=0x25, slot=0x10, feet=0x0A, rise=0x0E, width=0x13, height=0x14, picture=0x19,
                  obj=0x1B)  # (its records 5 bytes longer, each of these a byte on)

# (Original ETAB entry, object) -> (light profile, starting column, starting row).
SL = {
    0x03: {(196, 116): (2, 29, 32), (394, 116): (1, 94, 64)},
    0x04: {(140, 82): (1, 90, 29), (223, 82): (1, 73, 39), (362, 267): (2, 86, 69)},  # (the two on watch by night, arantnight.py)
    0x08: {(470, 94): (1, 16, 84), (509, 94): (2, 18, 92)},
    0x0B: {(105, 113): (2, 59, 23), (384, 197): (1, 51, 90), (390, 115): (1, 56, 92)},
    0x0E: {(52, 251): (2, 63, 5), (165, 251): (2, 124, 25)},
    0x14: {(84, 123): (1, 57, 12), (257, 131): (2, 22, 40), (290, 123): (1, 50, 45)},
    0x1A: {(371, 103): (2, 61, 58), (506, 105): (1, 80, 81), (526, 204): (1, 73, 87)},
    0x1C: {(121, 55): (1, 72, 66), (197, 55): (2, 65, 88)},
    0x1F: {(198, 73): (2, 111, 53), (267, 55): (1, 102, 73)},
    0x23: {(159, 98): (1, 74, 65), (170, 34): (2, 62, 68)},
    0x27: {(297, 100): (1, 46, 64), (399, 100): (2, 121, 82)},
    0x29: {(22, 90): (1, 67, 14),
           (110, 293): (1, 90, 28),
           (115, 321): (1, 84, 29),
           (369, 37): (2, 8, 88)},
}
RAV = {
    0x01: {(187, 105): (2, 66, 9), (214, 103): (2, 80, 10)},
    0x32: {(61, 122): (1, 102, 5),
           (296, 136): (1, 94, 27),
           (566, 133): (2, 101, 60),
           (827, 52): (2, 85, 93)},
    0x33: {(235, 166): (1, 11, 34), (288, 165): (2, 13, 36)},
    0x34: {(55, 519): (1, 118, 6), (544, 505): (2, 50, 59)},
    0x37: {(230, 458): (1, 43, 86), (238, 460): (2, 38, 91)},
    0x39: {(26, 275): (2, 9, 5), (61, 274): (2, 9, 9), (588, 277): (2, 65, 79)},
    0x3B: {(142, 476): (1, 88, 31), (390, 472): (2, 10, 74)},
    0x43: {(206, 206): (1, 45, 27), (796, 200): (2, 35, 87)},
}

# Bands: {object: light profile}. Of the people of such an object in the area (a band the game's scripts
# make, a random encounter's, or a region's own), one in BAND_SHARE carries the light, the first loaded
# first; the rest go dark (Daaki's, 2026-12-09: more people with torches and lanterns at night, where
# Combat and Tactics' moonlight and starlight make them matter). Not in a region where the object has a
# placement above. A friend's light is only drawn; a foe's is a real item dropped at death (give_loot).
SL_BANDS = {
    289: 1,   # Renegade
    199: 1, 201: 1,   # Slave Hunter
    290: 1,   # Wild Mul
    291: 1,   # Silt Runner
    195: 2, 213: 2, 214: 2,   # Drajian Guard
    241: 1,   # Tribesman
    272: 2,   # Elite Guard (Teaquetzl)
    294: 1,   # Village Hero (Teaquetzl)
    93: 1,    # Warrior
    128: 1,   # Slaver Guard (the slavers' camp's second kind)
    83: 1,    # Gladiator (Arant's)
    133: 1,   # Shaman Follower
    79: 2,    # Guard (the troop's, with the Druid of Waters)
    59: 2, 263: 1,   # Guard (the serfs' field)
    55: 2,    # Castle Guard (where none is placed)
    108: 1,   # Guard (Tara's)
    58: 1,    # Tara's Follower
    64: 1,    # Low Warren Thug
}
RAV_BANDS = {
    201: 1, 203: 1, 204: 1, 205: 1, 208: 2, 210: 1, 211: 1, 212: 2, 213: 1,   # Draxan
    137: 1, 138: 2,   # Mercenary
    135: 2,   # Tyrian Soldier
    123: 1,   # Warrior (Tyr)
    459: 1,   # Warrior (the jungle's)
    474: 2, 468: 1,   # Guard
    369: 1,   # Defiler (the Pyramid's)
}
BAND_SHARE = 3

# The arena's opening show (Daaki's, 2026-12-13): the Defiler (Celgor), whom the Rampager kills while the
# party watches from the gate, carries a torch, found on his body beside his Bone Dagger. {(area, object):
# light profile}, only while the party's leader stands on no side (the show's spectators: in the arena's own
# bouts the party fights on its side), as 296 is also the champions' Defiler's and Kalzith's object.
SL_SHOW = {(0x2A, 296): 1}

# ETAB entries and creature slots observed together in native saves and reloads.
# Validate the prepared placements and the creature slots, including unlit twins.
# A scripted reinforcement can have the same object as a slain original.
_CREATURE_ROSTERS = {
    (False, 0x29, 293): {110: 8, 112: 9},
    (False, 0x0e, 251): {21: 5, 52: 6, 54: 7, 72: 8, 165: 11},
    (True, 0x32, 136): {296: 14, 307: 15},
}


def region_homes(ravager, area, game_dir):
    """Use the ETAB the game opens, including any actors added to the prepared copy."""
    from . import launch, ravager as sequel
    from .files import find_file
    name = f"RGN{area:03X}.GFF" if ravager else f"RGN{area:02X}.GFF"
    copy = sequel.region_copies().get(name) if ravager else name
    path = find_file(launch.DOS_DIR, copy) if copy else None
    if not path:
        if ravager:
            folder = game_dir if sequel.is_wotr_dir(game_dir) else sequel.find_dir(game_dir)
        else:
            folder = launch.find_game_dir(game_dir)
        path = find_file(folder, name) if folder else None
    if not path:
        return {}
    try:
        table = gff.read_gff(Path(path).read_bytes())["ETAB", area]
        return {i: (abs(obj), x >> 4, y >> 4)
                for i, (x, y, _, _, obj) in enumerate(dataitems.ENTITY.iter_unpack(table))}
    except (OSError, gff.GffError, KeyError, struct.error):
        return {}


def _nearest(homes, actors):
    """Pair mutually closest homes and actors. Equal distances supply no identity."""
    while homes and actors:
        distances = {(home, actor): (hx - x)**2 + (hy - y)**2
                     for home, (hx, hy) in homes.items() for actor, (x, y) in actors.items()}
        pairs = []
        for home in homes:
            distance = min(distances[home, actor] for actor in actors)
            nearest = [actor for actor in actors if distances[home, actor] == distance]
            if len(nearest) == 1:
                actor = nearest[0]
                if all(other == home or distances[other, actor] > distance for other in homes):
                    pairs.append((home, actor))
        if not pairs:
            break
        for home, actor in pairs:
            yield home, actor
            del homes[home], actors[actor]


def live_rules(gd, ravager, area, table):
    """Identify all twins together, including unlit ones. Follow the bound creature as it walks."""
    placements = (RAV if ravager else SL).get(area, {})
    region = (ravager, area)
    if getattr(gd, '_light_region', None) != region:
        gd._light_region = region
        gd._light_entities = {}
        gd._light_homes = {}
        gd._light_aliases = {}
        gd._light_profiles = dict(placements)
        if placements:
            rows = region_homes(ravager, area, gd.game_dir)
            approved_objects = {obj for _, obj in placements}
            for (entry, original), (_, col, row) in placements.items():
                current = rows.get(entry)
                if current and current[0] != original and current[1:] == (col, row):
                    # The Loader may already have given this actor private equipment
                    # (e.g. the Castle Guard). An older save still uses the stock object.
                    gd._light_profiles[entry, current[0]] = placements[entry, original]
                    gd._light_aliases[entry, original] = current[0]
                    approved_objects.add(current[0])
                    gd._light_homes.setdefault(original, {})[entry] = (col, row)
            for entry, (obj, col, row) in rows.items():
                if obj in approved_objects:
                    gd._light_homes.setdefault(obj, {})[entry] = (col, row)
    bands = {obj: kind for obj, kind in (RAV_BANDS if ravager else SL_BANDS).items()
             if obj not in {o for _, o in placements} and obj not in gd._light_homes}
    show = {} if ravager else {obj: kind for (at, obj), kind in SL_SHOW.items() if at == area}
    if show:
        leader = gd.creature(0)
        if len(leader) < game.CREATURE_SIZE or leader[game.CREATURE_SIDE] != rings.SIDE_NEUTRAL:
            show = {}
    own = arealights.carried(gd)  # (the area editor's people)
    if not gd._light_homes and not bands and not show and not own:
        return {}
    owners = gd.combatants()
    layout = RAV_THING if ravager else SL_THING
    groups = {}
    band_things = {}
    show_things = {}
    for thing, owner in owners.items():
        at = thing * layout.size
        if owner < game.PARTY_SIZE or at + layout.size > len(table):
            continue
        obj, = struct.unpack_from('<h', table, at + layout.obj)
        if obj in show:
            show_things[thing] = show[obj]
        elif obj in own:
            show_things[thing] = own[obj]
        if obj in bands:
            band_things.setdefault(obj, {})[owner] = thing
        if obj in gd._light_homes:
            entity, = struct.unpack_from('<H', table, at + 1)
            x, y = struct.unpack_from('<HH', table, at + layout.feet)
            groups.setdefault(obj, {})[owner] = (entity, x >> 4, y >> 4)
    rules = {}
    for obj, actors in groups.items():
        homes = gd._light_homes[obj]
        known = gd._light_entities.setdefault(obj, {})
        roster = _CREATURE_ROSTERS.get((ravager, area, obj))
        if (roster and homes.keys() == roster.keys()
                and (known == roster or set(roster.values()).issubset(actors))):
            known.update(roster)
        elif len(homes) == 1:
            if len(actors) != 1:
                continue
            known = {next(iter(homes)): next(iter(actors))}
        elif len(actors) <= len(homes):
            # A lone twin may be standing at another twin's home while the
            # native table is filling. Reconsider provisional pairs next poll.
            if len(actors) != len(homes):
                known = known.copy()
            bound = set(known.values())
            known.update(_nearest({key: xy for key, xy in homes.items() if key not in known},
                                  {who: xy[1:] for who, xy in actors.items() if who not in bound}))
        for entry, owner in known.items():
            if gd._light_aliases.get((entry, obj)) in groups:
                continue
            profile = gd._light_profiles.get((entry, obj))
            if profile and owner in actors:
                rules[actors[owner][0], obj] = profile[0]
    rules.update(band_rules(gd, bands, band_things))
    rules.update({(BAND, thing): kind for thing, kind in show_things.items()})
    return rules


def band_rules(gd, bands, band_things):
    """{(BAND, thing): profile} for the bands' bearers: one in BAND_SHARE of each object's people, the lowest
    creature numbers first, kept while the band is (a bearer who dies keeps it, dark); a band none of whose
    people is left, or none of whose people was in the last poll, is a new one (the next random
    encounter's, which may load into a creature slot of the old one's)."""
    state = getattr(gd, '_light_bands', None)
    if not isinstance(state, dict) or state.get('region') != gd._light_region:
        state = gd._light_bands = {'region': gd._light_region}
    for obj in [key for key in state if key != 'region' and key not in band_things]:
        del state[obj]  # (a poll with none of a band's people: the next of that object is a new band)
    rules = {}
    for obj, things in band_things.items():
        seen, lit = state.get(obj, (set(), []))
        if not seen & things.keys():
            seen, lit = set(), []
        seen |= things.keys()
        want = -(-len(seen) // BAND_SHARE)
        for owner in sorted(seen - set(lit)):
            if len(lit) >= want:
                break
            if owner in things:
                lit.append(owner)
        state[obj] = seen, lit
        for owner in lit:
            if owner in things:
                rules[BAND, things[owner]] = bands[obj]
    return rules


BAND = 'band'  # (a band rule's key: (BAND, map thing))


def source(record, at, rules, ravager, thing=None):
    """The light profile of the map thing whose record is at AT of RECORD (THING: its number, if not AT's)."""
    layout = RAV_THING if ravager else SL_THING
    kind = rules.get((BAND, at // layout.size if thing is None else thing))
    if kind:
        return kind
    obj, = struct.unpack_from("<h", record, at + layout.obj)
    entity, = struct.unpack_from("<H", record, at + 1)
    return rules.get((entity, obj))


@lru_cache(maxsize=4)
def _template(path, modified, obj):
    objects = gff.read_gff(path.read_bytes())
    rdff = objects.get(("RDFF", obj))
    if rdff:
        for record in dataitems.records(rdff)[0]:
            if record.kind == dataitems.ITEM and struct.unpack_from("<h", record.data)[0] == -obj:
                return record.data
    return None


def _recover_lights(gd, area, foes):
    for identity, (item, picture, name) in list(gd.staged_npc_lights.items()):
        region, thing, owner = identity
        if region != area:
            continue
        if thing in foes and gd.combatant_creature(thing) == owner:
            continue
        items = ring.held(gd)
        if gd.region() != area:
            return
        if gd.in_combat() and any(gd.combatant_creature(foe) == owner for foe in rings.enemies(gd)):
            continue
        # Only unlink the exact staged record while it still belongs to the
        # original, living creature. Native death moves it to a loot pile.
        record = gd.creature(owner)
        if len(record) < game.CREATURE_SIZE:
            continue  # (read short: nothing known of it yet; kept to look at again whole, Codex's #972)
        alive = (struct.unpack_from("<h", record)[0] > 0 and record[game.CREATURE_STATUS] != rings.STATUS_DEAD)
        same_owner = record[game.CREATURE_NAME:game.CREATURE_NAME + 16] == name
        if alive and same_owner and any(
                i == item and struct.unpack_from("<h", data)[0] == -picture
                for i, data, _ in gd._worn(owner)):
            if not ring.unlink(gd, items, item, "unstage surviving NPC's light", empty=True):
                continue
        del gd.staged_npc_lights[identity]


def give_loot(gd, ravager, writable_head=None, *, enabled=True):
    """Stage a hostile combatant's drop while alive, as the native death pass empties its pack."""
    area = gd.region()
    foes = rings.enemies(gd) if gd.in_combat() else []
    if gd.staged_npc_lights:
        _recover_lights(gd, area, foes)
    if not enabled or not foes:
        return []
    from . import launch, shopstock
    layout = RAV_THING if ravager else SL_THING
    base = gd.ds * 16 + layout.things
    size = layout.size
    table = gd.guest.read(base, size * game.MAP_THING_COUNT)
    rules = live_rules(gd, ravager, area, table)
    candidates = [(thing, kind) for thing in range(game.PARTY_SIZE, game.MAP_THING_COUNT)
                  if (kind := source(table, thing * size, rules, ravager))]
    if not candidates:
        return []
    for thing, kind in candidates:
        if thing not in foes:
            continue
        addr = base + thing * size
        index = gd.combatant_creature(thing)
        obj = lightart.TORCH if kind == 1 else lightart.LANTERN
        if ravager:
            obj = ravitems.own_object(obj)
        if index is None or (area, thing, index) in gd.staged_npc_lights or obj in shopstock.held_pictures(gd, index):
            continue
        path = Path(launch.DOS_DIR, "OBJEX2.GFF" if ravager else "SEGOBJEX.GFF")
        if not path.is_file():
            continue
        template = _template(path, path.stat().st_mtime_ns, obj)
        if template is None:
            continue
        item = bytearray(template)
        struct.pack_into("<H", item, ring.ITEM_CONTENTS, game.NO_ITEM)
        if kind == 1:
            item[torchfuel.CHARGES] = torchfuel.MINUTES
        itemgate.hold(gd)
        if (gd.region() == area
                and gd.combatant_creature(thing) == index and thing in rings.enemies(gd)
                and source(gd.guest.read(addr, size), 0, rules, ravager, thing) == kind
                and obj not in shopstock.held_pictures(gd, index)):
            with writable_head(index) if writable_head else nullcontext():
                entry = ring.Items(gd).word(ring.FREE_ITEMS)
                if npcitems.add_to(gd, index, bytes(item)):
                    name = gd.creature(index)[game.CREATURE_NAME:game.CREATURE_NAME + 16]
                    gd.staged_npc_lights[area, thing, index] = entry, obj, bytes(name)
    return []
