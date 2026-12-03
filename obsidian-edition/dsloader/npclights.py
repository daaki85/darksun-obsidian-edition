"""Approved NPC lights, keyed by the region's placement number and stock object."""
import struct
from contextlib import nullcontext
from functools import lru_cache
from pathlib import Path

from . import dataitems, game, gff, itemgate, lightart, npcitems, ravitems, ring, rings, targeting, torchfuel

# (Original ETAB entry, object) -> (light profile, starting column, starting row).
SL = {
    0x03: {(196, 116): (2, 29, 32), (394, 116): (1, 94, 64)},
    0x04: {(140, 82): (1, 90, 29), (362, 267): (2, 86, 69)},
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

@lru_cache(maxsize=None)
def _home_squares(ravager, area):
    placements = (RAV if ravager else SL)[area]
    return {(key[1], col, row): key for key, (_, col, row) in placements.items()}


def live_rules(gd, ravager, area, table):
    """Resolve the native entity numbers after the game snaps actors to the square grid.

    On area entry some actors move in the Y-sorted entity table. Identify them at
    their authored square, then follow the entity/object pair as the figure walks.
    Match stock entity numbers for saves where the original numbering survives.
    """
    placements = (RAV if ravager else SL).get(area)
    region = (ravager, area)
    if getattr(gd, '_light_region', None) != region:
        gd._light_region = region
        gd._light_entities = {}
    if not placements:
        return {}
    known = gd._light_entities
    if len(known) == len(placements):
        return {entity: placements[key][0] for key, entity in known.items()}
    homes = _home_squares(ravager, area)
    for at in range(0, len(table), targeting.MAP_THING_SIZE):
        obj, = struct.unpack_from('<h', table, at + (27 if ravager else 26))
        x, y = struct.unpack_from('<HH', table, at + (10 if ravager else 9))
        placement = homes.get((obj, x >> 4, y >> 4))
        if placement is not None and placement not in known:
            entity, = struct.unpack_from('<H', table, at + 1)
            if (entity, obj) not in known.values():
                known[placement] = (entity, obj)
    rules = {key: profile for key, (profile, _, _) in placements.items() if key not in known}
    rules.update((entity, placements[key][0]) for key, entity in known.items())
    return rules


def source(record, at, rules, ravager):
    obj, = struct.unpack_from("<h", record, at + (0x1b if ravager else 0x1a))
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
        alive = (len(record) >= game.CREATURE_SIZE and struct.unpack_from("<h", record)[0] > 0
                 and record[game.CREATURE_STATUS] != rings.STATUS_DEAD)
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
    rules = (RAV if ravager else SL).get(area)
    if not rules and not gd.staged_npc_lights:
        return []
    foes = rings.enemies(gd) if gd.in_combat() else []
    _recover_lights(gd, area, foes)
    if not enabled or not rules or not foes:
        return []
    from . import launch, shopstock
    base = gd.ds * 16 + targeting.MAP_THINGS
    size = targeting.MAP_THING_SIZE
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
                and source(gd.guest.read(addr, size), 0, rules, ravager) == kind
                and obj not in shopstock.held_pictures(gd, index)):
            with writable_head(index) if writable_head else nullcontext():
                entry = ring.Items(gd).word(ring.FREE_ITEMS)
                if npcitems.add_to(gd, index, bytes(item)):
                    name = gd.creature(index)[game.CREATURE_NAME:game.CREATURE_NAME + 16]
                    gd.staged_npc_lights[area, thing, index] = entry, obj, bytes(name)
    return []
