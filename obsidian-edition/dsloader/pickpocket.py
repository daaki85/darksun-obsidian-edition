"""Picking pockets: a thief's Pick Pockets button, then someone clicked on.

The game has one pickpocket of its own, the Trustee's key in the slave pens, in his script.
With the dice log's patched game, a character with thief levels has a Pick Pockets button on
the USE screen, where a priest's Turn Undead is, outside fights (a cleric/thief has it beside
Turn Undead). Pressed, the screen closes and the pointer is the one for talking; the next
person it is clicked on (DSCLOG's PP_HAND, instead of the conversation) has the Loader roll that
thief's pick pockets chance as it stands now (thief_skills_now). On a success the
thief lifts one small thing (weight 10 or less, and nothing worn on the body) from the
person into the backpack; a torch or a hooded lantern only by day, whatever its weight (_light: the
user's rule, 2026-12-16: at night it is lit, and its owner would see the light go). On a failure
the thief rolls move silently to slip away (slips_away; the user's rule, 2026-12-27, as until
2.21.7): made, nobody noticed, and they may try the same person again at once. Missed, the thief is
caught and the person attacks the party (the user's rule, 2026-12-23): Attempt.caught
has the helper (DSCLOG's CAUGHT_FAR, DSCLOG2's CAUGHT_T) turn them on the party once the words are
read, as a sword's blow does, so what their own script does when they are attacked happens too:
their friends join in, and the story remembers. First the thief may talk the way out of it (fasttalk.py: the
user's rule, 2026-12-25): believed, there is no fight, and the person only keeps a hand on the purse. With nothing else on them, the thief takes coins
(party money: 2 to 5 for each thief level), and that is the last try on them. A thief caught keeps
from that person's pockets (if they live) until the thief gains a thief level (caught_key: the
level is in what is remembered); another thief of the party may try them meanwhile.

At night (stealth.night), where no light falls on the thief, they hide in shadows first (the
user's rule, 2026-12-23): hidden, the pick is HIDDEN better; seen, it is as ever. Any light counts
that makes a target lit in a fight: the party's lanterns, torches and coins, the map's lamps and
fires, a bearer's own (nighttint's LIT); a continual darkness lantern's dark is no place to hide,
as nobody can hide in total darkness (the Player's Handbook, p. 56).
The game's words stay in the story ("keeps a close hand on their purse"); the rule's reason is
for the dice log alone.

Lifting Kurzak's Short Sword (npcitems.py), Churrr's Gutterknot or Maris's Mindshard (worldgear.py) is worth SWORD_XP
to the thief, given as the game gives
a quest's XP to one person ("Cilla receives 200 experience points!", and the quest's sound): the
Loader has DSCLOG call the game's own routine for it, which also sees to a level gained.
"""

import random
import struct
from dataclasses import dataclass
from typing import Callable, Container, List, Optional, Tuple

from . import fasttalk, game, guestmem, restrict, ring
from .game import GameData

BACKPACK = range(14, 26)  # the backpack's 12 cells, as the inventory screen shows them (0-13: the body's)
# A party member's items are in three lists: what it wears in the +08h one (armour, a shield,
# rings, a cloak, ammunition: whatever is on the body and isn't a weapon), the weapons it holds in
# the +0Ah one, and its backpack in the +0Ch one. The inventory screen moves an item from one to
# another as it's put on or away, by its type's kind (+00h): a melee, missile or thrown weapon to
# +0Ah, anything else to +08h (seen 2026-11-02: chest and leg armour, a shield in the left hand
# and arrows went to +08h; a long sword, a gythka and a bow to +0Ah). The game fights with every
# weapon in the +0Ah list whatever its slot byte says, and its AC routine (58DD3h) counts only
# what is in the +08h one (armour in +0Ah or +0Ch counts for nothing), so the Loader puts what
# it gives and moves in the list the screen would (list_for, party_list, place).
WEAR_LIST, HOLD_LIST, PACK_LIST = 0x08, 0x0A, 0x0C
WEAPON_KINDS = restrict.MELEE | restrict.MISSILE | restrict.THROWN
TYPE_WEIGHT, TYPE_WORN = 0x04, 0x09  # in an item type's record: its weight; where it's worn
HANDS_WORN = (0x05, 0x0C)  # (TYPE_WORN: in a hand; a bow or a sling, in the missile place)
LIFTABLE_TYPES = (game.SHORT_SWORD_TYPE,)  # lifted whatever their weight: Kurzak's short sword
# ... and these by their name entry, with what the conversation says was lifted: Churrr's club
# (worldgear.GUTTERKNOT), Maris's short sword (worldgear.MINDSHARD)
LIFTABLE_NAMES = {0x14A: "a knotted club", 0x15D: "an obsidian short sword"}
MAX_WEIGHT = 10  # a bag, a quiver of arrows: pocket-sized (a long sword is 30, a helm 15)
# where on the body (TYPE_WORN) things can't be lifted from: chest, belt, arms, feet, head,
# cloak, legs (a pair of boots weighs 1). Hands (a dagger), fingers, neck and ammunition can.
ON_THE_BODY = (0x01, 0x02, 0x03, 0x04, 0x06, 0x08, 0x0A)
SCENERY = 0x60  # in its +08h: doors, haystacks, walls...
OWN_POCKETS = ("Trustee",)  # people whose script has its own pickpocket
SWORD_XP = 200  # for lifting Kurzak's Short Sword, Churrr's club or Maris's Mindshard
SWORD_SEEN = "a metal short sword"  # what the conversation says was lifted
MAX_ITEMS = 200
# Hidden in shadows, the pick is this much better: the +4 a thief has at someone's back (the Player's Handbook's
# backstab), on d100. (The books give no number of their own for it.)
HIDDEN = 20
NOT_IN_A_FIGHT = "No time to pick pockets in the middle of a fight."


@dataclass
class Attempt:
    text: str  # for the game's dialogue window
    log: List[str]  # for the dice log
    key: Optional[str] = None  # to remember: the person's pockets out of reach (the thief was caught), or the thief's, caught (caught_key)
    xp_to: Optional[int] = None  # a party member given XP for what was lifted (the game's routine)
    xp: int = 0
    lifted: bool = False  # something (or the coins) taken: the purse's sound (sounds.PICK_SOUND)
    caught: bool = False  # the person attacks the party once the text is read
    paid: Optional[str] = None  # SWORD_XP given for this weapon: remembered with the tries, once a game


def _seen(data: bytes) -> Optional[str]:
    """What the conversation says of a thing lifted whatever its weight, worth SWORD_XP (None: an
    ordinary thing)."""
    if struct.unpack_from("<H", data, game.ITEM_TYPE)[0] in LIFTABLE_TYPES:
        return SWORD_SEEN
    return LIFTABLE_NAMES.get(struct.unpack_from("<H", data, game.ITEM_NAME)[0])


def caught_key(key: str, thief: str, level: int) -> str:
    """What is remembered of THIEF caught at the pockets of KEY at thief level LEVEL: that thief may
    try them again only at a higher level."""
    return f"{key}|caught|{thief}|L{level}"


def thief_level(gd: GameData, member: int) -> int:
    """MEMBER's level in the thief class (at least 1)."""
    sheet = gd.sheet(member)
    for i in range(3):
        if len(sheet) > game.SHEET_LEVELS + i and sheet[game.SHEET_CLASSES + i] == game.THIEF:
            return max(1, sheet[game.SHEET_LEVELS + i])
    return 1


def _luck(gd: GameData, member: int, chance: int) -> Tuple[int, str]:
    """CHANCE less a Swashbuckler's bad luck for this roll (kits.bad_luck), no less than 0, and
    what the log says of it ("" for anyone else)."""
    from . import kits
    luck = kits.bad_luck(gd.kit_ids(member))
    if kits.SWASHBUCKLER not in gd.kit_ids(member):
        return chance, ""
    return max(0, chance - luck), f" ({chance} - {luck}, a Swashbuckler's bad luck)"


def _drowsy(gd: GameData, chance: int, luck: str) -> Tuple[int, str]:
    """At night (stealth.night: Day and night on) the pocket's owner is drowsy: DROWSY more to picking the
    pocket and to slipping away (at most THIEF_MOST; the user's pick, 2026-12-06)."""
    from . import stealth
    if not stealth.night(gd) or chance >= game.THIEF_MOST:
        return chance, luck
    return min(game.THIEF_MOST, chance + stealth.DROWSY), f"{luck} (+{stealth.DROWSY}, drowsy at night)"


def _hides(gd: GameData, member: int, roll: Callable[[], int]) -> Tuple[bool, List[str]]:
    """MEMBER, unlit at night, hides in shadows before the pick: (hidden, the log's line)."""
    from . import stealth
    found = stealth.hide_chance(gd, member, member)  # (a party member's map thing has its number)
    if found is None:
        return False, []
    need, why, _ = found
    d100 = roll()
    return d100 <= need, [f"{gd.creature_name(member)} hides in shadows: d100 = {d100}, needs {need} or less ({why}) -> "
                          + ("hidden" if d100 <= need else "seen")]


def slips_away(gd: GameData, member: int, roll: Callable[[], int]) -> Tuple[bool, str]:
    """MEMBER, whose pick failed, moves silently to get away: (unnoticed, the log's line). The chance is a fight's
    (stealth.quiet_chance: worn boots, the Elvenkind pair, the kits), DROWSY more at night."""
    from . import stealth
    need, note = _drowsy(gd, *stealth.quiet_chance(gd, member, False))
    d100 = roll()
    return d100 <= need, (f"  {gd.creature_name(member)} moves silently to get away: d100 = {d100}, needs {need} or less{note} -> "
                          + ("success" if d100 <= need else "failed"))


def _skill(gd: GameData, member: int, name: str) -> Optional[int]:
    if not gd.class_awake(member, (game.THIEF,)):  # (a human's thief class asleep: issue #568)
        return None
    return next((n for skill, n in gd.thief_skills_now(member) if skill == name), None)


def _chain(it: ring.Items, thing: int) -> List[Tuple[int, bytes]]:
    """The item numbers and records of one list (not what's inside containers)."""
    return list(it.chain(thing, inside=False))


def pocket_sized(typ: bytes) -> bool:
    """Whether a thing of type record TYP is small enough to lift: MAX_WEIGHT or less (Wake of the
    Ravager's types mostly have no weight: ravlog.rav_pocket_sized takes this one's place there)."""
    return struct.unpack_from("<H", typ, TYPE_WEIGHT)[0] <= MAX_WEIGHT


def _light(data: bytes) -> bool:
    """Whether item record DATA is a torch or a hooded lantern (by its picture, lightart's: the sequel's past
    stealth.LIGHT_OFFSET, as ravlog sets it)."""
    from . import lightart
    return lightart.picture(data) in (lightart.TORCH, *lightart.LANTERNS)


def _carried(gd: GameData, it: ring.Items, creature: int,
             in_use: Optional[List[str]] = None) -> List[Tuple[int, int, int]]:
    """What a thief can lift from a creature: (list, item, the item before it or -1), from any of
    its lists (people outside the party carry their gear in the backpack's, worn and held once
    put on: people.py), so it goes by the item's type: pocket_sized, nothing worn ON_THE_BODY, no keys (scripts
    may need them) and no scenery. A torch or a hooded lantern (_light) goes by the hour instead: only by day
    (stealth.night: at night it is lit, and its owner would see the light go; the user's rule, 2026-12-16), a lantern too, though it
    weighs 20. The names of the lights left at night go in IN_USE, if given."""
    from . import stealth
    by_day = not stealth.night(gd)
    rec = gd.creature(creature)
    out = []
    for list_no, offset in enumerate(game.CREATURE_ITEM_LISTS):
        thing, = struct.unpack_from("<h", rec, offset)
        before = -1
        for item, data in _chain(it, thing):
            typ = gd.item_type_record(data)
            name = gd.item_name(struct.unpack_from("<H", data, game.ITEM_NAME)[0])
            liftable = _seen(data) is not None
            if _light(data):
                if by_day:
                    out.append((list_no, item, before))
                elif in_use is not None:
                    in_use.append(gd.item_label(data, typ))
            elif len(typ) == game.ITEM_TYPE_SIZE and typ[TYPE_WORN] not in ON_THE_BODY \
                    and (pocket_sized(typ) or liftable) \
                    and typ[0x08] & SCENERY != SCENERY and "key" not in name.lower():
                out.append((list_no, item, before))
            before = item
    return out


def free_cell(gd: GameData, it: ring.Items, member: int) -> Optional[int]:
    used = set()
    rec = gd.creature(member)
    for offset in game.CREATURE_ITEM_LISTS:
        thing, = struct.unpack_from("<h", rec, offset)
        used.update(data[game.ITEM_SLOT] for _, data in _chain(it, thing))
    return next((cell for cell in BACKPACK if cell not in used), None)


def _take(gd: GameData, it: ring.Items, creature: int, list_no: int, item: int, before: int) -> None:
    """Unlink ITEM from the creature's list (freeing the list's object if it was the only one).
    BEFORE (the item ahead of it, -1 none) is checked again with the gate held: the list moved
    since it was read, ValueError and nothing written."""
    it = ring.held(gd)
    ds = gd.ds * 16
    offset = game.CREATURE_ITEM_LISTS[list_no]
    base = game.far_pointer(gd.guest, gd.ds, game.CREATURES_PTR) + creature * game.CREATURE_SIZE
    thing, = struct.unpack_from("<h", gd.creature(creature), offset)
    kind, first = it.thing(thing) if 0 <= thing < ring.THING_COUNT else (None, None)
    ahead = first if before < 0 else struct.unpack_from("<h", it.item(before), game.ITEM_NEXT)[0]
    if kind != game.THING_ITEM or ahead != item:
        raise ValueError(f"item {item} is no longer where it was read")
    after = it.item(item)[game.ITEM_NEXT:game.ITEM_NEXT + 2]
    if before >= 0:
        gd.guest.write(it.items + before * game.ITEM_SIZE + game.ITEM_NEXT, after)
    elif struct.unpack("<h", after)[0] >= 0 and struct.unpack("<H", after)[0] != game.NO_ITEM:
        gd.guest.write(it.things + thing * 3 + 1, after)  # the list now starts at the next one
    else:  # it was all the list held: the list's object goes back on the free list
        gd.guest.write(it.things + thing * 3, struct.pack("<BH", 0, it.word(ring.FREE_THINGS)))
        gd.guest.write(ds + ring.FREE_THINGS, struct.pack("<H", thing))
        gd.guest.write(ds + ring.THINGS_USED, struct.pack("<H", max(0, it.word(ring.THINGS_USED) - 1)))
        gd.guest.write(base + offset, struct.pack("<H", game.NO_ITEM))


def list_for(slot: int, typ: bytes) -> int:
    """The list (its offset in the creature record) the inventory screen keeps an item of type
    record TYP in SLOT in: the backpack's for a cell; for a slot of the body, the held one for a
    weapon, else the worn one."""
    if slot in BACKPACK:
        return PACK_LIST
    return HOLD_LIST if typ and typ[0] & WEAPON_KINDS else WEAR_LIST


def npc_list_for(slot: int, typ: bytes) -> Optional[int]:
    """The list a creature not of the party keeps an item of type record TYP in SLOT in: as the
    party's (list_for), since the game's own people keep theirs so (seen 2026-12-14 in six saves:
    every guard's, templar's, gladiator's and warren dweller's armour, shield, ring and cloak in the
    +08h list, which the AC routine counts, and weapons in the +0Ah one, which they fight with; the
    Loader's own Shadowseeker, Gutterknot, Inixhide, Ring and Cloak of Protection as well, the game
    readying them). None for a backpack cell (any list will do)."""
    return None if slot in BACKPACK else list_for(slot, typ)


def party_list(gd: GameData, it: ring.Items, member: int, slot: int, typ: bytes = b"",
               *, write: Optional[Callable[[int, bytes], None]] = None) -> Optional[int]:
    """The list (its object) that party member MEMBER keeps an item of type record TYP in SLOT
    in (list_for); a new one, as the game's allocator gives it, if it has none. None if there's
    none to be had. A caller restoring failed transfers can supply WRITE for the allocation."""
    return list_at(gd, it, member, list_for(slot, typ), write=write)


def list_at(gd: GameData, it: ring.Items, creature: int, offset: int,
            *, write: Optional[Callable[[int, bytes], None]] = None) -> Optional[int]:
    """The creature's list (its object) at OFFSET in its record; a new one, as the game's allocator
    gives it, if it has none. None if there's none to be had."""
    member = creature
    it = ring.held(gd)  # (IT as the caller read it may be from before the game's last move)
    thing, = struct.unpack_from("<h", gd.creature(member), offset)
    if 0 <= thing < ring.THING_COUNT and it.thing(thing)[0] == game.THING_ITEM:
        return thing
    if thing != game.NO_ITEM:
        return None
    free = it.word(ring.FREE_THINGS)
    if free >= ring.THING_COUNT or not it.spare_things():  # (the game's own left some: ring.RESERVE)
        return None
    if write is None:
        write = gd.guest.write
    ds = gd.ds * 16
    write(ds + ring.FREE_THINGS, struct.pack("<H", it.thing(free)[1] & 0xFFFF))
    write(ds + ring.THINGS_USED, struct.pack("<H", it.word(ring.THINGS_USED) + 1))
    write(it.things + free * 3, struct.pack("<BH", game.THING_ITEM, game.NO_ITEM))
    base = game.far_pointer(gd.guest, gd.ds, game.CREATURES_PTR) + member * game.CREATURE_SIZE
    write(base + offset, struct.pack("<H", free))
    return free


def link_item(it: ring.Items, thing: int, item: int, slot: int, write: Callable[[int, bytes], None]) -> None:
    """Put an unlinked item at the head of a prepared inventory list."""
    at = it.items + item * game.ITEM_SIZE
    head = it.things + thing * 3 + 1
    first, = struct.unpack("<h", it.guest.read(head, 2))
    write(at + game.ITEM_SLOT, bytes((slot,)))
    write(at + game.ITEM_NEXT, struct.pack("<h", first))
    write(head, struct.pack("<h", item))


def _link(gd: GameData, it: ring.Items, member: int, item: int, slot: int) -> bool:
    """ITEM (in no list) put first in the party member's list for SLOT and its kind, in SLOT."""
    it = ring.held(gd)
    data = it.item(item)
    typ = gd.item_type_record(data) if struct.unpack_from("<H", data, game.ITEM_TYPE)[0] < game.NO_ITEM else b""
    thing = party_list(gd, it, member, slot, typ)
    if thing is None:
        return False
    link_item(it, thing, item, slot, gd.guest.write)
    from . import icons
    icons.fit(gd, item)  # (the Loader's own icon at once: the arena's ring)
    return True


def place(gd: GameData, member: int, item: int, slot: int) -> bool:
    """One of the party member's items put in SLOT (a slot of the body or a backpack cell) and
    into the list that goes with it, as the inventory screen would: a weapon put away in the
    backpack is no longer fought with, one taken from it is. Nothing moves (False) if there is no
    list to be had for it: the list is found or made first, then the item taken out of its own
    (taken out first, it was in no list when the game's things had none left, and lost)."""
    it = ring.held(gd)
    rec = gd.creature(member)
    for list_no, offset in enumerate(game.CREATURE_ITEM_LISTS):
        thing, = struct.unpack_from("<h", rec, offset)
        before = -1
        for index, data in _chain(it, thing):
            if index == item:
                typ = gd.item_type_record(data) if struct.unpack_from("<H", data, game.ITEM_TYPE)[0] < game.NO_ITEM else b""
                if party_list(gd, it, member, slot, typ) is None:
                    return False
                it = ring.Items(gd)  # (read again: the list may be new)
                # (a write refused part way: the item back in its own list, never in none, #914)
                with guestmem.undone_on_error(gd.guest):
                    _take(gd, it, member, list_no, item, before)
                    return _link(gd, ring.Items(gd), member, item, slot)
            before = index
    return False


def _typ(gd: GameData, data: bytes) -> bytes:
    return gd.item_type_record(data) if struct.unpack_from("<H", data, game.ITEM_TYPE)[0] < game.NO_ITEM else b""


def _hand_weapon(typ: bytes) -> bool:
    """A weapon for the hands or the missile place by its type record TYP."""
    return len(typ) == game.ITEM_TYPE_SIZE and bool(typ[0] & WEAPON_KINDS) and typ[TYPE_WORN] in HANDS_WORN


def weapons_off_armour(gd: GameData) -> List[str]:
    """The party's weapons in an armour place on the body put in a free cell of the backpack, lines for the log: a new
    character's dagger or bow could have the chest's place beside the armour, which it hid once the character was
    dropped and added again."""
    out: List[str] = []
    for member in filter(gd.in_party, range(game.PARTY_SIZE)):
        rec = gd.creature(member)
        misplaced = [(item, data) for offset in game.CREATURE_ITEM_LISTS
                     for item, data in _chain(ring.Items(gd), struct.unpack_from("<h", rec, offset)[0])
                     if data[game.ITEM_SLOT] in game.ARMOUR_SLOTS and _hand_weapon(_typ(gd, data))]
        for item, data in misplaced:
            cell = free_cell(gd, ring.Items(gd), member)
            if cell is not None and place(gd, member, item, cell):
                out.append(f"{gd.creature_name(member)}'s {gd.item_name(struct.unpack_from('<H', data, game.ITEM_NAME)[0])} "
                           "is put away in the backpack (it lay over the armor)")
    return out


def weapons_out_of_the_pack(gd: GameData) -> List[str]:
    """The party's weapons in a hand or the missile place but in the backpack's list put in the held one,
    lines for the log: an earlier version made a new character's darts of a long sword in the backpack and
    left them there (weaponchoice.finish_new). The game wouldn't throw them, but its computer control chose
    them again and again, and the turn never ended. One whose place another weapon has goes to a free cell."""
    out: List[str] = []
    places = game.WEAPON_HANDS + (game.MISSILE_SLOT,)
    for member in filter(gd.in_party, range(game.PARTY_SIZE)):
        rec = gd.creature(member)
        first = lambda offset: struct.unpack_from("<h", rec, offset)[0]
        taken = {data[game.ITEM_SLOT] for offset in (HOLD_LIST, WEAR_LIST)
                 for _, data in _chain(ring.Items(gd), first(offset))}
        misplaced = [(item, data) for item, data in _chain(ring.Items(gd), first(PACK_LIST))
                     if data[game.ITEM_SLOT] in places and _hand_weapon(_typ(gd, data))]
        for item, data in misplaced:
            slot = data[game.ITEM_SLOT]
            put = free_cell(gd, ring.Items(gd), member) if slot in taken else slot
            if put is None or not place(gd, member, item, put):
                continue
            taken.add(put)
            name = gd.item_name(struct.unpack_from("<H", data, game.ITEM_NAME)[0])
            out.append(f"{gd.creature_name(member)}'s {name} is " + (
                "now held, ready to use (it had been counted as in the backpack)" if put == slot else
                "put away in the backpack (another weapon has its place)"))
    return out


def mend_lists(gd: GameData) -> List[str]:
    """What earlier versions left in the held list put where the inventory screen keeps it:
    lines for the log. A backpack item goes to the backpack's list (they gave the backpack's
    dagger, Thieves' Tools and such to the held list, where a weapon is fought with); something
    worn that isn't a weapon to the worn list (they gave starting armour, a cloak, a shield, a
    ring to the held list, where it counted for no AC; arrows given with a bow, swapped into the
    held list by an earlier bow_ahead); a weapon in the worn list to the held one (that swap's bow,
    which the game didn't shoot with until it was put on again). A weapon in armour's place goes to the
    backpack (weapons_off_armour), and a weapon in
    a weapon's place but the backpack's list to the held one (weapons_out_of_the_pack). Nothing else: a
    worn item in the backpack's list is left as the game has it."""
    out = weapons_off_armour(gd) + weapons_out_of_the_pack(gd)
    for member in range(game.PARTY_SIZE):
        rec = gd.creature(member)
        if not gd.in_party(member):
            continue
        wrong = []
        for offset in (HOLD_LIST, WEAR_LIST):
            thing, = struct.unpack_from("<h", rec, offset)
            for item, data in _chain(ring.Items(gd), thing):
                slot = data[game.ITEM_SLOT]
                typ = gd.item_type_record(data) if struct.unpack_from("<H", data, game.ITEM_TYPE)[0] < game.NO_ITEM else b""
                if offset == HOLD_LIST and (slot in BACKPACK or (len(typ) == game.ITEM_TYPE_SIZE
                                                                 and list_for(slot, typ) == WEAR_LIST)):
                    wrong.append((item, data, typ))
                elif offset == WEAR_LIST and slot not in BACKPACK and len(typ) == game.ITEM_TYPE_SIZE \
                        and list_for(slot, typ) == HOLD_LIST:
                    wrong.append((item, data, typ))
        for item, data, typ in wrong:
            if place(gd, member, item, data[game.ITEM_SLOT]):
                name = gd.item_name(struct.unpack_from("<H", data, game.ITEM_NAME)[0])
                who = gd.creature_name(member)
                if data[game.ITEM_SLOT] in BACKPACK:
                    out.append(f"{who}'s {name} is put away in the backpack (it had been counted as held)")
                elif list_for(data[game.ITEM_SLOT], typ) == HOLD_LIST:
                    out.append(f"{who}'s {name} is now held, ready to use (it had been counted as worn)")
                elif restrict.is_armour(typ) or restrict.is_shield(typ):
                    out.append(f"{who}'s {name} is now counted as worn (it had been counted as held, and gave no AC)")
                else:
                    out.append(f"{who}'s {name} is now counted as worn (it had been counted as held)")
    return out


NPCS_SEEN = 64  # creature records looked at for mend_npc_lists


def mend_npc_lists(gd: GameData, who: Callable[[bytes], bool]) -> List[str]:
    """What the Loader gave people not of the party to wear or hold before 2026-12-14 (Kalzith's
    gear: the only such gift that outlives a fight) put where the game's own people keep theirs
    (npc_list_for), for those WHO picks (by creature record): an item in a slot of the body in the
    wrong list moved to its own (his robe and cloak to the worn list, where they count for AC; his
    quarterstaff to the held one, where he fights with it). Lines for the log. (The game's own
    people need none: six saves looked at, 2026-12-14.) Only somebody on the map: the game leaves the
    records of the people of an earlier area behind, their lists the numbers of items that are others'
    now (Celgor's, on the giants' isle, came to Cermak's staff, sling and armor: this and mend_lists
    moved them from list to list for ever, 2026-12-24). Not with a shop open: it numbers its goods 1, 2, 3 in
    their slot bytes, so they looked worn, and moving them put other goods behind the shelf's pictures
    and prices (a scroll of 3,000 for a cloak's 24, 2026-12-30)."""
    from . import sell
    out: List[str] = []
    if sell.shop_open(gd):
        return out
    table = gd.creatures(NPCS_SEEN)
    size = game.CREATURE_SIZE
    here = set(gd.combatants().values())
    for creature in range(game.PARTY_SIZE, len(table) // size):
        if creature not in here:
            continue
        rec = table[creature * size:(creature + 1) * size]
        if not rec[game.CREATURE_NAME] or struct.unpack_from("<h", rec, 0)[0] <= 0 or not who(rec):
            continue
        for list_no, offset in enumerate(game.CREATURE_ITEM_LISTS):
            it = ring.held(gd)
            thing, = struct.unpack_from("<h", gd.creature(creature), offset)
            wrong = [item for item, data in _chain(it, thing) if data[game.ITEM_SLOT] < BACKPACK.start  # (on the body: his
                     #  shop's scrolls are in no slot, 0FFh, and were "now counted as worn", 2026-12-27)
                     and npc_list_for(data[game.ITEM_SLOT], _typ(gd, data)) != offset]
            for item in wrong:
                it = ring.held(gd)
                thing, = struct.unpack_from("<h", gd.creature(creature), offset)
                before = -1
                for index, _ in _chain(it, thing):
                    if index == item:
                        break
                    before = index
                data = it.item(item)
                want = npc_list_for(data[game.ITEM_SLOT], _typ(gd, data))
                if list_at(gd, it, creature, want) is None:
                    return out
                it = ring.Items(gd)
                with guestmem.undone_on_error(gd.guest):  # (as place's: never left in no list, #914)
                    try:
                        _take(gd, it, creature, list_no, item, before)
                    except ValueError:
                        return out
                    it = ring.Items(gd)
                    to, = struct.unpack_from("<h", gd.creature(creature), want)
                    link_item(it, to, item, data[game.ITEM_SLOT], gd.guest.write)
                name = gd.item_name(struct.unpack_from("<H", data, game.ITEM_NAME)[0])
                out.append(f"{gd.creature_name(creature)}'s {name} is now "
                           + ("held, ready to fight with" if want == HOLD_LIST else "counted as worn"))
    return out


def give(gd: GameData, it: ring.Items, member: int, item: int, cell: int) -> bool:
    """Put ITEM (in no list) first in the party member's backpack list, in backpack cell CELL."""
    return _link(gd, it, member, item, cell)


COINS = (2, 5)  # ceramic pieces in a purse with nothing else worth taking, for each of the thief's levels


# The game's saved number that says a fight begins with a caught thief: 1 from the failed pick to the fight's first
# round, for a layout's `caught` actions (areastory.struck), which clear it too. No script of either game's uses it.
CAUGHT_NUMBER = 196


def mark_caught(gd: GameData, caught: bool) -> None:
    """CAUGHT_NUMBER put at whether a thief was just CAUGHT, if it isn't (nothing while the numbers have no place)."""
    if gd.number(CAUGHT_NUMBER) not in (None, int(caught)):
        gd.guest.write(game.numbers_pointer(gd) + CAUGHT_NUMBER * 2, struct.pack("<H", caught))


def attempt(gd: GameData, tried: set, roll: Callable[[], int] = lambda: random.randint(1, 100),
            coin_roll: Callable[[], int] = lambda: random.randint(*COINS),
            who: Optional[int] = None, thief: Optional[int] = None,
            bright: Container[int] = (),
            talk: Callable[[GameData, int, int], "fasttalk.Talk"] = fasttalk.talk) -> Optional[Attempt]:
    """Party member THIEF (the one whose Pick Pockets button was pressed; not given, the leader)
    tries the pocket of creature WHO (clicked on), or of whoever is talked to (WHO not given). BRIGHT:
    the map's things with a light on them, or in a continual darkness lantern's dark: no hiding there. TALK: a
    caught thief's fast talk (fasttalk.talk). None
    when there's no one to rob (a narration, someone in the party, a dead body)."""
    from . import stealth
    if who is None:
        who = gd.talk_target_creature()
    elif not gd.living_npc(who):
        return None
    if who is None:
        return None
    npc = gd.creature_name(who)
    leader = gd.whose_turn() if thief is None else thief
    if leader is None or not 0 <= leader < game.PARTY_SIZE:  # (no one's turn: between areas)
        return None
    thief = gd.creature_name(leader)
    chance = _skill(gd, leader, "pick pockets")
    if chance is None:
        if gd.class_asleep(leader, game.THIEF):  # (a human's old thief class, asleep: issue #568)
            return Attempt(f"{thief} can't use thief skills until the new class has a higher level than the thief class.", [])
        return Attempt(f"{thief} is no thief.", [])
    if npc in OWN_POCKETS:
        return Attempt(f"(To pick the {npc}'s pocket, talk to him. One of the replies lets you try.)", [])
    key = f"{gd.creature_name(0)}|{gd.region()}|{who}|{npc}"  # (the party's first name: another game's)
    if key in tried:
        return Attempt(f"{npc} keeps a tight hold on their purse now. {thief} won't get another chance.", [])
    level = thief_level(gd, leader)
    caught = caught_key(key, thief, level)  # (Thieves as in AD&D, always on)
    if caught in tried:
        text = f"{npc} remembers {thief}, and keeps a tight hold on their purse."
        return Attempt(text, [f"{text} ({thief} was caught, and must gain a thief level before trying {npc} "
                              "again. Another thief can try now.)"])
    # (the gate held before the roll and before the lists are read: the game busy with its
    # lists, the try waits for the next look; the thief's cell and the pocket's items as they are now)
    it = ring.held(gd)
    cell = free_cell(gd, it, leader)
    if cell is None:
        return Attempt(f"{thief}'s backpack is full.", [])
    chance, luck = _drowsy(gd, *_luck(gd, leader, chance))
    hidden, lines = False, []
    if stealth.night(gd) and leader not in bright and stealth.carried_light(gd, leader) is None:
        hidden, lines = _hides(gd, leader, roll)
    if hidden and chance < game.THIEF_MOST:
        chance, luck = min(game.THIEF_MOST, chance + HIDDEN), f"{luck} (+{HIDDEN}, hidden in shadows)"
    d100 = roll()
    lines += [f"{thief} picks {npc}'s pocket: d100 = {d100}, needs {chance} or less{luck} -> "
             + ("success" if d100 <= chance else "failed")]
    taker = f"From the shadows, {thief}" if hidden else thief
    if d100 <= chance:
        in_use: List[str] = []
        loot = _carried(gd, it, who, in_use)
        if not loot and in_use:  # (a lit light at night, nothing else: its owner would see the light move; no coins, so the try isn't the last)
            text = f"{npc}'s {in_use[0]} is lit, and {thief} is unable to take it unseen."  # (the user's words, 2026-12-16)
            lines.append("  " + text)
            return Attempt(text, lines)
        if not loot:  # nothing else: coins, 2 to 5 for each thief level, and that was the last try on them
            rolls = [coin_roll() for _ in range(level)]
            coins = sum(rolls)
            gd.add_money(coins)
            text = f"{taker} lifts {coins} ceramic pieces, all there was in {npc}'s purse."
            lines.append(f"  ceramic pieces: {level}d4+{level} (2 to 5 for each of {level} thief levels) = {coins}")
            lines.append("  " + text)
            return Attempt(text, lines, key, lifted=True)
        else:
            list_no, item, before = random.choice(loot)
            data = it.item(item)
            name = gd.item_label(data, gd.item_type_record(data))
            if party_list(gd, it, leader, cell) is None:  # (the thief's backpack list first: the item is
                return Attempt(f"{thief} can't take anything now.", lines)  #   never left in no list)
            with guestmem.undone_on_error(gd.guest):  # (a write refused part way: the pocket as it was, for the retry, #905)
                _take(gd, it, who, list_no, item, before)
                given = give(gd, ring.Items(gd), leader, item, cell)
            if not given:  # (put back: never left in no list)
                from . import buyback
                if not buyback.to_pack(gd, who, item):
                    ring.free(gd, item, f"lifted from {npc}, not given")
                return Attempt(f"{thief} can't take anything now.", lines)
            text = f"{taker} lifts {name} from {npc} unnoticed."
            special = _seen(data)
            # (paid once a game: a weapon sold and lifted back again is worth nothing more)
            paid = f"{gd.creature_name(0)}|paid|{special}" if special is not None else None
            if special is not None and paid not in tried:  # Kurzak's sword, Churrr's club, Maris's Mindshard
                # (what it is, Shadowseeker, Gutterknot or Mindshard, is for the inventory screen to show: the log says)
                seen = f"{taker} lifts {special} from {npc} unnoticed."
                reward = f"{thief} receives {SWORD_XP} experience points!"
                lines += ["  " + text, "  " + reward]
                return Attempt(f"{seen} {reward}", lines, xp_to=leader, xp=SWORD_XP, lifted=True, paid=paid)
        lines.append("  " + text)
        return Attempt(text, lines, lifted=True)  # free to try again
    unnoticed, line = slips_away(gd, leader, roll)
    lines.append(line)
    if unnoticed:
        text = f"{thief} fumbles at {npc}'s purse, but slips {'back into the shadows' if hidden else 'away'} unnoticed."
        lines.append("  " + text)
        return Attempt(text, lines)  # (no key: free to try again)
    said = talk(gd, leader, who)
    lines.append("  " + said.log)
    if said.words:  # (short in the shadows too: with the excuse and its answer, one box)
        text = f"{npc} catches {thief}'s hand{' in the dark' if hidden else ''}! {said.words}"
    else:
        text = f"{thief} reaches out from the shadows, but {npc} grabs the hand!" if hidden else f"{npc} catches {thief}'s hand!"
    lines += ["  " + text, f"  {npc} {'starts no fight' if said.out else 'attacks the party'} "
                           f"({thief} may try {npc} again once a thief level is gained)"]
    return Attempt(text, lines, caught, caught=not said.out)
