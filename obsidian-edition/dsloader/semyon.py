"""Semyon in the slave pens, after he has fought beside the party and left the arena.

Semyon (the arena's Tied-up Prisoner, object 318, once untied object SEMYON; the other bound prisoner, who dies, is
ring.py's) meets the party again in the
arena's bone area, takes them for the Veiled Alliance and asks to join; made a member (the
game's flag 6) and asked to help, he fights beside them in the next fight and, if he survives,
leaves: "That's enough for me. I'm leaving. I'll go find more members for the Alliance."
(script 2). Some of his replies in the bone area send him off before
that ("I'll see you in the holding pens", script 5). Each way he walks out through the arena's
entrance to the pens and a script takes him off the map, and nothing in the pens ever brings him
back.

The Loader changes only the way after the fight: script 2 sends him walking out and, when he gets
there, runs script 5 at EXIT, which takes him off the map (5Eh to region 255); nothing else runs
that command. There, the Loader's copy first sets its flag LEFT. A Semyon killed (in that fight,
or anywhere) the Loader marks with its flag DIED (watch), and he is never put in the pens then.
The pens' master script (MAS 41) then puts him in his pen the way the
arena's script first put him on the map (25h: an object made at a place, as script 5 does when
he is untied): once LEFT is set, the first time the party is in the pens after it he is in the
free pen above Kalzith's (CELL), and talking to him runs his conversation (script SCRIPT). The
other ways he leaves, and a Semyon killed in the fight, stay as in the game: he isn't there.

His words are his own voice from the arena: an eager slave, "much more of a scout than a
warrior", turned in for looking for the Veiled Alliance, who took the party for it and is now a
member on their word; he hid a gem in one of the pens' grain pots. No narration, as the
game's talks.
"""


from . import gpl, kalzith, quests
from .kalzith import START, _Script, ALWAYS, _is, leaves

SEMYON = 280  # his object (RDFF 280, "Semyon"; still tied up he is 318, and 319, the "Delirious Man", if freed with no water)
SCRIPT = 219  # his conversation in the pens (Kalzith's is 218; the game's run to 217)
PORTRAIT_OP, PORTRAIT = 0x54, 118  # the game's portrait for him
GONE = 7  # the game's flag: he has gone to the holding pens (any way he left)
PLACED, MET = 764, 765  # (the Loader's flags: Kalzith's are 760-763; the game's run to 755, the Loader's from 756)
LEFT, DIED = 770, 771  # (the Loader's) he left the arena after the fight he helped in; he died
ARENA_TALK, EXIT = 5, 2400  # his arena script, and where in it he is taken off the map then
REMOVE = 0x5E  # (object, region, x, y, ...): an object moved to a region (255: none)
GOTO = 0x64
CELL = (99, 45)  # (tiles) a free pen above Kalzith's, by its straw
MADE_AS = 6  # 25h's fifth number when the game makes him (script 5)


ESCAPED = 503  # the game's flag: the party escaped the pens (through the sewers' grate)
CLEARED = 775  # (the Loader's) Kalzith and he taken off the map after the escape
GONE_AT = (255, 20, 20, 1)  # where the game puts the pens' people then (region 255: none)
# His object is the arena's: on the party's side (as when he fights beside them), and with 0 where
# every slave of the pens has 12 (the creature's byte 1Bh; the arena's Tied-up Prisoner has 0 too).
# In his pen (PLACED: put there by the Loader) he is as the slaves are (as the game's scripts set
# anyone's, 40h: an object's field), on their side (SIDE: 1 the party's, 2 against it, 4 neither)
# and with their 12 (STEADY), once (SETTLED; also for one put in his pen before). Attacked, he is then as any of them is.
SET_FIELD, SIDE, NEUTRAL, STEADY, SLAVES_STEADY = 0x40, 74, 4, 70, 12
SETTLED = 779
# The weapon shipment: asked "Seen anything useful?", he tells of a crate the guards fussed
# over, its weapon racked (his script sets TOLD); then, in the pens, the Loader puts Thornwall
# on the pens' weapon rack, once (SHIPPED), unless a Thornwall is somewhere already (a save from
# when the rack's data had it). Once a party member carries it (FOUND, set by found()), he has a
# word about it, and the tip is no longer asked for. (Three of the flags between the game's 755 and the Loader's 760.) Told of it, he pays
# the party FOUND_XP, once (PAID, a free bit of the messengers' saved number, as leftovers.py's are: all
# 808 flags are taken), and the reply is gone. A save where he has had his word before still pays once.
GEM_FOUND = 32  # the game's flag: a grain pot has given up his gem (script 8; his arena talk stops telling of it by the same flag)
TOLD, SHIPPED, FOUND = 756, 757, 758
FOUND_XP = 250  # (each; what the game gives for letting him into the Alliance)
PAID = (quests.NUMBER_COUNT + 2 * 19 + 1, 12)  # (messengers.WORD + 1; not imported: it imports this one)
PENS = 0x29

# Breaking out with Scar (the game's script 3, when the party reaches the arena's west exit after
# Scar's plan is agreed: "Gladiators escaping! Guards! Sound the alarms!"): the game takes Scar
# and his henchman along to the slave pens (5Eh to region 41, at 76, 68), but nothing of Semyon's.
# If he is recruited (the game's flag 6) and still in the arena, alive and not against the party,
# he goes along too, beside them, on the party's side (ESCAPING): in the pens he talks as one
# breaking out, and isn't made one of the slaves. After the escape he is gone with everyone else,
# and, if he lived, the Trustee says he got away (GOT_AWAY).
RECRUITED = 6
GOT_AWAY = 29  # the game's flag: Semyon escaped on his own ("I'll wait here and guard the exit"), script 5
ESCAPING = 782
ESCAPE_SCRIPT, ESCAPE_AT = 3, 1828  # the henchman's move to the pens in it (Scar's is just before)
HENCHMAN = 229
BESIDE = -2  # (tiles, across) from where the henchman goes: the game puts Scar's group on one square
WITH_US = 1  # (a side: the party's)
AGAINST = 2  # (a side: against the party)


def _flag(flag: int, value: int = 1) -> list:
    return ["(", ("var", 0x8D, flag), "==", ("n", value), ")"]


def placement(base: int) -> bytes:
    """For the end of the pens' master script, at offset BASE: him in his pen once he has left
    the arena after the fight (once: PLACED), and his talk command. After the party's escape,
    when the game takes the pens' people off the map (script 137 at 1176: "They killed everybody
    except for myself", the Trustee says), Kalzith and he go too (once: CLEARED), and he is never
    put in his pen. In his pen he is on the slaves' side (SETTLED)."""
    s = _Script()
    gone_not_placed = ("expr", _flag(LEFT) + ["and"] + _flag(DIED, 0) + ["and"] + _flag(PLACED, 0)
                       + ["and"] + _flag(ESCAPED, 0))
    s.when(gone_not_placed, lambda: (
        s.op(0x25, ("n", -SEMYON), ("n", 1), ("n", CELL[0]), ("n", CELL[1]), ("n", MADE_AS), ("n", 0)),
        s.flag(PLACED, 1)))
    present = ["(", ("op", (0x80, [kalzith.ACTOR, ("n", -SEMYON)])), ")", "<", ("n", 999)]
    here = ("expr", present)
    s.when(("expr", _flag(SETTLED, 0) + ["and"] + _flag(ESCAPED, 0) + ["and"] + _flag(PLACED)
            + ["and", "("] + present + [")"]),
           lambda: (s.op(SET_FIELD, ("field", SEMYON, [SIDE]), ("n", NEUTRAL)),
                    s.op(SET_FIELD, ("field", SEMYON, [STEADY]), ("n", SLAVES_STEADY)), s.flag(SETTLED, 1)))
    s.when(("expr", _flag(ESCAPED) + ["and"] + _flag(CLEARED, 0)), lambda: (
        s.when(("expr", _flag(kalzith.STOCKED) + ["and"] + _flag(kalzith.DIED, 0)),
               lambda: s.op(REMOVE, ("n", -kalzith.OBJECT), *(("n", v) for v in GONE_AT))),
        s.when(here, lambda: s.op(REMOVE, ("n", -SEMYON), *(("n", v) for v in GONE_AT))),
        # (broke out with the party and lived: the game's own word for a Semyon who escaped, so
        # the Trustee says he got away, "snuck out through the benches", instead of "every one")
        s.when(("expr", _flag(ESCAPING) + ["and"] + _flag(DIED, 0)), lambda: s.flag(GOT_AWAY, 1)),
        s.flag(CLEARED, 1)))
    s.op(kalzith.TALK, ("n", START), ("n", SCRIPT), ("n", -SEMYON))
    return s.bytes(base=base, end=False)


def with_semyon(master: bytes, field_types: bytes = b"") -> bytes:
    """The pens' master script with his part (once), just before its end: nothing of the game's
    moves (its "if" skips to a fixed offset)."""
    talk = gpl.encode_op((kalzith.TALK, [("n", START), ("n", SCRIPT), ("n", -SEMYON)]))
    if talk in master:
        return master
    ops = gpl.decode(master, field_types)
    if ops[-1].code != kalzith.END:
        raise gpl.ScriptError("the master script doesn't end as expected")
    end = ops[-1].at
    return master[:end] + placement(end) + master[end:]


def with_exit(script: bytes, field_types: bytes = b"") -> bytes:
    """His arena script (ARENA_TALK) with LEFT set where he is taken off the map after the fight:
    the command at EXIT becomes a jump to the same after the script's end, LEFT set first, then a
    jump back to what follows it. Nothing of the game's moves. Unchanged if EXIT isn't that
    command (or is already the jump)."""
    try:
        ops = gpl.decode(script, field_types)
    except gpl.ScriptError:
        return script
    at = next((i for i, o in enumerate(ops) if o.at == EXIT), None)
    if at is None or at + 1 >= len(ops):
        return script
    op = ops[at]
    if op.code != REMOVE or op.args[0] != ("n", -SEMYON):
        return script
    s = _Script()
    s.flag(LEFT, 1)
    s.op(op.code, *op.args)
    s.op(GOTO, ("n", ops[at + 1].at))
    out = bytearray(script) + s.bytes(base=len(script), end=False)
    gpl.put_jumps(out, script, field_types, [(EXIT, len(script))])
    return bytes(out)


def with_escape(script: bytes, field_types: bytes = b"") -> bytes:
    """The arena's script ESCAPE_SCRIPT with Semyon taken along to the pens with Scar: the
    henchman's move at ESCAPE_AT becomes a jump past the script's end, where that move is made,
    then Semyon's to a square beside them (BESIDE), on the party's side, if he is recruited,
    alive, in the arena and not against the party (ESCAPING set), then a jump back to what follows it. Nothing of the game's moves. Unchanged if the
    command at ESCAPE_AT isn't that move (or is already the jump)."""
    try:
        ops = gpl.decode(script, field_types)
    except gpl.ScriptError:
        return script
    at = next((i for i, o in enumerate(ops) if o.at == ESCAPE_AT), None)
    if at is None or at + 1 >= len(ops):
        return script
    op = ops[at]
    if op.code != REMOVE or op.args[0] != ("n", -HENCHMAN):
        return script
    s = _Script()
    s.op(op.code, *op.args)
    here = ["(", ("op", (0x80, [kalzith.ACTOR, ("n", -SEMYON)])), ")", "<", ("n", 999)]
    recruited = ("expr", _flag(RECRUITED) + ["and"] + _flag(DIED, 0) + ["and", "("] + here + [")"])
    # (his side read only once he is known to be on the map: the game works out a whole test)
    not_against = ("expr", ["(", ("field", SEMYON, [SIDE]), "!=", ("n", AGAINST), ")"])
    region, (_, x), y, last = op.args[1], op.args[2], op.args[3], op.args[4]
    spot = (region, ("n", x + BESIDE), y, last)

    def along():
        s.op(SET_FIELD, ("field", SEMYON, [SIDE]), ("n", WITH_US))
        s.op(REMOVE, ("n", -SEMYON), *spot)
        s.flag(ESCAPING, 1)

    s.when(recruited, lambda: s.when(not_against, along))
    s.op(GOTO, ("n", ops[at + 1].at))
    out = bytearray(script) + s.bytes(base=len(script), end=False)
    gpl.put_jumps(out, script, field_types, [(ESCAPE_AT, len(script))])
    return bytes(out)


def watch(gd) -> bool:
    """DIED set once a creature named Semyon is dead (in the arena's fight, or anywhere): he
    isn't put in the pens then, and Dinos and the Trustee speak of him as dead. True when it was
    set now."""
    if gd.flag(DIED) or not kalzith.dead(gd, "Semyon"):
        return False
    gd.set_flag(DIED)
    return True


def conversation(thornwall: bool = True) -> bytes:
    """Semyon's conversation in the pens (script SCRIPT); with THORNWALL (the world's magic items
    on: the rack's Thornwall, worldgear.MAGIC), his tip about the crate, and his word and the reward once it's found."""
    from . import areastory, pensasks  # (they import this one)
    s = _Script()
    met = ("var", 0x8D, MET)

    def reply(text):
        return lambda: s.say(text)

    def farewell():
        s.say("Hail the Veiled Alliance!")
        s.page()
        s.leave()

    def crate_found():
        areastory.set_bit(s, *PAID, True)
        s.say("So that's what had the guards so nervous!")
        s.page()
        pensasks.reward(s, FOUND_XP)
        s.op(PORTRAIT_OP, ("n", PORTRAIT))  # (the reward's narration took his portrait away)
        s.say("A weapon like that is wasted on Draj's templars. Put it to good use when we break out.")

    def menu():
        tip = [
            ("Seen anything useful?", lambda: (s.say(
                "When they marched me in, I passed a weapon shipment coming the other way. "
                "Guards were fussing over one crate like it held something special. I didn't "
                "see where they took it, but it can't have gone far."),
                s.flag(TOLD, 1)), ("expr", _flag(FOUND, 0))),  # (the crate's weapon found: the tip is past)
            ("We found what was in that crate.", crate_found,
                ("expr", _flag(TOLD) + ["and"] + _flag(FOUND) + ["and", "(", *areastory.bit_is(*PAID, on=False), ")"])),
        ] if thornwall else []
        s.menu([("Why did they tie you up out there?", reply(
                    "Someone told the templars I'd been asking about the Veiled Alliance. "
                    "They tied me out in the sun to make me talk. I kept my mouth shut. "
                    "After the fight they threw me back in here."), ALWAYS),
                ("Have you heard anything useful?", reply(
                    "Only the trustee, the head templar and Kurzak carry keys. The trustee keeps "
                    "his on his belt."), ALWAYS)] + tip + [
                ("Where was that gem again?", reply(
                    "In one of the grain pots -- the kitchen, the storage room, or near the "
                    "fountain. I can't remember which, so check them all."), ("expr", _flag(GEM_FOUND, 0))),
                ("Tell me about the Alliance.", reply(
                    "One village alone can't stand against an army. Bring them together, and Draj "
                    "will learn to fear the desert. But first, you have to get out of these pens."), ALWAYS),
                ("Farewell.", leaves(farewell), ALWAYS)])

    def breaking_out():
        s.say("Scar's gladiators and the Veiled Alliance, side by side! "
              "Stay close to Scar. He knows the way out, and I'm right behind you.")
        s.page()

    def at_home():
        s.when(_is(met, 1),
               lambda: s.say("Hail, comrade! Still in one piece, I see."),
               lambda: (s.say("Back in the holding pens, comrade! Keep your voice down. "
                              "The walls in here have ears."), s.flag(MET, 1)))
        s.call("menu")

    s.sub("menu", menu)
    s.op(kalzith.BEGIN)
    s.op(PORTRAIT_OP, ("n", PORTRAIT))
    escaping = ("expr", _flag(ESCAPING) + ["and"] + _flag(ESCAPED, 0))
    s.when(escaping, breaking_out, at_home)
    return s.bytes()


def found(gd) -> bool:
    """FOUND set once, after his tip (TOLD), a party member carries Thornwall (worn, held or in
    the pack, a bag in it too): he speaks of it then. True when it was set now."""
    import struct
    from . import game, ring, worldgear
    if not gd.flag(TOLD) or gd.flag(FOUND):
        return False

    def thornwall(rec) -> bool:
        return struct.unpack_from("<H", rec, game.ITEM_NAME)[0] == worldgear.THORNWALL

    it = ring.Items(gd)
    for member in range(game.PARTY_SIZE):
        for _, item, _ in gd._worn(member):
            contents, = struct.unpack_from("<H", item, ring.ITEM_CONTENTS)
            if thornwall(item) or any(thornwall(rec) for _, rec in it.chain(contents)):
                gd.set_flag(FOUND)
                return True
    return False


def _new_contents(gd, it, rack_item: int):
    """A list of contents for the rack (item RACK_ITEM), empty, from the game's free things (as
    npcitems' new lists: only with more than ring.RESERVE free), in its record's +08h; or None.
    (A rack the party has emptied has none: the game's 9999.)"""
    import struct
    from . import game, ring
    free = it.word(ring.FREE_THINGS)
    if free >= ring.THING_COUNT or not it.spare_things():
        return None
    ds = gd.ds * 16
    gd.guest.write(ds + ring.FREE_THINGS, struct.pack("<H", it.thing(free)[1] & 0xFFFF))
    gd.guest.write(ds + ring.THINGS_USED, struct.pack("<H", it.word(ring.THINGS_USED) + 1))
    gd.guest.write(it.things + free * 3, struct.pack("<BH", game.THING_ITEM, game.NO_ITEM))
    gd.guest.write(it.items + rack_item * game.ITEM_SIZE + ring.ITEM_CONTENTS, struct.pack("<H", free))
    return free


def ship(gd) -> bool:
    """In the pens, once Semyon has told of the shipment (TOLD), Thornwall onto the pens' weapon
    rack (first among its contents), once (SHIPPED); none if a Thornwall is somewhere already. An
    item record from the game's free list, as the Loader's other gifts. True when put there.
    The game makes a region's map objects near the party only (walking on makes more and drops
    far ones), so the rack is looked for by its own object (worldgear.PENS_RACK_OBJECT) among
    the map objects, and nothing is done until it is there (a Thornwall on it, from a save of
    before, seen then too). Its item type, 6Ch, is a coffin's as well. A rack the party has
    emptied first has no list of its contents (+08h 9999): one is made for it (_new_contents; the
    user's game, 2026-11-11, where Semyon's tip led to an empty rack)."""
    import struct
    from . import game, guestmem, icons, ring, worldgear
    if gd.region() != PENS or not gd.flag(TOLD) or gd.flag(SHIPPED):
        return False

    def rack_of(it):
        """The rack's item number and record, or None (not made yet, or a Thornwall already: SHIPPED)."""
        for thing in gd.things_of(worldgear.PENS_RACK_OBJECT):
            kind, first = it.thing(thing)
            if kind == game.THING_ITEM and 0 <= first < ring.ITEM_RECORDS:
                rec = it.item(first)
                if struct.unpack_from("<H", rec, game.ITEM_TYPE)[0] == worldgear.RACK_TYPE:
                    break
        else:
            return None  # (not made yet: the party is far from it)
        for thing in range(ring.THING_COUNT):
            for _, rec2 in it.chain(thing):
                if struct.unpack_from("<H", rec2, game.ITEM_NAME)[0] == worldgear.THORNWALL:
                    gd.set_flag(SHIPPED)
                    return None
        if it.word(ring.FREE_ITEMS) >= ring.ITEM_RECORDS or not it.spare_items():
            return None
        return first, rec

    if rack_of(ring.Items(gd)) is None:  # (looked for without the gate: most passes, nothing to do)
        return False
    it = ring.held(gd)  # (then the gate held and all read again, what is written worked out from that)
    found = rack_of(it)
    if found is None:
        return False
    rack_item, rec = found
    contents, = struct.unpack_from("<H", rec, ring.ITEM_CONTENTS)
    item = it.word(ring.FREE_ITEMS)
    # (a write refused part way puts back all written before it: the free list's head is moved on
    # first, and a refusal after it left that record in no list, one spare fewer each time, #943)
    with guestmem.undone_on_error(gd.guest):
        if not 0 <= contents < ring.THING_COUNT:  # (emptied by the party: no list of contents left)
            contents = _new_contents(gd, it, rack_item)
            if contents is None:
                return False
            it = ring.Items(gd)  # (its table read again: the new list in it)
        kind, first = it.thing(contents)
        if kind != game.THING_ITEM:
            return False
        new = bytearray(worldgear.weapon(*worldgear.BONE_POLEARM_1))
        gd.guest.write(gd.ds * 16 + ring.FREE_ITEMS, it.item(item)[game.ITEM_NEXT:game.ITEM_NEXT + 2])
        struct.pack_into("<h", new, game.ITEM_NEXT, first)
        new[game.ITEM_SLOT] = 0xFF
        gd.guest.write(it.items + item * game.ITEM_SIZE, bytes(new))
        gd.guest.write(it.things + contents * 3, struct.pack("<Bh", game.THING_ITEM, item))
        icons.fit(gd, item)
        gd.set_flag(SHIPPED)
    ring.took(item, "Thornwall, for the pens' weapon rack")
    return True
