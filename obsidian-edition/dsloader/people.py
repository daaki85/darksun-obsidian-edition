"""The game's people wearing and wielding their gear from the moment they are on the map (a fix of
the game's).

The game makes a person's items in its backpack list (+0Ch) and puts them on only at that person's
first action in a fight: weapons to the held list (+0Ah), armour and ammunition to the worn list
(+08h), each in its slot (seen in DOSBox, 2026-11-06: an Arena Guard's leather chest armour to
slot 9, arm armour to 0, arrows to 1, his obsidian long sword to the right hand, 3, his bow to the
missile slot, 2; Kurzak with two weapons, Shadowseeker +1 in the main hand, his obsidian long sword
in the off hand). Until then a person is AC 10 with its armour unworn and fights with nothing, and
the Look box (which lists the held list) shows no weapon: in a fight's first round anyone who
hasn't acted yet was easier to hit, anyone killed before acting never wore its armour, and an
opening blow from outside a fight (the game starts the fight after it: a sling shot at Legcrusher
hit AC 9, the fight on only once his "Help! Somebody sound the alarm!" was read) met no armour.

So each person on the map (not the party; not the champions, put in place by champions.Gear) has
its gear put where the game would put it, as soon as it is there (People.watch, from the dice
log's pass): by its type's kind (TYPE_FLAGS) and where it is worn (TYPE_WORN), into a slot that
is free: the best melee weapon (its plus) in the right hand, a shield in the left, or else a
second melee weapon there (neither with a weapon that takes both hands, but that a half-giant,
who holds it in one, takes a shield too: Legcrusher's); a missile weapon in the missile slot, its ammunition in the ammunition
slot; chest, arm, leg armour and a helm in theirs, and a cloak, a belt, boots, an amulet and up to
two rings, and a lantern of continual light or darkness (the game wasn't seen to put those on: they are worn as the party's are, and count by
the same rules, a cloak of protection with a shield none under AD&D's). Keys, food, scrolls and
the rest stay in the pack. Nothing is moved that the game has put in place already.
"""

import struct
from typing import Dict, List, Optional, Sequence, Set, Tuple

from . import game, itemgate, lightart, pickpocket, restrict, ring, wornpower

ARM, AMMO, MISSILE, RIGHT, FINGER, WAIST, LEGS, HEAD, NECK, CHEST, LEFT, FINGER2, CLOAK, FOOT = range(14)  # (the game's slots)
TYPE_FLAGS, TYPE_WORN = restrict.TYPE_FLAGS, pickpocket.TYPE_WORN
HAND = 5  # (TYPE_WORN: held in a hand, a weapon or a shield)
TYPE_HANDS, TWO_HANDED = 0x0F, 0x40  # (a type's +0Fh: it takes both hands, the inventory screen's test)
WORN_SLOTS = {1: CHEST, 2: WAIST, 3: ARM, 4: FOOT, 6: HEAD, 7: NECK, 8: CLOAK, 10: LEGS, 11: AMMO}  # (TYPE_WORN:
# the slot; the game's item types read in the running game, 2026-11-06: 2 the girdles, 3 armour and bracers, 4 boots,
# 6 helms and circlets, 7 the amulet, 8 cloaks, 9 rings, 12 bows and slings)
FINGER_WORN = 9  # (a ring: the first finger free, then the other)
MISSILE_WORN = 12  # (TYPE_WORN of a bow or a sling)
TRIES = 3  # (passes a person is tried again when a move found no list: then left as it is)
SEEN = 128  # (creature records looked at: as champions.SEEN)


def plan(items: Sequence[Tuple[int, bytes, bytes]], taken: Set[int], both_held: bool = False,
         commander: bool = False, half_giant: bool = False) -> List[Tuple[int, int]]:
    """(item, slot) for each of a person's backpack ITEMS ((item, record, its type's record)) that
    goes on, into slots not in TAKEN, as the game would put them. BOTH_HELD: what is in the right
    hand already takes both hands (nothing then goes in the left). HALF_GIANT: a two-handed weapon but cahulaks
    leaves the left hand free for a shield, one already held (which the caller has looked at) too."""
    free = lambda slot: slot not in taken and slot not in [s for _, s in out]
    out: List[Tuple[int, int]] = []
    melee, shields = [], []
    types = {item: typ for item, _, typ in items}
    for item, data, typ in items:
        if len(typ) <= max(TYPE_FLAGS, TYPE_WORN, TYPE_HANDS):
            continue
        flags, worn = typ[TYPE_FLAGS], typ[TYPE_WORN]
        if flags & restrict.SHIELD:
            shields.append(item)
        elif worn == MISSILE_WORN or (flags & restrict.MISSILE and not flags & restrict.MELEE):
            if free(MISSILE):
                out.append((item, MISSILE))
        elif flags & (restrict.MELEE | restrict.THROWN) and worn == HAND:
            plus = struct.unpack("b", data[game.ITEM_PLUS:game.ITEM_PLUS + 1])[0]
            melee.append((-plus, len(melee), item))
        elif worn == FINGER_WORN:
            finger = next((f for f in (FINGER, FINGER2) if free(f)), None)
            if finger is not None:
                out.append((item, finger))
        elif worn == game.LIGHT_CLASS:  # (a plain lantern stays packed, npclights' to light: a continual one is worn)
            if lightart.is_continual(data) and free(game.LIGHT_SLOT):
                out.append((item, game.LIGHT_SLOT))
        elif worn in WORN_SLOTS and free(WORN_SLOTS[worn]):
            out.append((item, WORN_SLOTS[worn]))
    melee.sort()
    two = lambda item: bool(types[item][TYPE_HANDS] & TWO_HANDED)
    both = both_held  # (the right hand's weapon takes both hands: nothing in the left)
    if commander and not both and free(LEFT) and free(RIGHT):
        sword = axe = None
        for item, data, _ in items:
            kind = struct.unpack_from("<H", data, game.ITEM_TYPE)[0]
            name = struct.unpack_from("<H", data, game.ITEM_NAME)[0]
            if name == 300 and data[game.ITEM_PLUS] == 4:
                sword = item
            if kind == 2 and data[game.ITEM_PLUS] == 3:
                axe = item
        if sword is not None and axe is not None:
            return out + [(sword, RIGHT), (axe, LEFT)]
    if melee and free(RIGHT):
        # (with the left hand already filled, a shield or a weapon, a two-hander isn't taken up)
        best = next((item for _, _, item in melee if not (LEFT in taken and two(item))), None)
        if best is not None:
            melee = [m for m in melee if m[2] != best]
            out.append((best, RIGHT))
            both = two(best)
            if both and half_giant and shields and free(LEFT):
                data = next(d for i, d, _ in items if i == best)
                if struct.unpack_from("<H", data, game.ITEM_TYPE)[0] not in game.CAHULAKS_TYPES:
                    both = False
    if both and not (both_held and half_giant and shields and free(LEFT)):
        return out
    if shields and free(LEFT):
        out.append((shields[0], LEFT))
    else:
        second = next((item for _, _, item in melee if not two(item)), None)  # (no two-hander there)
        if second is not None and free(LEFT) and RIGHT in taken | {s for _, s in out}:
            out.append((second, LEFT))
    return out


class People:
    """Puts the game's people's gear on as they come on the map (watch, each pass), once each."""

    def __init__(self):
        self.done: Set[Tuple[int, bytes, int]] = set()  # (creature, name, object) seen to, this area
        self.tries: Dict[Tuple[int, bytes, int], int] = {}  # (passes a person was left part-dressed)
        self.wearers: Dict[int, Tuple[int, float]] = {}  # (who has an item with a spell on: wornpower.keep)
        self._region: Optional[int] = None

    def reset(self) -> None:
        """Forget who was seen to (a game loaded: its people are made again)."""
        self.done.clear()
        self.tries.clear()
        self.wearers.clear()

    def watch(self, gd) -> List[str]:
        region = gd.region()
        if region != self._region:  # (another area: its people made anew)
            self._region = region
            self.reset()
        from .champions import CREATURE_OBJECT, DEAD_STATUS, champion_of
        table = gd.creatures(SEEN)
        size = game.CREATURE_SIZE
        on_map = set(gd.combatants().values())
        # (one gone from the map forgotten: a newcomer later in its creature slot, the same name and
        # object, is seen to afresh, not taken for the one dressed before, #1168)
        self.done = {k for k in self.done if k[0] in on_map}
        self.tries = {k: n for k, n in self.tries.items() if k[0] in on_map}
        for index in range(game.PARTY_SIZE, len(table) // size):
            rec = table[index * size:(index + 1) * size]
            if index not in on_map or len(rec) < size or champion_of(rec) is not None:
                continue
            name = rec[game.CREATURE_NAME:game.CREATURE_NAME + 16].split(b"\0", 1)[0]
            key = (index, name, struct.unpack_from("<h", rec, CREATURE_OBJECT)[0])
            if key in self.done:
                continue
            if struct.unpack_from("<h", rec, 0)[0] <= 0 or rec[game.CREATURE_STATUS] in DEAD_STATUS:
                continue
            moves = self.moves(gd, index)
            if moves:
                itemgate.hold(gd)  # (before anything moves: the game busy with its lists, a later pass)
                now = gd.creature(index)
                if now[game.CREATURE_NAME:game.CREATURE_NAME + 16].split(b"\0", 1)[0] != name \
                        or now[CREATURE_OBJECT:CREATURE_OBJECT + 2] != rec[CREATURE_OBJECT:CREATURE_OBJECT + 2]:
                    continue  # (somebody else by now: seen to in the next pass)
                moves = self.moves(gd, index)  # (worked out again: the game may have moved an item in the wait)
                if not all([pickpocket.place(gd, index, item, slot) for item, slot in moves]):
                    tries = self.tries[key] = self.tries.get(key, 0) + 1
                    if tries < TRIES:  # (no list to be had, the game's things all in use: the rest
                        continue       # a later pass; not every pass for good, each one pausing DOSBox)
            if wornpower.worn(gd, index):
                self.wearers[index] = wornpower.NEW
            self.done.add(key)
        alive = {i: n for i, n in self.wearers.items() if i in on_map
                 and struct.unpack_from("<h", table, i * size)[0] > 0
                 and table[i * size + game.CREATURE_STATUS] not in DEAD_STATUS}
        self.wearers = wornpower.keep(gd, alive) if alive else {}
        return []

    @staticmethod
    def moves(gd, index: int) -> List[Tuple[int, int]]:
        """Person INDEX's (item, slot) moves out of its backpack: none if it carries nothing."""
        it = ring.Items(gd)
        rec = gd.creature(index)
        lists = [struct.unpack_from("<h", rec, o)[0] for o in game.CREATURE_ITEM_LISTS]
        on = [data for thing in lists[:2] for _, data in it.chain(thing, inside=False)]
        taken = {data[game.ITEM_SLOT] for data in on}
        right = [gd.item_type_record(data) for data in on if data[game.ITEM_SLOT] == RIGHT
                 and struct.unpack_from("<H", data, game.ITEM_TYPE)[0] < game.NO_ITEM]
        both_held = any(len(t) > TYPE_HANDS and t[TYPE_HANDS] & TWO_HANDED for t in right)
        pack = [(item, data, gd.item_type_record(data)) for item, data in it.chain(lists[2], inside=False)
                if struct.unpack_from("<H", data, game.ITEM_TYPE)[0] < game.NO_ITEM]
        from .champions import CREATURE_OBJECT
        from .kraxis import OBJECT
        commander = (struct.unpack_from("<h", rec, CREATURE_OBJECT)[0] == -OBJECT
                     and rec[game.CREATURE_NAME:game.CREATURE_NAME + 16].split(b"\0", 1)[0] == b"Army Commander")
        sheet = gd.sheet(index)
        half_giant = len(sheet) > game.SHEET_RACE and sheet[game.SHEET_RACE] == game.RACE_HALF_GIANT \
            and bool(game.RULES_IN_FORCE & game.RULE_HALF_GIANT)
        if any(struct.unpack_from("<H", data, game.ITEM_TYPE)[0] in game.CAHULAKS_TYPES for data in on
               if data[game.ITEM_SLOT] == RIGHT):
            half_giant = False  # (what they hold takes both of a half-giant's hands too)
        return plan(pack, taken, both_held, commander, half_giant)
