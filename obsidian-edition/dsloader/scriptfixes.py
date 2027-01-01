"""Bugs in the game's own scripts (GPLDATA.GFF, the GOG release's), mended in the Loader's copy:
a trigger or call re-pointed to the handler it was meant to have, or a check made to read what it
meant to. Found by the OpenDS project (its fix.ds1.deadtriggers and fix.ds1.script-repairs), by
yuan-ti (github.com/CalvinRodo/yuan-ti), which checked them against the GOG file, and by the
Loader's own sweep of the scripts for checks like those; checked here too, each repair applied only where its
script holds the expected bytes (another release, or a script the Loader changed there, is left
as it is).

- Darkhold: story beats re-register some creatures' triggers to script 200 at 909h, a lone exit,
  so the wyvern scene's creature and two in the queen's chamber lose their look text, and the
  portcullis guard no longer fights back when attacked.
- The Lava Rifts: the ranger's re-armed sight trigger points at the hermit's handler (endless
  hermit talk, and a second Iron Necklace).
- Kalinin, when the party struck both groups of his travellers, asked what happened and left no reply to
  give, so the game had to be closed; now the two written for the dead come up.
- Gedron: once the extract is delivered, Linara's talk ends with no menu, so Jasmine's spellbook
  can't come up.
- Checks of the active member's race or sex, or a ranger's flag, read from its combat record,
  which holds none of them, so they always read 0: a halfling isn't greeted as one, nor a woman
  told she is one, nor a thri-kreen hears the bell the mastyrial hears near Demothi's camp.
- Tests asking the wrong question: "not a dwarf or not a halfling" (true of everyone), and a
  class tested as the whole class word, so a multi-class preserver or psionicist fails it; and
  Dagolar's slime book's "magical training", which took fighters and air clerics but not the
  other clerics or druids.
- The ranger's tracking at region 8's bodies: no one counts as a ranger, a ranger's level is
  tested as a bit of its class code, and the roll has to beat the score, not come under it. Now a
  ranger reads the tracks on a d20 under WIS + its level's bonus, for XP.
- The slave pens' sewer grate: hacking its lock off is never offered (the search for a weapon in
  hand stops at once; now it finds a melee weapon in either hand, not a bow, and names that one),
  and a hack that works leaves it shut; one that fails says the weapon breaks, and keeps it (now one that can break, as in a fight, is gone; a metal or magic one
  rings off the grate unharmed); and an attack on it always broke the lock (now a Strength roll,
  as ripping it open has).
- Typos in the text (TEXT_FIXES: the same sweep as Wake of the Ravager's, ravscripts.TEXT_FIXES, every string
  through a dictionary; the dialects, cries and the first letters printed apart are meant and left).
- The Rebel Mindhome's 5000 XP for killing the spiders came again at every talk to their leader;
  now once.
- The Undermountain's fungus grove: a blow at a spider near the hole hung the fungus's next ambush on the one who struck;
  now on the fungus.
- Region 9's messenger (the slaves' rising from the sand) came only if the party left the region
  and came back after the elves had gone; now he comes. The Draj serf left behind on the way to
  region 10 gave a second obelisk gem; now he comes along.
- The slave pens: Pehtucl's ambush at the fountain sent every Arena Guard and Guard in the pens
  after the party, not only the five it makes; now those five (and Pehtucl). And a guard attacked
  in the passage before the fountain, where the party stands, raised the alarm the fountain's
  roar masks in its room; now there too.
- The slave pens' main door: with Mirlon's gem given, Kurzak took the party the way to Pehtucl
  whatever they said at the door, even "Take me to the Arena! I want a fight!"; now only after
  "Let me in! Mirlon sent me." (the reply picked kept in the game's number MIRLON_SENT).
- The arena's tied-up prisoner: telling him your name when he asks "who are you?" only made him
  mumble again, and the reply stayed, so the talk could go round in circles; now the reply goes
  and he pleads for water.
- The slave pens' zombie: its secret door shuts as it dies, and the button in its cell opens it again.
  Each way back into the pens shut it once more, for good: it was drawn open, and the button did
  nothing. Now it shuts once and stays as the button leaves it; a save where it is shut so has it
  open again.
- Alagorn's goodbye offered his wand and the obelisk gem at every visit after he had given them; now he only says goodbye.

ElWardoLoco (Preserver Engine) found these:
- Gedron's Mayor and the Lava Rift hermit announce 4,000 XP without paying it.
- Arant's 7,000 offer, the prisoner's talk, closing a door by Strength and the dome's
  thri-kreen and the guards' surrender compare inside the random command. The Blind One's advice opens the return bluff.
- Teaquetzl's trader rolls a missing piece of armour. The Announcer drops a box he never carried.
- Both compound exits forget the gladiators' sale. The ssurrans now pay once and leave.
  Gedron's master script preserves the villagers' state when the village falls.
- Semyon, Dinos, Gilal, the Trustee and the pens door regain their missing answers.
- A'poss, Zeefram and Tristram have their follow-ups. Tynan remembers what was learned.
- The palace psurlon and Cragg ask why the party seeks the genie.
- The Wind Druid, Tidzio, Mehtar, Chaya, Uskuye, Egrus, the Tari, Theofil,
  Ssovan, Dominy, the First Folk, the Outcast, Kalinin, Demothi and a slave
  regain questions and replies.
- Ssovan's tribe appears when his vision comes true.
- Tynan's diary repeats the failed roll, sparing the book every time.

(The OpenDS fix that starts the final battle's stages without their pause is left out: with the
game's clock running, the stage gate waits its window out as it should.)
"""

from typing import Dict, List, NamedTuple, Sequence, Tuple

from . import gpl


class Repair(NamedTuple):
    script: int  # GPL chunk
    at: int  # offset in it
    was: bytes
    now: bytes  # (a different length from WAS: run from after the script's end, the bytes at AT a jump there)
    what: str
    relocate: Tuple[int, ...] = ()  # offsets in NOW of addresses written from its own start


# The jump: the command that ends a WHILE's loop (its address a big-endian word below 8000h), as the
# Loader's other script changes jump (pensasks.GOTO); the game's scripts have no other plain jump
JUMP, EXIT = 0x64, 0x31
RETURN = 0x19  # (a called routine's end, back to the script that called it; EXIT ends them all)

def _through_71(field: int) -> str:
    """The active member's FIELD as the scripts read a class or level: through its combat record's
    field 71, the character's own record (race 20, sex 21, the flags word 17)."""
    return "b18025" + "0247" + f"{field:02x}"

TEST, IF, ELSE, ENDIF, PRINT, TAKE = 0x18, 0x3E, 0x3F, 0x67, 0x4F, 0x5C
TALK = 115  # (the window a character's words are printed in; the story's own is 98)
ACTOR = ("var", 0x89, 0x25)  # the character acting
READ_LANGUAGES = 7  # (the thief skills' eighth: game.READ_LANGUAGES)


def read_languages_test() -> bytes:
    """A test of the character acting's read languages (the scripts' skill check, which rolls it with the
    Loader's INT adjustment: DSCLOG's PROBE_BELT, DSCLOG2's BELT_SITE), no bonus: the story's writing a
    thief may read (the user's ask, 2026-11-30)."""
    return gpl.encode_op((TEST, [("expr", ["(", ("op", gpl.Op(0, gpl.DO_ACTION, [
        ("n", gpl.ACTION_SKILL), ACTOR, ("n", READ_LANGUAGES), ("n", 0)])), ")"])]))


def flow(*parts) -> Tuple[bytes, Tuple[int, ...]]:
    """Commands (bytes) with jump markers: ("label", NAME) marks a place, (code, NAME) a command CODE (IF,
    ELSE, JUMP) to it; the addresses from the code's start and their places (a Repair's relocate). A
    number for NAME is an address of the script's own, left as it is."""
    out, labels, holes = bytearray(), {}, []
    for part in parts:
        if isinstance(part, tuple) and part[0] == "label":
            labels[part[1]] = len(out)
        elif isinstance(part, tuple):
            code, to = part
            out.append(code)
            if isinstance(to, int):
                out += to.to_bytes(2, "big")
            else:
                holes.append((len(out), to))
                out += b"\0\0"
        else:
            out += part
    for at, name in holes:
        out[at:at + 2] = labels[name].to_bytes(2, "big")
    return bytes(out), tuple(at for at, _ in holes)


def say(*texts) -> bytes:
    """PRINT commands in the story's window (98): a string each, or a field or variable term."""
    return b"".join(gpl.encode_op((PRINT, [("n", 98), ("str", t) if isinstance(t, str) else t])) for t in texts)


def talk(text: str) -> bytes:
    """A PRINT of a character's words, in the window of whoever talks."""
    return gpl.encode_op((PRINT, [("n", TALK), ("str", text)]))


# Printed: a wait for a click, then the box cleared
WAITS = b"".join(gpl.encode_op((PRINT, [("n", 98), ("var", 0x86, n)])) for n in (2, 3))
TRUE, FALSE = gpl.encode_op((TEST, [("n", 1)])), gpl.encode_op((TEST, [("n", 0)]))


# The sound of a quest's experience, which script 74's reward routine plays just before it pays (the sequel's is 221)
QUEST_SOUND = gpl.encode_op((0x5D, [("n", 53)]))


def _slime_book_thief() -> Tuple[bytes, Tuple[int, ...]]:
    """Dagolar's slime book (GPL 56 at 125h): with no magical training, a thief who reads languages reads it
    too, its own words in place of "with his magical training" (on at 1A7h, the passage); else the game's
    "having no magical training". The test after it, the game's IF at 134h, gets the answer."""
    return flow(bytes.fromhex("18e2b18025024711dd019fe1d98f00"), (IF, "skill"), TRUE, ("label", "skill"),
                (ELSE, "end"), read_languages_test(), (IF, "unread"),
                say("and, with a thief's knowledge of old scripts and strange tongues, is able to decipher the "
                    "writing on the page! "), (JUMP, 0x1A7), ("label", "unread"), (ELSE, "end"), FALSE,
                ("label", "end"), bytes((ENDIF,)))


def _grate_hack_fails() -> Tuple[bytes, Tuple[int, ...]]:
    """A hack at the sewer grate that fails: a weapon that can break "breaks against the grate" and
    is gone (the game's said so and kept it); one that can't rings off it unharmed. What can break
    is the game's rule for a weapon breaking in a fight (Game.item_breaks): wood, bone, stone or
    obsidian (its type's +8, low 4 bits 0 to 3) with no plus, no spell and not its type's 80h. The
    weapon is the one the search found in the right hand (2Ch), its holder the one hacking (local
    big number 37). IF jumps to its ELSE, ELSE to its ENDIF, written from the detour's start."""
    weapon = ("field", 0x802C, [72])
    material = ("field", 0x802C, [4, 8])  # (field 4, the item's type, leads to the type's record)
    magic = gpl.encode_op((TEST, [("expr", [
        "(", ("field", 0x802C, [15]), "!=", ("n", 0), ")", "or",
        "(", ("field", 0x802C, [0]), ">", ("n", 0), ")", "or",
        "(", material, "<", ("n", 0), ")", "or",
        "(", "(", material, "&", ("n", 15), ")", ">", ("n", 3), ")"])]))
    rings = gpl.encode_op((PRINT, [("n", 98), ("str", " rings off the grate, unharmed. ")]))
    breaks = (gpl.encode_op((PRINT, [("n", 98), ("str", " breaks against the grate. ")]))
              + gpl.encode_op((TAKE, [("n", 1), weapon, ("var", 137, 37), ("n", 9999)])))
    if_at = len(magic)
    else_at = if_at + 3 + len(rings)
    endif_at = else_at + 3 + len(breaks)
    code = (magic + bytes((IF,)) + else_at.to_bytes(2, "big") + rings
            + bytes((ELSE,)) + endif_at.to_bytes(2, "big") + breaks + bytes((ENDIF,)))
    return code, (if_at + 1, else_at + 1)


_FAILS, _FAILS_RELOCATE = _grate_hack_fails()

# Balkazar's dismissal of a vrock (GPL 162): the sound and the puff at its square, and its going
_DISMISS_SHOW = bytes.fromhex("5d8f3b" "228f11e28c1f201be189218922")
_DISMISS = bytes.fromhex("5e892800ff8f638f638f00")
# The same going in three more scripts: a puff (its picture's number, then its square), and the noted one off the map
_TAKE_NOTED = _DISMISS
_PUFF_WHERE_IT_STOOD = b"\x22\x8f\x11\xe2\x8c\x1f%c%c\xe1\x89\x21\x89\x22"
_PUFF_AT_THE_BOOK = bytes.fromhex("228f11e28c1f2070e18f0e8f41")

# Pehtucl's ambush at the fountain (GPL 145 at E7Dh, the slave pens): his guards, made at his
# square (command 25h: kind, how many, x, y, ...; the game's makes each of a number in turn, the
# same routine for each), then hunt orders (08h), a no-orders handler (6Fh: GPL 74 at 100) and a
# sight trigger (1Bh: GPL 74 at 89, range 5), each given to a kind (-90 Arena Guard, -293 Guard,
# -37 Pehtucl): every creature of that kind in the region, so the pens' other guards came from
# across the map. Now each guard is made alone and the orders go to the one just made (local big
# number 40, as the game's other scripts give a new creature its orders: GPL 10, 52, 57); Pehtucl's
# by his kind as before (the pens hold one -37, him)
CREATE, HUNT, NO_ORDERS, SIGHT = 0x25, 0x08, 0x6F, 0x1B
MADE = ("var", 137, 40)  # (the creature command 25h made last)
AMBUSH = ((-90, 4), (-293, 1))  # (kind, how many: the game's)
AMBUSH_HANDLERS = (100, 74), (89, 74)  # (place, script) of the no-orders handler and the sight trigger


def _orders(who) -> bytes:
    (idle_at, idle), (sight_at, sight) = AMBUSH_HANDLERS
    return (gpl.encode_op((HUNT, [who])) + gpl.encode_op((NO_ORDERS, [("n", idle_at), ("n", idle), who]))
            + gpl.encode_op((SIGHT, [("n", sight_at), ("n", sight), who, ("n", 5)])))


def _ambush() -> Tuple[bytes, bytes]:
    """(the game's bytes at GPL 145's E7Dh, to EDBh; the ambush's guards hunting alone)."""
    where = (("var", 137, 33), ("var", 137, 34))  # (Pehtucl's square: command 09h on him, at E7Ah)

    def create(kind: int, count: int) -> bytes:
        return gpl.encode_op((CREATE, [("n", kind), ("n", count), *where, ("n", 6), ("n", 1)]))
    was = bytes.fromhex("259100" "5a8f04892189228f068f01" "259101258f01892189228f068f01"
                        "0891005a" "08910125" "08910025"
                        "6f0064004a91005a" "6f0064004a910125" "6f0064004a910025"
                        "1b0059004a91005a8f05" "1b0059004a9101258f05" "1b0059004a9100258f05")
    now = b"".join(create(kind, 1) + _orders(MADE) for kind, count in AMBUSH for _ in range(count))
    return was, now + _orders(("n", -37))


_AMBUSH_WAS, _AMBUSH_NOW = _ambush()


def _guavas_left() -> Tuple[bytes, Tuple[int, ...]]:
    """What Pehtucl does with the guavas the talker had no room for (his script's own number 0 counts them): each other
    pack takes what it can, and any still left are laid at the talker's feet, new ones, with a line of the narrator's."""
    left, guava, new = ("var", 0x82, 0), ("n", -31031), ("n", 9999)
    any_left = gpl.encode_op((TEST, [("expr", [left, ">", ("n", 0)])]))
    parts: list = []
    for member in range(4):  # (things 0 to 3 of the map: the party. The talker's full pack takes none again)
        given = ("op", gpl.Op(0, 0x39, [left, guava, ("n", member), new]))
        parts += [any_left, (IF, f"none {member}"), gpl.encode_op((0x16, [("expr", ["(", left, "-", given, ")"]), ("var", 2, 0)])),
                  ("label", f"none {member}"), bytes((ENDIF,))]
    parts += [any_left, (IF, "done"), bytes((0x2A,)),
              say("Your packs are full, so the guavas you can't carry stay on the ground. ", ("var", 0x86, 2), ("var", 0x86, 3)),
              gpl.encode_op((0x09, [ACTOR])),  # (where the talker stands, for the DROP)
              gpl.encode_op((0x25, [guava, left, ("var", 0x89, 0x21), ("var", 0x89, 0x22), ("n", 6), ("n", 0)])),
              ("label", "done"), bytes((ENDIF,))]
    return flow(*parts)


_GUAVAS_NOW, _GUAVAS_AT = _guavas_left()

# GPL 137 at FB5h: a guard (or Pehtucl) attacked within the fountain's room (x 54-80, y over 73)
# doesn't raise the alarm, "the roar of the fountain masks his voice"; the ambush is at its south
# edge (Pehtucl stops at 60,94), and the party, following him, stands in the passage west of the
# room's wall (x 53-55, y 92-95), so a fight there raised it. Now the passage too, from the wall
# at x 40-41 (y over 90)
X, Y = ("var", 137, 33), ("var", 137, 34)
FOUNTAIN_ROOM = (53, 81, 73)  # (x over, x under, y over: the game's)
FOUNTAIN_PASSAGE = (41, 81, 90)


def _zone(x_over: int, x_under: int, y_over: int) -> list:
    return ["(", X, ">", ("n", x_over), ")", "and", "(", X, "<", ("n", x_under), ")", "and",
            "(", Y, ">", ("n", y_over), ")"]


_FOUNTAIN_WAS = bytes.fromhex("18e28921d98f35e1d5e28921da8f51e1d5e28922d98f49e1" "3e1081")
_FOUNTAIN_NOW = (gpl.encode_op((TEST, [("expr", ["(", *_zone(*FOUNTAIN_ROOM), ")", "or",
                                                  "(", *_zone(*FOUNTAIN_PASSAGE), ")"])]))
                 + _FOUNTAIN_WAS[-3:])  # (its IF, to the alarm, kept)

# GPL 137 at A79h: the sewer grate's hack looks for the weapon to hack with among the leader's
# things: the first in the weapon hand (an item's field 85, its slot +11h, = 3), a bow too ("hacks
# the lock off with his Bow"). Now the first in either hand (3, or 10 the other) that is a melee
# weapon, as the user asked; none, no hack is offered. The scripts can't read an item's type (no
# field leads to it, 2026-11-11), only its kind (field 72, the item's +00h: minus the object it
# was made from, which items of a kind share), so the test leaves out every kind held in a hand
# whose type isn't a melee weapon (+00h without 1: bows, slings, chatkchas, shields, the Storm
# Ring), the game's and the Loader's (its magic items: Skycutter, Dunesong, the Fine Bow, Gutterward, Windlash)
HELD, KIND = ("field", 0x802B, [85]), ("field", 0x802B, [72])
NOT_MELEE = (-31010, -30016, -2748, -2646, -2644, -2596, -2594, -2586, -2533, -2498, -1604, -1189, -1039,
             -1020, -1017, -1016, -1015, -1010)
_MELEE_WAS = bytes.fromhex("18e2b1802b0155d78f03e1" "3e0a8f")
# what the game does on finding it (the flag at 14:3 set, command 41h naming it 2Ch: the item the
# search copied to 2Bh), then out of the search's loop at once, to its RETURN (A96h): the game
# went round again first, and the loop's next step copied the next item over the found one (the
# 2026-11-01 test's "hacks the lock off with his Bow" for the axe in hand)
_FOUND, _SEARCH_DONE = bytes.fromhex("168f018e03" "41892b"), 0xA96
_MELEE_NOW = gpl.encode_op((TEST, [("expr", [
    "(", "(", HELD, "==", ("n", 3), ")", "or", "(", HELD, "==", ("n", 10), ")", ")",
    *[t for kind in NOT_MELEE for t in ("and", "(", KIND, "!=", ("n", kind), ")")]])])) + _MELEE_WAS[-3:] + \
    _FOUND + bytes((JUMP,)) + _SEARCH_DONE.to_bytes(2, "big")

# The game's number (read with var 87h, set with var 7; a save keeps 200, the scripts use 0-136)
# keeping which reply the party gave at the pens' main door: 1 "Mirlon sent me", 0 a fight
MIRLON_SENT = 137

# The arena's prisoner told the party's name: the talk's flag 6 off (16h: 0 to 8Eh 06), then his
# "Uuunh.... I'm so thirsty... help me!" in his portrait's window (the game's PRINT at script 5's 6D8h)
PRISONER_NAME_NOW = ("168f008e06" "4f00739205abd7aeed0b972e5c824a7da839ef41d3469e5cfa795cb9720d19767041b72a1400c0")

# The zombie's cell in the pens. The cell door (object 2147) has an idle handler from the breeze on (137
# at 177Ah): the zombie gone, it shuts the secret door west (four squares) and says so. It asked only flag
# 317, which the pens' master script clears at every way in (GPL 74 at 251), so it shut the door again
# after the button had opened it (flag 516); and the button does nothing with 516 set.
ZOMBIE_DOOR, DOOR_SQUARES = -2147, ((81, 53), (82, 53), (81, 54), (82, 54))
DOOR_SHUT_TOLD, DOOR_OPENED = 317, 516
IDLE = 0x6F  # (place, script, object): what the object does with nothing to do


def _zombie_door():
    """The three repairs: the handler, its end, and the button."""
    def is_flag(number, value):
        return gpl.encode_op((TEST, [("expr", ["(", ("var", 141, number), "==", ("n", value), ")"])]))

    opened = b"".join(gpl.encode_op((gpl.DO_ACTION, [("n", action), ("var", 137, 39), ("n", x), ("n", y)]))
                      for action in (11, 13) for x, y in DOOR_SQUARES)  # (to walk through, to see through: the button's)
    done = gpl.encode_op((IDLE, [("n", 0x182D), ("n", 137), ("n", ZOMBIE_DOOR)]))  # (a lone exit: never again)
    now, relocate = flow(is_flag(DOOR_OPENED, 1), (IF, "shut"), opened, done, (JUMP, 0x182B),  # (the ends of the script's own IFs)
                         ("label", "shut"), bytes([ENDIF]), is_flag(DOOR_SHUT_TOLD, 0), (IF, 0x182B))
    yield Repair(137, 0x178A, bytes.fromhex("18e2cd013dd78f00e1" "3e182b"), now,
                 "the zombie's secret door: open again once the button has opened it", relocate)
    told = bytes.fromhex("168f01cd013d")  # (317 set)
    yield Repair(137, 0x1824, told, told + done, "the zombie's secret door: shuts only once")
    now, relocate = flow(is_flag(DOOR_OPENED, 0), (IF, "open"), (JUMP, 0x1967),
                         ("label", "open"), say(" presses the button, but nothing happens. ", ("var", 134, 2), ("var", 134, 3)),
                         (JUMP, 0x1AE6))
    yield Repair(137, 0x195B, bytes.fromhex("18e2cd0204d78f00e1" "3e1ae6"), now,
                 "the button of the zombie's secret door: a word when the door is open already", relocate)


# The Sand Oasis' seed (GPL 109). Every other end of the talk prints its two last things (text 134's 3 and
# 2, which let the box close); the No of "Do you plant the seed?" went straight to the question's own
# end, so the box stood there and nothing could be done but end the game.
def _seed_kept() -> Repair:
    closing = b"".join(gpl.encode_op((PRINT, [("n", 98), ("var", 134, last)])) for last in (3, 2))
    now, relocate = flow((IF, "no"), (JUMP, 0x804), ("label", "no"), closing, (JUMP, 0xA40))
    return Repair(109, 0x801, bytes.fromhex("3e0a40"), now, "the Sand Oasis' seed: No closes the talk", relocate)


# Gedron consumes bit 8 on arrival. Keep the debt separately in the next unused
# Karas bit, even if the party visits Gedron before collecting. Fighting Karas
# also sets 8, so only a peaceful exit with the offer accepted earns the price.
SOLD = 2048
_KARAS = ("var", 135, 51)


def _karas(op, mask):
    return gpl.encode_op((0x16, [("expr", ["(", _KARAS, op, ("n", mask), ")"]), ("var", 7, 51)]))


def _sell():
    agreed = gpl.encode_op((TEST, [("expr", [
        "(", ("var", 141, 358), ")", "and", "(", "(", _KARAS, "&", ("n", 9), ")", "==", ("n", 1), ")"])]))
    # Both exits already test 1024 and XOR it away immediately afterwards.
    return flow(agreed, (IF, "gone"), _karas("|", SOLD), ("label", "gone"), bytes([ENDIF]), _karas("|", 8))


def _payment():
    def tell(line):
        return gpl.encode_op((PRINT, [("n", 115), ("str", line)]))

    owed = gpl.encode_op((TEST, [("expr", ["(", _KARAS, "&", ("n", SOLD), ")", ">", ("n", 0)])]))
    bought = bytes.fromhex("18cd0165")
    return flow(owed, (IF, "normal"), _karas("^", SOLD),
                tell("We have the gladiators. Here are your 5,000 ceramic pieces."),
                bytes.fromhex("0c1388"),  # add money
                bought + bytes.fromhex("d78f00"), (IF, "paid"),
                tell(" Take the statue piece, too."),
                # GPL 88:99h, get the party leader's square and drop one piece.
                bytes.fromhex("098925 259107db8f01892189228f068f00 168f01cd0165"),
                ("label", "paid"), bytes([ENDIF]),
                # End the talk, close the death counter (E39h), send the band to Limbo.
                say(("var", 134, 2), ("var", 134, 3)),
                bytes.fromhex("1600ff874a 168f00cd0166 5e91005400ff8f638f638f00 31"),
                ("label", "normal"), bytes([ENDIF]), bought)


_SALE, _SALE_ADDR = _sell()
_PAY, _PAY_ADDR = _payment()
_MASTER = (Repair(3, 0x24F, bytes.fromhex("16e28733de0100e18734"), bytes.fromhex("16e28734de0100e18734"),
                  "Gedron: keep Wyrmias's state when the village falls"),
           # (a watched square's last number: whose step counts, 0 the leader's, 1 any member's, 2 anybody's)
           Repair(13, 0xAA, bytes.fromhex("688f008f41012500098f02"), bytes.fromhex("688f008f41012500098f00"),
                  "Region 13: the way out in the west asks at the leader's step alone"),
           Repair(41, 0x35D, bytes.fromhex("6a8f708f1b8f038f010bc500898f02"), bytes.fromhex("6a8f708f1b8f038f010bc500898f00"),
                  "The arena's gate: \"Enter the arena?\" at the leader's step alone"),
           Repair(44, 0x108, bytes.fromhex("6a8f258f008f038f010cec00a28f02"), bytes.fromhex("6a8f258f008f038f010cec00a28f00"),
                  "Region 44: the way out in the north asks at the leader's step alone"))

# The guards share the surrender roll between meetings. Only the return menu's
# missing answer (local flag 27, on with the advice) adds two to the roll.
_BLUFF = gpl.encode_op((TEST, [("expr", [
    "(", ("op", gpl.Op(0, 0x52, [("n", 4)])), ")", "+", "(", ("var", 142, 27), "*", ("n", 2), ")",
    ">", ("n", 2)])]))

# Kurzak's arena call (495) can be active when the party comes for Mirlon.
# Finish the call as usual (136 = 10), but go straight to the greeting at 7ED.
_MIRLON_GREETING, _GREETING_PLACES = flow(
    gpl.encode_op((TEST, [("expr", ["(", ("var", 135, MIRLON_SENT), "==", ("n", 1), ")", "or",
                                    "(", ("var", 141, 498), "==", ("n", 1), ")"])])),
    (IF, "arena"), (JUMP, 0x7E7), ("label", "arena"), bytes([ENDIF]), bytes.fromhex("178788"))

# The stalker pen's button sets 518. The search trigger only remembered finding it (519).
_STALKER_SEARCH = bytes.fromhex("18e28920d78f00e1")
_AFTER_BUTTON, _BUTTON_PLACES = flow(
    gpl.encode_op((TEST, [("expr", [("var", 141, 518), "==", ("n", 1)])])),
    (IF, "search"), bytes([EXIT]), ("label", "search"), bytes([ENDIF]), _STALKER_SEARCH)

# One-Eye leads the way to the gate (GPL 93) and turns back when the party is more than eight squares behind. Each time he
# asked "Keep in sight..." again, nine times on one walk (played, 2026-12-28). Once answered he only comes back, and
# goes on. The number is the pens' door's: every reply there sets it before Kurzak reads it, and he looks for a 1.
ONE_EYE_ANSWERED = 2
_ONE_EYE_AGAIN, _ONE_EYE_PLACES = flow(
    gpl.encode_op((TEST, [("expr", ["(", ("var", 135, MIRLON_SENT), "==", ("n", ONE_EYE_ANSWERED), ")"])])), (IF, "ask"),
    (JUMP, 0x10CF), ("label", "ask"), bytes((ENDIF,)), bytes.fromhex("548f1b"))
_ONE_EYE_GOES = gpl.encode_op((0x16, [("n", ONE_EYE_ANSWERED), ("var", 7, MIRLON_SENT)])) + bytes.fromhex("6f0000000091000b")

# A cell's door is one object shut (2147) and the next open (2148), and both ask what to do: opened by a knock, it was
# still sturdy and locked (played, 2026-12-28). The other doors' talk (460h) asks the same of its own.
_OPEN_DOOR, _OPEN_DOOR_PLACES = flow(
    bytes.fromhex("18e28c20b1802701008f01e1d78f00"), (IF, "shut"), say("The door is already open. "),
    bytes.fromhex("4f00628602" "4f00628603" "31"), ("label", "shut"), bytes((ENDIF,)), bytes.fromhex("168f008e03"))

SLIPS = (
    Repair(141, 0x66B, bytes.fromhex("178788"), _MIRLON_GREETING, "Kurzak's greeting for Mirlon", _GREETING_PLACES),
    Repair(137, 0x1C54, _STALKER_SEARCH, _AFTER_BUTTON, "the stalker pen's open door", _BUTTON_PLACES),
    Repair(138, 0x6A8, bytes.fromhex("168f008e03"), _OPEN_DOOR, "the haunted cell's open door", _OPEN_DOOR_PLACES),
    Repair(93, 0x1026, bytes.fromhex("548f1b"), _ONE_EYE_AGAIN, "One-Eye asks once", _ONE_EYE_PLACES),
    Repair(93, 0x10CF, bytes.fromhex("6f0000000091000b"), _ONE_EYE_GOES, "One-Eye goes on"),
    # Thanking the Skull Elder ends the submenu. The caller at 432 already asks the next question.
    Repair(122, 0x105C, bytes.fromhex("1318d0"), bytes.fromhex("64105f"), "the Skull Elder asks once"),
    # Insert the awards just after the print, retaining the following command.
    Repair(69, 0xF94, bytes.fromhex("168f018d89"), QUEST_SOUND + bytes.fromhex("217ffe0fa0 168f018d89"),
           "Gedron alliance XP"),
    Repair(79, 0x940, bytes.fromhex("4f00628602"), QUEST_SOUND + bytes.fromhex("217ffe0fa0 4f00628602"),
           "Lava Rift hermit XP"),
    Repair(84, 0x19A9, bytes.fromhex("18e28c528f09da8f03e1"), bytes.fromhex("18e28c528f09e1da8f03"),
           "Arant: accept 7,000 three times in ten"),
    Repair(138, 0x56B, bytes.fromhex("188c528f1eda8203"), bytes.fromhex("18e28c528f1ee1da8203"),
           "Strength to close the door"),
    Repair(185, 0x664, bytes.fromhex("398f018927910408270f"), bytes.fromhex("398f018927910428270f"),
           "Teaquetzl trader: brigandine leg armour"),
    Repair(5, 0x705, bytes.fromhex("18e28c528f01da8f01e1"), bytes.fromhex("18e28c528f01e1da8f01"),
           "Prisoner: roll before comparing"),
    Repair(164, 0x266, bytes.fromhex("188c52e28f05e1da8f02"), bytes.fromhex("18e28c528f05e1da8f02"),
           "Dome: roll for the thri-kreen before comparing"),
    Repair(215, 0x4AE, bytes.fromhex("18e28c528f04d98f02e1"), _BLUFF, "Balkazar's guards: surrender roll"),
    Repair(215, 0xF5A, bytes.fromhex("188d2a3e0f6067"), bytes.fromhex("16e28d2ae18e1b"),
           "Blind One: open the return bluff with his advice"),
    # The inner ELSE destroys the diary. Keep the original first roll (0..20)
    # and take the section-only branch on a successful fresh d20 against DEX.
    Repair(163, 0x176, bytes.fromhex("18b180260118da8200"), bytes.fromhex("18e28c528f13e1dab180260118"),
           "Tynan: a second chance to save the diary"),
    Repair(80, 0x79C, bytes.fromhex("16e28733dd8f08e18733"), _SALE, "Karas: compound exit", _SALE_ADDR),
    Repair(95, 0xF90, bytes.fromhex("16e28733dd8f08e18733"), _SALE, "Karas: other exit", _SALE_ADDR),
    Repair(88, 0x22, bytes.fromhex("18cd0165"), _PAY, "Ssurrans: pay for the gladiators once", _PAY_ADDR),
    # DROP only releases a carried item. The Announcer has no box in his inventory.
    Repair(108, 0x6FF, bytes.fromhex("2f8f0191042b91005b"), bytes.fromhex("0991005b 2591042b8f01892189228f068f00"),
           "Announcer: place the money box at his feet"),
    # Lukyan, Teaquetzl's lore master (GPL 40), freed of the bandits or after the war: "Who are you?" and "What are you doing?"
    # were switched on without their words (strings 0 and 1), so the lines were empty (found with issue 2078). The routines
    # that put the words in go first.
    Repair(40, 0x1741, bytes.fromhex("168f018e03"), bytes.fromhex("131129168f018e03"), "Lukyan freed of the bandits: who are you"),
    Repair(40, 0x1BC, bytes.fromhex("168f018e03"), bytes.fromhex("131129168f018e03"), "Lukyan after the war: who are you"),
    Repair(40, 0x1C2, bytes.fromhex("168f018e04"), bytes.fromhex("13177c168f018e04"), "Lukyan after the war: what are you doing"),
)

def _flag(number, value=1, *, local=True):
    return bytes((0x16, 0x8F, value)) + gpl.encode_expr(("var", 142 if local else 141, number))


def _answers(script, at, old, what, *enable, remember=None):
    """Keep SSI's assignment. Enable these choices only when its line has run."""
    was = _flag(*old)
    now = was + b"".join(_flag(n) for n in enable)
    if remember is not None:
        now += _flag(remember, local=False)
    return Repair(script, at, was, now, what)


def _prisoner():
    # Case 1 is the only introduction which asks whether we plan to escape.
    # Select both answers before the SWITCH, without moving its case labels.
    was = _flag(11)
    now, relocate = flow(was, bytes.fromhex("188201d78f01"), (IF, "end"),
                         _flag(14), _flag(15), ("label", "end"), bytes([ENDIF]))
    return Repair(5, 0xA6B, was, now, "Semyon: plans for escape", relocate)


def _gilal():
    # The new answer calls the same cry at 8E3h a second time. Consume
    # the escape question on entry so the cry can't nest another menu.
    was = bytes.fromhex("130903")
    now, relocate = flow(bytes.fromhex("188e06"), (IF, "end"), _flag(6, 0), was,
                         ("label", "end"), bytes([ENDIF]))
    return Repair(140, 0x8FF, was, now, "Gilal: open the pain menu once", relocate)


def _tribe():
    # State 2 enters this branch once. State 3 goes straight to 386h.
    # Leave the approach from the north and the centre of the camp open.
    was = bytes.fromhex("168f038742")
    now = was + b"".join(gpl.encode_op((0x25, [("n", a) for a in (-241, 1, x, y, 6, 0)]))
                         for x, y in ((32, 41), (39, 44), (33, 45)))
    return Repair(160, 0x2C6, was, now, "Ssovan: tribesmen return from the hunt")


def _after(script, at, was, extra, what):
    return Repair(script, at, was, was + extra, what)


def _known(local, global_flag):
    """Copy an existing story flag to a menu choice on this visit."""
    return gpl.encode_op((0x16, [("var", 141, global_flag), ("var", 14, local)]))


def _keep_choice(script, at, local, what):
    # MENU returns here *after* running the answer. Preserve the flag set
    # by that answer until its follow-up consumes it or exits the dialogue.
    keep = gpl.encode_op((0x16, [("var", 142, local), ("var", 14, local)]))
    return Repair(script, at, _flag(local, 0), keep, what)


def _new_ruler():
    # The prince is here for trade. GPL 202:171 checks whether the queen
    # (-40) is dead. His presence alone doesn't establish succession.
    once = bytes.fromhex("7a877c8f02")
    now, relocate = flow(once, bytes.fromhex("18e28c0f910028e1d98f02"), (IF, "end"),
                         _flag(25), ("label", "end"), bytes([ENDIF]))
    return Repair(196, 0x15A7, once, now, "First Folk: the new ruler", relocate)


def _after_the_army():
    # Egrus waits for Draj's army until the party has met him. With the army already beaten (138, set after the last
    # battle) he still said that it was coming (#2056). He has one thing to say then, and goes as he always does (702h).
    sit = bytes.fromhex("228f1089278f058f00")
    now, relocate = flow(sit, gpl.encode_op((TEST, [("var", 141, 138)])), (IF, "end"), talk(
        "Draj's soldiers ran right past me, heading home! I left Teaquetzl because I thought the army would kill "
        "everyone. How do I go back now? "), (JUMP, 0x702), ("label", "end"), bytes([ENDIF]))
    return Repair(107, 0x51C, sit, now, "Egrus: the army already beaten", relocate)


def _genie():
    # The outer question loops, but "Who sent you?" is a single MENU.
    # 403 is Dwyer's introduction (claiming he sent you is a bluff).
    # 402 is the gate psurlon's actual request. Dwyer's follow-up replaces
    # both senders with the two purposes, so ask it on the inner menu.
    yield _after(167, 0xB2, _flag(2), _known(5, 403) + _known(6, 402),
                 "Palace: name a sender already met")
    yield _after(167, 0x4F9, _flag(8), bytes.fromhex("6403fa"),
                 "Palace: answer why Dwyer sent you")
    # Finish the curse reply at the same decision as handing it over.
    yield _after(167, 0x588, bytes.fromhex("4f00739205e9a30f45883cefea835eedfdd703"),
                 bytes.fromhex("13067c"), "Palace: proceed or refuse after the curse")

    # The second refusal sets 4, but both "proceed" paths skipped it
    # and returned to "Why are you here?" after granting passage.
    ask = bytes.fromhex("18e28c38e1")
    yield Repair(167, 0x6DB, ask, _flag(4) + ask, "Palace: leave after agreeing to proceed")

    # The history menu sets 34 on entry. Only the burial question
    # clears it (140F), and leaving the menu sets 37 (1D1D).
    # Claiming the genie for the psurlons still clears 15 at 814.
    purpose = ("expr", [("var", 141, 402), "or", ("var", 141, 403), "or",
                        "(", ("var", 142, 37), "and", "(", ("var", 142, 34), "==", ("n", 0), ")", ")"])
    yield _after(168, 0x34D, _flag(10), gpl.encode_op((0x16, [purpose, ("var", 14, 15)])),
                 "Cragg: free the city")
    # SSI ends the opening with 7 but the purpose loop watches 14.
    # Preserve 613 and set the same refusal/reconsideration state as 76B.
    # Acceptance already sets 611 and the outer script remembers it in 614.
    yield _after(168, 0x100F, _flag(613, local=False), _flag(612, local=False) + _flag(14),
                 "Cragg: refuse the psurlons")
    yield _after(168, 0x10D2, _flag(611, local=False), _flag(14),
                 "Cragg: finish the coffin bargain")


MORE_ANSWERS = (
    *_genie(),
    _answers(12, 0xFBC, (15, 0), "Wind Druid: the riding hook", 20),
    Repair(34, 0x134, _flag(2, 0), _flag(2), "Tidzio: introduce the party over dinner"),
    _answers(37, 0x4B7, (6, 0), "Mehtar: the villagers' fate", 8),
    # 19 means the apology has been heard. It used to be required
    # to offer it at all. Don't offer it again on the two rebukes.
    Repair(39, 0xCD1, bytes.fromhex("188e13"), bytes.fromhex("188e13d78f00"), "Chaya: offer friendship"),
    Repair(39, 0x1044, bytes.fromhex("188e13"), bytes.fromhex("188e13d78f00"), "Chaya: consume the apology"),
    Repair(39, 0x1114, bytes.fromhex("188e13"), bytes.fromhex("188e13d78f00"), "Chaya: no repeated apology"),
    _keep_choice(43, 0x41D, 5, "Uskuye: keep the criticism"),
    _keep_choice(201, 0xD94, 22, "Outcast: who kills the folk"),
    _answers(107, 0x7B1, (0, 0), "Egrus: why here", 7),
    _after_the_army(),
    _answers(115, 0x223, (0, 1), "Tari: decline the first grain trade", 8),
    _answers(153, 0x1FF, (3, 1), "Theofil: give his name", 4),
    _answers(160, 0x199A, (1, 0), "Ssovan: the dust devil after his vision", 35),
    _answers(189, 0x1902, (13, 0), "Dominy: caravans at the well", 19),
    _new_ruler(),
    _answers(208, 0xCEB, (16, 1), "Kalinin: missing women", 17),
    # Both groups of his travellers struck by the party and all dead: the only opening of his that turned no reply on, so
    # the talk stood there for ever (played 2026-12-30). SSI's two replies for the dead, as the opening after it has.
    _after(208, 0xC87, bytes.fromhex("4f00739205afa30f441a30f0e197765c883465e595fa0060"), _flag(15) + _flag(16),
           "Kalinin: what happened to everyone"),
    _answers(214, 0xA86, (11, 1), "Demothi: the wagon train", 15),
    _answers(216, 0x48A, (4, 1), "Slave: offer help after seeing the whip", 6),
)


RESTORATIONS = (
    *MORE_ANSWERS,
    _prisoner(), _tribe(),
    _answers(138, 0x808, (4, 1), "Shout from the side with a handle", 7),
    _answers(139, 0x5BC, (7, 1), "Dinos: escapes", 16),
    _answers(139, 0x15C2, (22, 1), "Dinos: Merzol", 23),
    _gilal(),
    Repair(140, 0x90D, _flag(13, 0), _flag(13), "Gilal: ask about the pain"),
    _answers(146, 0x2B3, (2, 1), "Trustee: why the villages are doomed", 3),
    _answers(146, 0x86E, (11, 0), "Trustee: somewhere to rest", 15),
    _answers(147, 0x4B5, (2, 1), "Freed Trustee: other prisoners", 7),
    _answers(147, 0x883, (8, 1), "Freed Trustee: the Alliance and Draj", 9, 10),
    _answers(1, 0xD5, (1, 1), "A'poss: introduce the speaker", 0),
    # Gedron's well: a look from more than 3 squares ended without a word, and its place is counted from one side: from the
    # north-east, right beside its rim, the party is 4 off (playtest 2026-12-27). 6 now, from every side.
    Repair(71, 0x1AB8, bytes.fromhex("8f03"), bytes.fromhex("8f06"), "Gedron: the well from every side"),
    # "How can I free you?" and "What do I have to do to free you?" stood in one menu, with one answer. The second,
    # which leads on to the scroll, follows once he has told what the crystal is, or at once with it in hand.
    Repair(1, 0xE4, _flag(4), _flag(4, 0), "A'poss: one way to ask how"),
    _answers(1, 0xFF, (6, 1), "A'poss: the crystal in hand", 4),
    _answers(1, 0x32D, (9, 0), "A'poss: where the crystal went", 4),
    _answers(1, 0x53C, (3, 0), "A'poss: heard his account of betrayal", remember=287),
    _answers(1, 0x120D, (24, 0), "A'poss: the princess's wishes", 25),
    _answers(64, 0x8F1, (8, 0), "Zeefram: the three people in the temple", 15, 16, 17),
    _answers(64, 0xBC5, (15, 0), "Zeefram: heard about his master", remember=660),
    _answers(170, 0x4E9, (11, 1), "Tristram: ask her to follow", 19),
    _answers(170, 0x836, (19, 0), "Tristram: why she must be carried", 20),
    # Keep the diary's capture flag and Tynan's memory together.
    Repair(163, 0x8C2, _flag(596, local=False), _flag(596, local=False) + _flag(661, local=False),
           "Tristram: remember her capture"),
    # Also check the original capture bit, as Tynan does at 1E8Fh.
    # This covers saves in which GPL 163 has already removed Tristram.
    Repair(190, 0x161A, bytes.fromhex("18e28d03d6cd0295e1d78f00"), bytes.fromhex("18e28d03d6cd0295d6cd0254e1d78f00"),
           "Tynan: use Tristram's capture state for 661"),
    _answers(190, 0x1806, (32, 0), "Tynan: heard how to enter the crystal", remember=662),
)


def _quest_talks():
    # Both clearances send the workers off at once. Call their unused conversation
    # before the walk, even if the last guard's death still counts as combat.
    pending = [("var", 141, 135), "and", "(", ("var", 141, 483), "==", ("n", 0), ")",
               "and", "(", ("var", 141, 484), "==", ("n", 0), ")"]
    for script, at, move in ((148, 2217, "1c0001004a9100618f0a"), (153, 2344, "3c8f3d8f02910061")):
        was = bytes.fromhex(move)
        yield Repair(script, at, was, bytes.fromhex("1406ed0080") + was, "Hot Springs: speak before leaving")

    # 1773 was called only behind contradictory tests of 485. Return to the
    # clearing script (19h), keeping its own award and departure orders.
    face = bytes.fromhex("548f1a")
    here = ("op", gpl.Op(0, 0x80, [ACTOR, ("n", -97)]))
    now, places = flow(gpl.encode_op((TEST, [("expr", pending + ["and", "(", "(", here, ")", "<", ("n", 999), ")"])])),
                       (IF, "end"), face, (0x13, 1952), bytes.fromhex("4f00738602 4f00738603"),
                       ("label", "end"), bytes((ENDIF, 0x19)))
    yield Repair(128, 1773, face, now, "Hot Springs: invite the freed workers", places)

    # An older save may already have cleared the springs with workers still there.
    was = bytes.fromhex("18cd01e5d78f013e00e1")
    now, places = flow(gpl.encode_op((TEST, [("expr", [("var", 141, 485), "and"] + pending)])),
                       (IF, "old"), (JUMP, 1811), ("label", "old"), bytes((ENDIF,)), was)
    yield Repair(128, 63, was, now, "Hot Springs: ask workers still on the map", places)
    # Only the two invitations enable the destination menu. Goodbye and dismissal
    # already sent them away and must not reset the loop with no choices left.
    now, places = flow(bytes.fromhex("188e09"), (IF, "end"), (0x13, 2264), ("label", "end"), bytes((ENDIF,)))
    yield Repair(128, 2096, bytes.fromhex("1308d8"), now, "Hot Springs: ask where only after an invitation", places)

    # The award is another script's, and coming back from it clears the local flags (0D0BEh): without this the
    # destination menu came again with no replies, and the game stopped (played 2026-12-27).
    was = bytes.fromhex("140087004a")
    yield Repair(128, 2740, was, was + _flag(0), "Hot Springs: the talk ends after an answer")

    # The chief's first menu still offers local 23 when all the questions are gone.
    topics = bytes.fromhex("18e28e00d68e01d68e16d68e11d68e15d68e13d68e24")
    empty = bytes.fromhex("e1d78f003e02b9")
    yield Repair(125, 663, topics + empty, topics + bytes.fromhex("d68e17") + empty,
                 "Warren Chief: count the rescue offer")
    # GPL 120 dispatches a return before the rescue to 1438. Replay the original
    # greeting only if neither acceptance nor refusal was recorded.
    was = bytes.fromhex("18cd01ca3e05f4")
    freed, accepted, refused, lost = (("var", 141, f) for f in (449, 479, 480, 426))
    test = gpl.encode_op((TEST, [("expr", ["(", freed, "or", accepted, "or", refused, "or",
                                           lost, ")", "==", ("n", 0)])]))
    now, places = flow(test, (IF, "old"), (JUMP, 35), ("label", "old"), bytes((ENDIF,)), was)
    yield Repair(125, 1438, was, now, "Warren Chief: recover an unanswered offer", places)


# The next two unused Karas bits (arantnight.AWAY is 4096): the west and the east false dome, sprung or disarmed.
WEST_DOME, EAST_DOME = 8192, 16384


def _spent_domes():
    TRAPPED, ORDINARY = -2028, -2025
    COLUMN = ("var", 137, 33)  # (what 9h finds: the domes stand at 17 and 65)
    west = [COLUMN, "<", ("n", 40)]

    def test(*parts):
        return gpl.encode_op((TEST, [("expr", list(parts))]))

    def marked(bit):
        return ["(", _KARAS, "&", ("n", bit), ")", ">", ("n", 0)]

    # MAS 6 sends every touch of a false dome to 1271: look and attack name it in N39 (field 32807), both picks in N40.
    by_hand = test(("field", 32807, [72]), "==", ("n", TRAPPED))
    column = (by_hand, (IF, "tool"), bytes.fromhex("098927"), ("label", "tool"), (ELSE, "found"),
              bytes.fromhex("098928"), ("label", "found"), bytes((ENDIF,)))
    mark = (*column, test(*west), (IF, "east"), _karas("|", WEST_DOME), ("label", "east"), (ELSE, "marked"),
            _karas("|", EAST_DOME), ("label", "marked"), bytes((ENDIF,)))

    # A disarmed or sprung dome is only marked here, and turned at its next touch: the ambush loads the area's things
    # again as the script ends, and the dome would have its trap back. Another binding for its kind (the game's own
    # way) would change its neighbour too, and leave the picks as they were.
    now, places = flow(*mark)
    yield Repair(164, 1526, bytes.fromhex("6603ea00a49107ec 6d029500a49107ec"), now,
                 "Gem Fields: a disarmed dome is spent", places)
    square = bytes.fromhex("098925")
    now, places = flow(*mark, square)
    yield Repair(164, 1784, square, now, "Gem Fields: a sprung dome is spent", places)

    # The game's own way: look and pick of the whole kind rebound once one is sprung, so its neighbour hid its trap.
    now, places = flow((JUMP, 1915), bytes(13))
    yield Repair(164, 1899, bytes.fromhex("6603ea00a49107ec 6d029500a49107ec"), now,
                 "Gem Fields: the other dome keeps its trap", places)

    def turn(thing):
        return gpl.encode_op((0x16, [("n", ORDINARY), ("field", thing, [72])]))

    was = gpl.encode_op((0x16, [("field", 32805, [26]), ("var", 2, 3)]))
    now, places = flow(
        *column, test("(", "(", *west, ")", "and", "(", *marked(WEST_DOME), ")", ")", "or",
                      "(", "(", COLUMN, ">", ("n", 40), ")", "and", "(", *marked(EAST_DOME), ")", ")"),
        (IF, "trapped"), by_hand, (IF, "pick"), turn(32807), (JUMP, 1002),
        ("label", "pick"), bytes((ENDIF,)), turn(32808), (JUMP, 1),
        ("label", "trapped"), bytes((ENDIF,)), was)
    yield Repair(164, 1271, was, now, "Gem Fields: a spent dome is an ordinary one", places)


# The elven slavers lead the party to their pen, and from it to their leader, and call "Escaping slaves! Get them!" once it
# is 10 squares behind (8). They walk at the computer's speed: 4.5 to 8 seconds of standing still in the untouched game, and
# under 4 now (12 of 12 captives lost in the playtests of 2026-12-27). 25 squares, a distance the game uses too, give them back.
# (18 on the second walk, 23 squares long from end to end: at 25 the leader's scene began with the party still in the pen.)
SLAVERS_LEAD = tuple(Repair(script, at, bytes.fromhex(was), bytes.fromhex(was[:-2]) + bytes([squares]), f"slavers_lead_{script}")
                     for script, at, was, squares in ((46, 0x1A8, "1c029c005e89268f0a", 25), (94, 0x76D, "1c029c005e892c8f08", 18)))

# The arena's gate (GPL 3): with a foe left alive out of the party's sight, so no fight on, a step there did nothing
# and nothing said why. 8: a bout's foes are out and one is alive (16, "Step forward, into the arena!", is set before the
# first bout, so with it a new party's first step brought the words); 11: this trip's bouts are won.
def _gate_stays_shut() -> Repair:
    was = bytes.fromhex("18e28d0bd78f01e1d5e28920d78f00e1")  # (won, and no fight on)
    waits = gpl.encode_op((TEST, [("expr", ["(", ("var", 141, 8), "==", ("n", 1), ")", "and", "(", ("var", 141, 11), "==", ("n", 0), ")",
                                            "and", "(", ("var", 137, 32), "==", ("n", 0), ")"])]))
    said = b"".join(gpl.encode_op((PRINT, [("n", 98), text])) for text in (
        ("str", "The gate stays shut. Something is still alive out on the sand!"), ("var", 134, 2), ("var", 134, 3)))
    now, relocate = flow(waits, (IF, "won"), b"\x2A", said, ("label", "won"), bytes([ENDIF]), was)
    return Repair(3, 0x73E, was, now, "the arena's gate says why it stays shut", relocate)


def _heard_awards() -> Tuple[Repair, ...]:
    """The quests whose own award (21h: the party, the amount) paid without the sound, unlike the reward routine's
    (GPL 74 at 87h) and the other awards of their kind: it plays just before the experience
    (the user's, 2026-12-30), so that the windows of a new level don't hold it back."""
    awards = tuple(
        Repair(script, at, was, QUEST_SOUND + was, f"the reward's sound: {what}")
        for script, at, amount, what in (
            (62, 0x16DC, 20000, "Draj's army beaten"), (66, 0x12B0, 4000, "Cragg laid to rest"), (68, 0xB6F, 1000, "Linara's book"),
            (75, 0x3BD, 2000, "the magera's healing"), (76, 0x1449, 2000, "the captive in Wyrmias' house"), (91, 0xAA, 4000, "the oasis cleared"),
            (97, 0x11E, 2000, "Karas's men go home"), (97, 0x1DF1, 1000, "Arant gives up"),
            (97, 0x1EEB, 2000, "Karas's men go home, Arant gone"), (100, 0x888, 4000, "the fire elementals' summoner beaten"),
            (101, 0x4C0, 4000, "the genie's keeper"))
        for was in [gpl.encode_op((0x21, [("n", 32766), ("n", amount)]))])
    pause = bytes.fromhex("4f00628602")
    return awards + (
        # The oasis cleared the other way asks for 52, which no other script plays: a slip for 53
        Repair(92, 0x110B, bytes.fromhex("5d8f34"), bytes.fromhex("5d8f35"), "the reward's sound: the oasis cleared, its slip"),
        # The flames' own sounds follow the award at once, so here it comes with the words
        Repair(47, 0x102A, pause, pause + QUEST_SOUND, "the reward's sound: the flames put out"))


# A shop clears the talk's box when it closes, so a script that says nothing after it leaves the menu under an
# empty one. Of the game's traders only Kel, in the Elven Caravan, was left so: sold out, he buys (GPL 25).
KEL_BUYS = "Bring me anything strange you find. I'll always have a buyer for it."
_KEL_SHOP = bytes.fromhex("2491006b15")  # (his shop, object 107, and the reply's return)

REPAIRS = SLIPS + SLAVERS_LEAD + (_gate_stays_shut(),) + _heard_awards() + RESTORATIONS + tuple(_quest_talks()) + tuple(_spent_domes()) + (
    Repair(25, 0x590, _KEL_SHOP, _KEL_SHOP[:-1] + gpl.encode_op((PRINT, [("n", TALK), ("str", KEL_BUYS)])) + _KEL_SHOP[-1:],
           "Elven Caravan: Kel speaks after buying"),
    # GPL 5 sets global 29 on admission, before he agrees to fight (6).
    # Don't offer the question that sends him looking for an Alliance contact.
    Repair(5, 0xBF0, _flag(20), gpl.encode_op((0x16, [
        ("expr", [("var", 141, 29), "==", ("n", 0)]), ("var", 14, 20)])), "Semyon: already a member"),
    # Global 728: he has given his wand and the obelisk gem. His farewell offered both again all the same (issue 1947)
    Repair(211, 0x5F6, bytes.fromhex("130681"), bytes((JUMP,)) + bytes.fromhex("05f9"),
           "Alagorn: his wand and the obelisk gem aren't offered again"),
    Repair(41, 0x1D, bytes.fromhex("66090900c8"), bytes.fromhex("6600010029"),
           "Darkhold: the wyvern scene's creature keeps its look text"),
    Repair(195, 0x2B, bytes.fromhex("650909"), bytes.fromhex("65033b"),
           "Darkhold: the portcullis guard fights back when attacked"),
    Repair(203, 0x3FE, bytes.fromhex("66090900c8"), bytes.fromhex("66038900cb"),
           "Darkhold: a creature in the queen's chamber keeps its look text"),
    Repair(203, 0x406, bytes.fromhex("66090900c8"), bytes.fromhex("66038900cb"),
           "Darkhold: another creature in the queen's chamber keeps its look text"),
    # The edge to the ssurran camp says so whoever walks it: before Hototo's band is met Dagger's then never comes
    # for the slave they gave the party, who stays drugged. After, the flag is set already
    Repair(80, 0x20B, bytes.fromhex("168f01cd0152"), gpl.encode_op((0x16, [("var", 0x8D, 338), ("var", 14, 9)])),
           "Messenger Route: Dagger still comes for the slave after a walk to the ssurran camp"),
    # The grate's line waits for a click, as the game's others: the experience box came over it at once
    Repair(137, 0x3E6, bytes.fromhex("4f00629205420c"), bytes.fromhex("4f00629205420c") + WAITS,
           "the slave pens: 'You have escaped from the slavepens' stays to be read"),
    # The two buttons' lines are the narrator's: they kept the face of whoever was last talked to
    Repair(137, 0x1908, bytes.fromhex("18e28c8089268927e1d98f04" "3e1952"),
           bytes.fromhex("2a" "18e28c8089268927e1d98f04" "3e1952"),
           "the slave pens: the zombie's button has the narrator's box"),
    Repair(137, 0x1AE8, bytes.fromhex("18e2cd0206d78f00e1" "3e1bad"), bytes.fromhex("2a" "18e2cd0206d78f00e1" "3e1bad"),
           "the slave pens: the stalker pen's button has the narrator's box"),
    # He takes 0 less "the price" from the purse, but reads that from a number of another kind, always 0
    Repair(65, 0x805, bytes.fromhex("7f85018200"), bytes.fromhex("7f85018500"),
           "the Salt Oasis: Toonuu takes the price agreed on for his salt"),
    Repair(100, 0x684, bytes.fromhex("1b00560064"), bytes.fromhex("1b01bd0064"),
           "the Lava Rifts: the ranger keeps his own sight trigger, not the hermit's"),
    Repair(68, 0xAA, bytes.fromhex("13134e"), bytes.fromhex("1300d1"),
           "Gedron: Linara's talk goes on to her menu after the extract"),
    # The Wand of Metal Detection never pointed anywhere: it measured from itself (object 39), which lies in a pack and
    # has no place on the map (0, 0). The metal found is 40 and whoever uses the wand 38. Mended, its four tests of which
    # way the metal lies are wrong too: the scripts reckon left to right, so "x > y + 2" is "(x > y) + 2", true of any x;
    # south and north are the wrong way round; one of the two margins starts at 111 for 0. Turned round they need no
    # brackets: "y + 2 < x"
    Repair(85, 0x143, bytes.fromhex("18e28c808927892ce1da8f06"), bytes.fromhex("18e28c8089268928e1da8f06"),
           "the Wand of Metal Detection measures from its user to the metal"),
    Repair(85, 0x15F, bytes.fromhex("098927168921"), bytes.fromhex("098926168921"),
           "the Wand of Metal Detection takes its user's place, not the wand's"),
    Repair(85, 0x229, bytes.fromhex("16006f8205"), bytes.fromhex("1600008205"),
           "the Wand of Metal Detection: metal far to the north or south has its west or east margin"),
    Repair(85, 0x27A, bytes.fromhex("188202d98200d18205"), bytes.fromhex("188200d18205da8202"),
           "the Wand of Metal Detection names west only for metal to the west"),
    Repair(85, 0x291, bytes.fromhex("188202da8200d28205"), bytes.fromhex("188202d18205da8200"),
           "the Wand of Metal Detection names east only for metal to the east"),
    Repair(85, 0x2A8, bytes.fromhex("188203d98201d18204"), bytes.fromhex("188203d18204da8201"),
           "the Wand of Metal Detection names south only for metal to the south"),
    Repair(85, 0x2C0, bytes.fromhex("188203da8201d28204"), bytes.fromhex("188201d18204da8203"),
           "the Wand of Metal Detection names north only for metal to the north"),
    # Its searches are written "(how far) < 8 or (how far) < 8", which left to right is "(near, or how far) < 8": one of
    # two metals close by was never found without the other. Each test in its own brackets
    *(Repair(85, at, bytes.fromhex(f"18e28c80892691{a}e1da8f08d6e28c80892691{b}e1da8f083e{end:04x}"),
             bytes.fromhex(f"18e2e28c80892691{a}e1da8f08e1d6e2e28c80892691{b}e1da8f08e13e{end:04x}"),
             f"the Wand of Metal Detection finds either of two metals ({at:X}h)")
      for at, a, b, end in ((0x44C, "7564", "7553", 0x46E), (0x478, "056b", "7553", 0x49A), (0x6C7, "0441", "7924", 0x6E9),
                            (0x6F4, "03f6", "040c", 0x716), (0x721, "040d", "040e", 0x743), (0x74E, "049f", "08ec", 0x76B))),
    # Checks that read a field the record they read has none of, so always 0 (yuan-ti's, and the
    # Loader's own sweep of the scripts for more). A lengthened test takes its branch along to
    # where it runs, so the branch follows it there as in the game's.
    Repair(31, 0x3B, bytes.fromhex("18b180250114d78f063e0077"),
           bytes.fromhex(f"18{_through_71(0x14)}d78f063e0077"),
           "a halfling hears the halfling's greeting meant for one"),
    Repair(31, 0x254, bytes.fromhex("17b180250114"), bytes.fromhex(f"17{_through_71(0x14)}"),
           "the halfling's insult names the race of the one it's said to"),
    Repair(42, 0x121E, bytes.fromhex("18b180250115d78f023e1232"),
           bytes.fromhex(f"18{_through_71(0x15)}d78f023e1232"),
           "a woman hears 'no woman would think of fighting Draj!'"),
    Repair(42, 0x154C, bytes.fromhex("18b180250115d78f023e1561"),
           bytes.fromhex(f"18{_through_71(0x15)}d78f023e1561"),
           "a woman's purse is 'her purse'"),
    Repair(80, 0x8D7, bytes.fromhex("18e2b180250114d78f08e13e0942"),
           bytes.fromhex(f"18e2{_through_71(0x14)}d78f08e13e0942"),
           "a thri-kreen hears the bell from Demothi's camp that the mastyrial hears"),
    Repair(203, 0x101B, bytes.fromhex("18b180250114da8f083e1043"),
           bytes.fromhex(f"18{_through_71(0x14)}da8f083e1043"),
           "a thri-kreen asked for help is told 'your help', not 'the help of any humanoid'"),
    # Tests that ask the wrong question: "not a dwarf or not a halfling", true of everyone, where it
    # means neither ("bother someone your own size", or "someone else" to the small); a class bit
    # tested as the whole word (== 80h, == 100h), so a preserver or psionicist with another class
    # never boasts of scrying the haystack or reading the man's thoughts (now `& bit > 0`, as the
    # game's other tests of a class read)
    Repair(44, 0x2F9, bytes.fromhex("18e2b18025024714d88f02e1d6e2"),
           bytes.fromhex("18e2b18025024714d88f02e1d5e2"),
           "someone small isn't told to 'go bother someone your own size'"),
    *(Repair(142, at, bytes.fromhex(f"18b18025024711d7{bit:04x}3e{back:04x}"),
             bytes.fromhex(f"18e2b18025024711dd{bit:04x}e1d98f003e{back:04x}"),
             f"the haystack: a {who} with another class may still claim to have {how}")
      for at, bit, back, who, how in ((0x14B0, 0x80, 0x14C2, "preserver", "scried it"),
                                      (0x14C3, 0x100, 0x14D5, "psionicist", "read his thoughts"))),
    # Dagolar's slime book (region 27h, by his jars of slime and glyph circle): "magical training"
    # tested the class bits against 417 (1A1h: psionicist, preserver, fighter and the air cleric
    # alone), most likely a slip for 415 (19Fh: every cleric, druid, preserver and psionicist); and without it a
    # thief who reads languages reads it too (the user's ask, 2026-11-30: a cleric or the like could read it
    # already, so nothing in the story comes sooner than it might)
    Repair(56, 0x125, bytes.fromhex("18e2b18025024711dd01a1e1d98f00"), _slime_book_thief()[0],
           "Dagolar's slime book: read with magical training by a cleric, druid, preserver or psionicist, or by a "
           "thief with read languages", relocate=_slime_book_thief()[1]),
    # The ranger's tracking (region 8's bodies): a ranger is the flags word's bit, its ranger level
    # the class whose code is 13 to 16 (the game's tests a bit of the class code), and the roll
    # comes under the score (the game's over it)
    Repair(210, 0x5FD, bytes.fromhex("18e28c20b1802601110200e13e0742"),
           bytes.fromhex("18e28c20b180260247110200e13e0742"),
           "the ranger's tracking: a ranger is found"),
    *(Repair(210, at, bytes.fromhex(f"18e28c20b180260247{f:02x}0200e13e{back:04x}"),
             bytes.fromhex(f"18e2b180260247{f:02x}d98f0ce1d5e2b180260247{f:02x}da8f11e13e{back:04x}"),
             f"the ranger's tracking: a ranger's level in its {n} class counted")
      for at, f, back, n in ((0x60C, 0x23, 0x0621, "first"), (0x622, 0x24, 0x0637, "second"),
                             (0x638, 0x25, 0x064D, "third"))),
    Repair(210, 0x6CC, bytes.fromhex("188204dae28c528f14e1"), bytes.fromhex("18e28c528f14e1da8204"),
           "the ranger's tracking: the roll succeeds under the score"),
    # The slave pens' sewer grate: hacking at its lock is offered (the game's test of a hack
    # wants 1 where it means 0), says his or her as picking it does, and opens it when it works
    # (half the time: RAND(3) is 0 to 3; always with Bloodwrath, -1576); a weapon it says breaks
    # does, if it's one that can (not metal, not magic)
    Repair(137, 0xA65, bytes.fromhex("18e28c4989258200e1d5e28e03d78f01e1"),
           bytes.fromhex("18e28c4989258200e1d5e28e03d78f00e1"),
           "the sewer grate: hacking its lock off is offered"),
    Repair(137, 0x9E0,
           bytes.fromhex("4f0062920541cfae3c7979f3cdd766cf283461c7af9a0e9a32a0d9bf1eb41bf36641df4f4d08"
                         "3469e68018"),
           bytes.fromhex("4f0062920541cfae3c7979f3cdd766cf283461c7af9a0e9a32a0d9bf1eb41bf36641df4f4d08"
                         "0180" "18b18025024715d78f013e003f4f00629205d1a79a00603f004c4f00629205d1979200"
                         "6067"),
           "the sewer grate: a hack at its lock says his or her", relocate=(51, 64)),
    Repair(137, 0xA79, _MELEE_WAS, _MELEE_NOW, "the sewer grate: a hack wants a melee weapon in hand"),
    Repair(137, 0xA14, bytes.fromhex("4f006292055c8018"),
           bytes.fromhex("4f006292055c80184f00628100168f01cd01f9"),
           "the sewer grate: a hack that works opens it"),
    Repair(137, 0xA31, bytes.fromhex("4f00629205418b965c3af9a0c39f0e9ddcfa20e9a32a0cfcb0f4cab90030"), _FAILS,
           "the sewer grate: a wooden, bone or stone weapon a hack breaks is gone, metal or magic unharmed",
           relocate=_FAILS_RELOCATE),
    # Attacking the grate (its attack trigger, B49h) broke the lock when the grate's field 43 was
    # below 220: a field no record the grate can be has, so 0, and always (yuan-ti's). Now the
    # Strength roll ripping it open has (AA6h: RAND(30) < STR), so "fails to damage the lock" can be
    Repair(137, 0xB5C, bytes.fromhex("18b18027012bda00dc3e0b98"),
           bytes.fromhex("18e28c528f1ee1dab1802501173e0b98"),
           "the sewer grate: an attack breaks its lock on a Strength roll"),
    # Undermountain's fungus grove (script 200): a blow at a spider near the hole wakes the fungus there. The script marks
    # the fungus it has just found (var 40), but hung its next ambush on the one who struck (var 38), a party member: after a
    # save and a new start that ran without end, and each run stopped with BAD GPL EXIT (the playtest of 2026-12-28)
    Repair(200, 0x4D2, bytes.fromhex("1c02f500c689268f19"), bytes.fromhex("1c02f500c689288f19"),
           "the fungus grove's next ambush is the fungus's, not the attacker's"),
    # The Rebel Mindhome (script 204): with the four spiders dead, every talk to the leader
    # ran the thanks and its 5000 XP award again; the first sets flag 695, which nothing read. The
    # award now only while it is 0 (yuan-ti's)
    Repair(204, 0x5C9, bytes.fromhex("1613888710140087004a"),
           bytes.fromhex("18cd02b7d78f003e0014" "1613888710140087004a" "67"),
           "the Rebel Mindhome's 5000 XP for the spiders is given once", relocate=(8,)),
    # Region 9: the messenger's sight trigger (object -1297, GPL 133, "men burst from the ground")
    # is registered by MAS 9 at 63h only if the elves have left (flag 245) when the region loads;
    # they leave during a stay (GPL 58 sets 245 at 1Ah, 99h or CCh), so without leaving and coming
    # back he never came. Where 58 sets the flag, the trigger as MAS 9 registers it, while flag 339
    # is 0 (yuan-ti's; GPL 133 clears -1297's sight triggers first, so two can't run it twice)
    *(Repair(58, at, bytes.fromhex("168f018df5"),
             bytes.fromhex("168f018df5" "18cd0153d78f00" "3e0019" "1b000100859105118f0f" "67"),
             "region 9: the messenger comes once the elves have left", relocate=(13,))
      for at in (0x1A, 0x99, 0xCC)),
    # Region 38's way to region 10 (GPL 60 at CD8h) took the following Draj serf along only within
    # 14: one further behind stayed, without his orders, and talking to him again ran the whole
    # deal and gave a second obelisk gem (-1352). Now within 127 (yuan-ti's, off by default there)
    Repair(60, 0xCD8, bytes.fromhex("18e28c808925910103e1da8f0e"), bytes.fromhex("18e28c808925910103e1da8f7f"),
           "the Draj serf comes along to region 10 however far behind"),
    # The slave pens: Pehtucl's ambush at the fountain hunts the party with its own guards only, and
    # a fight in the passage before the fountain doesn't raise the alarm (above)
    Repair(145, 0xE7D, _AMBUSH_WAS, _AMBUSH_NOW,
           "Pehtucl's ambush: only the guards he calls hunt the party, not every guard in the pens"),
    # His four guavas were given from his own pack: the game took the 4 off the first one's spell number, as off a stack's
    # count, so its box showed Dust Cloud where it still poisons. The four are new ones either way: from no one (9999) now
    Repair(145, 0x5EE, bytes.fromhex("398f049179378925910025"), bytes.fromhex("398f04917937892590270f"),
           "Pehtucl's four guavas: none in his own pack changed"),
    # What didn't fit in the talker's pack he laid down himself (2Fh: the 4 less those given), taken off one guava as off a
    # pile: one fell, of another item's type, or none. Now the others' packs are tried, and what is left are new ones
    Repair(145, 0x60F, bytes.fromhex("2f8200917937910025"), _GUAVAS_NOW, "Pehtucl's guavas that don't fit in the first pack",
           relocate=_GUAVAS_AT),
    # With every pack full, Mehtar and the Warren Chief lay their gift down themselves (2Fh), 1 of it. That is counted off the
    # same word, so they kept the thing and a copy lay on the floor. As many as the word says is the thing itself
    Repair(37, 0x7F0, bytes.fromhex("2f8f0191792d8927"), bytes.fromhex("2f8f7191792d8927"), "the whole fruit laid down"),
    Repair(125, 0xEFB, bytes.fromhex("2f8f01917543910007"), bytes.fromhex("2f8f07917543910007"), "the whole helm laid down"),
    Repair(137, 0xFB5, _FOUNTAIN_WAS, _FOUNTAIN_NOW,
           "the fountain's roar masks a guard's yell in the passage before it too"),
    # Balkazar's summoning in the temple (GPL 162 at 4Fh): for each vrock he dismisses, the script finds
    # the nearest (80h, whose number goes in local big number 40), plays a sound (5Dh) and a puff of smoke
    # (22h, 17) and only then takes number 40 off the map (5Eh). The party has just arrived and steps apart:
    # a step on a trigger square writes the walker's own number in the same place while the puff plays, and
    # the script took that member off for good (the original's too). Now it takes the vrock off as it finds it
    Repair(162, 0x62, _DISMISS_SHOW + _DISMISS, _DISMISS + _DISMISS_SHOW,
           "Balkazar's summoning: only his vrocks are dismissed, never a party member who steps aside"),
    # The same order in three more scripts: the one to go is noted in number 40, a puff plays (22h), and then
    # number 40 is taken off (5Eh). None was seen to take a party member in play; each now goes before its puff
    Repair(49, 0x51C, _PUFF_WHERE_IT_STOOD % (0x1F, 0x47) + _TAKE_NOTED, _TAKE_NOTED + _PUFF_WHERE_IT_STOOD % (0x1F, 0x47),
           "Keldar's end: only the slimes go in the light, never a party member who steps aside"),
    Repair(90, 0xC9B, _PUFF_WHERE_IT_STOOD % (0x20, 0x70) + _TAKE_NOTED, _TAKE_NOTED + _PUFF_WHERE_IT_STOOD % (0x20, 0x70),
           "the druid in the city: only the beasts he summoned go, never a party member who steps aside"),
    Repair(9, 0x109, _PUFF_AT_THE_BOOK + _TAKE_NOTED, _TAKE_NOTED + _PUFF_AT_THE_BOOK,
           "the voice of limitless power: only its figure goes, never a party member who steps aside"),
    # The magera leaders' thanks once Balkazar is dead (GPL 215 at 16A8h, "How can we repay you?"): "You're
    # welcome. Goodbye." and the next menu's "Goodbye." led to the goodbye of the first meeting (0DFCh), where
    # whoever isn't Balkazar's ally hears "You're going nowhere!" and has the whole warren to fight. Now both
    # lead to the talk's own "We'll be here if you need anything in the future." (18A0h)
    Repair(215, 0x176A, bytes.fromhex("0dfc00014a"), bytes.fromhex("18a000014a"),
           "the magera leaders' thanks: a goodbye is no challenge"),
    Repair(215, 0x1804, bytes.fromhex("8e2a86050dfc8e294a"), bytes.fromhex("8e2a860518a08e294a"),
           "the magera leaders' thanks: a goodbye is no challenge (the second menu)"),
    # The Blind One back among the slaves, healed (GPL 7 at 1E9Ch): unless he sees the party near him as he arrives
    # (10h, 8 squares; its answer is 0 or 1) the script left out his speech, gave the experience without a word, and
    # Balkazar's babau attacked. It's now asked for an answer of 2, which never comes, so the speech is always told
    Repair(7, 0x1E9C, bytes.fromhex("18e28c10892589268f08e1d78f00"), bytes.fromhex("18e28c10892589268f08e1d78f02"),
           "the Blind One's speech to the slaves is heard wherever the party stands"),
    # The wall of flames in Dagolar's tunnels (GPL 47): Goburnix walks into them for the party, but only from within
    # 7 squares of them. From farther off he "motions for you to get out of the way", stands still for good (3Ch to his
    # own square, his following gone), and every few seconds (his handler at 0C0Ch) is "still waiting for you to get
    # out of the way", wherever the party goes. Now he walks from as far as 127 squares, in both places
    Repair(47, 0xB46, bytes.fromhex("18e28c80892891050ce1d98f073e0bbe"), bytes.fromhex("18e28c80892891050ce1d98f7f3e0bbe"),
           "the wall of flames: Goburnix walks to it from anywhere in the room"),
    Repair(47, 0xC14, bytes.fromhex("18e28c80892691050ce1d98f073e0c8c"), bytes.fromhex("18e28c80892691050ce1d98f7f3e0c8c"),
           "the wall of flames: Goburnix stops waiting, in a save where he already does"),
    # The slave pens' main door (GPL 137's menu at 1554h): once Mirlon has the gem (flag 512) it
    # offers "Let me in! Mirlon sent me." beside the two asking for a fight, but all three only send
    # for Kurzak, and Kurzak's arrival (GPL 141 at 7EDh) asks flag 512 (or 498, Mirlon coming along,
    # when the door offers only that reply), not the reply: "Come on then, don't stand around" and
    # the way to Pehtucl, even to a party that asked to fight (the user's find, 2026-11-29). Each
    # reply now sets the game's number MIRLON_SENT (1 for Mirlon's, 0 for a fight; the scripts'
    # numbers run to 136), and Kurzak asks that in place of 512
    Repair(137, 0x16CC, bytes.fromhex("548f05"),
           bytes.fromhex(f"168f01{0x87:02x}{MIRLON_SENT:02x}" "548f05"),
           "the pens' door: 'Mirlon sent me' is kept for Kurzak"),
    Repair(137, 0x161A, bytes.fromhex("18cd01f3d78f013e16a0"),
           bytes.fromhex(f"168f00{0x87:02x}{MIRLON_SENT:02x}" "18cd01f3d78f013e16a0"),
           "the pens' door: 'Summon Kurzak! I want to fight!' is kept for Kurzak"),
    Repair(137, 0x160E, bytes.fromhex("168f01cd01fd"),
           bytes.fromhex(f"168f00{0x87:02x}{MIRLON_SENT:02x}" "168f01cd01fd"),
           "the pens' door: 'Take me to the Arena! I want a fight!' is kept for Kurzak"),
    Repair(141, 0x7ED, bytes.fromhex("18e2cd0200d78f01e1d6e2cd01f2d78f01e1"),
           bytes.fromhex(f"18e2c7{MIRLON_SENT:04x}d78f01e1d6e2cd01f2d78f01e1"),
           "Kurzak at the pens' door takes the party to Pehtucl only when told Mirlon sent them"),
    # From OpenDS's triage (docs/ds1-sweep-triage-2026-10-07.md), each site checked in the game's file:
    # The elven slavers' leader (script 46): the first menu ("Who are you?", called from 313h) has
    # "Join us", "hire on" and "purchase slaves", which all return to the caller (the templar's
    # accusation, then the second menu at 58Dh); "Sorry to bother you. Goodbye." alone jumped to 898h,
    # "Guards! Take these strangers to the slave pen!" and the consent question, skipping the
    # accusation. Now to 583h, the menu routine's own return, as the others come back
    Repair(46, 0x57E, bytes.fromhex("0898"), bytes.fromhex("0583"),
           "the elven slavers' leader: Goodbye returns as the other replies do, it doesn't arrest the party"),
    # Undermountain's dark spiders, freed from the entity and following the party: one more than 30 squares behind
    # when it had nothing to do (after a fight, or a jump of the party's) was taken off the map for good. Now it
    # waits where it is, and follows when the party comes near. One that isn't on the map is still "999 away"
    Repair(200, 0x1F, bytes.fromhex("8f1e"), bytes.fromhex("03e6"),
           "the freed dark spiders: one left far behind waits for the party, it isn't gone for good"),
    # The arena's Tied-up Prisoner (Semyon, script 5), before he has had water: his mumble (the routine
    # at 65Eh, one of four at random) can be "I... I... who are you?", which offers the party's name
    # as a reply (flag 6 of the talk's own). That reply (701h) only mumbled again, at random, and
    # never took the flag off as his other one-off replies do theirs, so it stayed in the menu and could
    # bring "who are you?" back, round and round (the user's find, 2026-12-06). Now it takes the flag
    # off and he answers with his plea for water, the game's own line (6D8h)
    Repair(5, 0x701, bytes.fromhex("13065e"), bytes.fromhex(PRISONER_NAME_NOW),
           "the arena's tied-up prisoner: telling him your name doesn't go round in circles"),
    *_zombie_door(),
    _seed_kept(),
)


# Typos in Shattered Lands' text (the scripts' strings through a dictionary, 2026-11-28, as Wake of the
# Ravager's): (script, the command printing it or the menu holding it, the words, the words mended)
TEXT_FIXES = (
    (203, 0x887, "all that I asked!", "all that I asked! "),
    (3, 0x678, "tommorrow", "tomorrow"),
    (26, 0x1F9, "setn me", "sent me"),
    (26, 0x751, "fulfullied his prohecy", "fulfilled his prophecy"),
    (39, 0x8A2, "glady", "gladly"),
    (52, 0x206E, "woudn't", "wouldn't"),
    (53, 0x2EE, "woudn't", "wouldn't"),
    (56, 0xCB, "archane", "arcane"),
    (56, 0x16A, "dicipher", "decipher"),
    (57, 0x35A, "curiousity", "curiosity"),
    (60, 0xA0E, "assualted", "assaulted"),
    (70, 0x10A, "himelf", "himself"),
    (105, 0x10, "dias", "dais"),
    (117, 0x37, "destory", "destroy"),
    (12, 0xAEF, "castl.", "castle."),
    (123, 0x969, "warrrens", "warrens"),
    (123, 0x969, "Where are the flushing tunnels", "Where are the flushing tunnels?"),
    (139, 0x105A, "was the Trustee.", "was the Trustee. "),
    (139, 0x1096, "is the Trustee.", "is the Trustee. "),
    (142, 0x527, "So, You've heard", "So, you've heard"),
    (126, 0x80D, "parchement", "parchment"),
    (135, 0x721, "resorceless", "resourceless"),
    (139, 0x148B, "kepp", "keep"),
    (139, 0x17AB, "fiercly", "fiercely"),
    (156, 0x3C6, "paly", "play"),
    (182, 0x989, "resistence", "resistance"),
    (188, 0x159B, "must chose", "must choose"),
    (189, 0xC48, "seige", "siege"),
    # The gate guard was Zeefram. The party may never have spoken to A'poss.
    (190, 0x513, "wizard A'Poss", "wizard Zeefram"),
    (190, 0xBA5, "sorceror-king's power, he layed", "sorcerer-king's power, he laid"),
    (190, 0x165F, "sorceror", "sorcerer"),
    (212, 0xFA6, "existance", "existence"),
    # The second sweep's (reports/script-bugs-round-two-2026-11-29.md), with a larger word list:
    (32, 0xD9, "Freindly", "Friendly"),
    (181, 0xF25, "Everone", "Everyone"),
    (46, 0x453, "Petucl", "Pehtucl"),
    (213, 0xED9, "Veilled", "Veiled"),
    (63, 0x53E, "Teaqeatzl", "Teaquetzl"),
    (46, 0x139E, "Teaqetzl", "Teaquetzl"),
    (69, 0xF0A, "of out men to Teaqueatzl", "of our men to Teaquetzl"),
    # The third sweep's (2026-12-27, as the sequel's):
    (5, 0x108E, "You must escape the ", "You must escape from "),
    (40, 0xB4C, "I once saw a ", "I once saw an "),
    (51, 0x10AE, "Gobunrix", "Goburnix"),
    (68, 0x709, "complain of", "complain of "),
    (78, 0x8E1, "Drissa", "Dirssa"),
    (92, 0xD3, "Is wasn't", "It wasn't"),
    (120, 0x116, "repay you saving for my", "repay you for saving my"),
    (125, 0x17E9, "the fact the she", "the fact that she"),
    (136, 0x492, "Goodbye,gladiator", "Goodbye, gladiator"),
    (140, 0x1234, "it'll open.", "it'll open. "),
    (162, 0x6DF, "Of course! that's", "Of course! That's"),
    (185, 0x189, "Excuse me, but I have have", "Please excuse me, but I have"),
    (205, 0x5A3, "the fungus groves.", "the fungus groves. "),
    (211, 0x372, "one of the plateaus.", "one of the plateaus. "),
    # Another pass through the talks. In 141 the preceding print ends with a space.
    (40, 0x9AF, "Nevermind about", "Never mind about"),
    (139, 0x382, "Oh, its you", "Oh, it's you"),
    (141, 0x12E7, " Now get moving!", "Now get moving!"),
    (181, 0xC79, "Nevermind, then", "Never mind, then"),
    (186, 0x1655, "to your victory.", "to your victory. "),
    # (what the playthroughs of 2026-12-27 still met)
    (8, 0x484, "for awhile", "for a while"),
    (25, 0x119F, "was gift from", "was a gift from"),
    (27, 0x1504, "who knows were they", "who knows where they"),
    (44, 0x170, "What do want", "What do you want"),
    (150, 0x1B8, "prophesized", "prophesied"),
    (156, 0xC59, "loathe to", "loath to"),
    (172, 0xC83, "Do enjoy", "Do you enjoy"),
    (141, 0x17D5, "  I'm not interested", "  I'm not interested."),
    (172, 0xD92, "a matter fact", "a matter of fact"),
    # (read line by line in the play of 2026-12-28: real words in the wrong place, which no dictionary finds)
    (1, 0x116, "A'poss", "A'Poss"),
    (4, 0x9A6, "The just want", "They just want"),
    (5, 0x1017, "They will ", "They will call "),
    (25, 0x182E, "treasure hordes", "treasure hoards"),
    (26, 0xF4C, "mantel of", "mantle of"),
    (29, 0xBE5, "I was slave merchant", "I was a slave merchant"),
    (34, 0xACC, "The placed reeked", "The place reeked"),
    (40, 0x162A, "adverse", "averse"),
    (41, 0xC7, "bark of tree", "bark of the tree"),
    (42, 0x2B0, "raids on my village.", "raids on my village?"),
    (42, 0x12DB, "go war", "go to war"),
    (42, 0x158D, "badlands north or ", "badlands north "),
    (43, 0xD2C, "Now, It's", "Now, it's"),
    (45, 0x20D, "if you wish?", "if you wish."),
    (48, 0x127A, "extract vengeance", "exact vengeance"),
    (50, 0xF5A, "They're will be", "There will be"),
    (52, 0x13AA, "Why do want", "Why do you want"),
    (54, 0x1C8, "the guard's necklaces", "the guards' necklaces"),
    (54, 0x227, "the guard's necklaces", "the guards' necklaces"),
    (55, 0x7CE, "in unnerving", "is unnerving"),
    (57, 0xA53, "and feel something slimy", "and feels something slimy"),
    (60, 0xC2B, "the others slaves", "the other slaves"),
    (63, 0x11D9, "bound to failure", "bound to fail"),
    (63, 0x8B0, "the visionaries prophecies", "the visionary's prophecies"),
    (63, 0xAB0, "against Draj", "against Draj."),
    (64, 0x8FF, "Where I can find", "Where can I find"),
    (79, 0x147, "rid of\tthem", "rid of them"),
    (79, 0x881, "The bandits commands", "The bandits command"),
    (82, 0xB4F, "I laid buried", "I lay buried"),
    (84, 0x116A, "You aren't thinking", "You weren't thinking"),
    (95, 0xE62, "them you idiot", "them, you idiot"),
    (97, 0x770, "have head of", "have heard of"),
    (97, 0xC42, "get one the likes of", "get the likes of"),
    (102, 0x62F, "astral plain", "astral plane"),
    (103, 0x73C, "out race is", "our race is"),
    (111, 0x6A6, "power come from", "power comes from"),
    (119, 0x3F9, "this offerings", "these offerings"),
    (143, 0xF9D, "affect an escape", "effect an escape"),
    (146, 0x1896, "his gangs", "his gang"),
    (152, 0x6F1, "kill you traitor", "kill you, traitor"),
    (158, 0x6CB, "chiton", "chitin"),
    (162, 0x46F, "inept that", "inept than"),
    (163, 0x5E8, "A'poss", "A'Poss"),
    (163, 0xAB4, "A'poss", "A'Poss"),
    (174, 0x602, "What do think", "What do you think"),
    (180, 0x1178, "silly-whim haven't I", "silly-whim, haven't I"),
    (187, 0x3EB, "What do think", "What do you think"),
    (187, 0x3EB, "about your leader?", "about your leader."),
    (192, 0x85A, "brother, Clikk-tunk!", "son, Clikk-tunk!"),
    (196, 0x8C1, "He is the who walks", "He is the one who walks"),
    (196, 0xA65, "horde", "hoard"),
    (196, 0x1707, "Chee-smak", "Cheee-smak"),
    (199, 0x9DC, "partin gift", "parting gift"),
    (201, 0x156A, "the spider's leader", "the spiders' leader"),
    (210, 0x558, "Tracks head from the southeast to the northeast. ", "Tracks head to the northeast from the "),
    (212, 0xF65, "was created this shield", "created this shield"),
    (212, 0x483, "aren't they.", "aren't they?"),
    (212, 0x4BD, "aren't they.", "aren't they?"),
    (213, 0x1825, "lighting", "lightning"),
    (220, 0xF65, "was created this shield", "created this shield"),
    (220, 0xFA6, "existance", "existence"),
    (220, 0x483, "aren't they.", "aren't they?"),
    (220, 0x4BD, "aren't they.", "aren't they?"),
    (221, 0xF65, "was created this shield", "created this shield"),
    (221, 0xFA6, "existance", "existence"),
    (221, 0x483, "aren't they.", "aren't they?"),
    (221, 0x4BD, "aren't they.", "aren't they?"),
    (222, 0x1825, "lighting", "lightning"),
)


def text_name(script: int, at: int) -> str:
    """A text fix's name, as a copy's SKIP takes it."""
    return f"text_{script}_{at:x}"


def _mended(x, words: str, mended: str, count: list):
    """X (a command's arguments) with WORDS made MENDED in its strings, COUNT[0] the strings changed."""
    if isinstance(x, tuple) and len(x) == 2 and x[0] == "str" and isinstance(x[1], str):
        if words in x[1]:
            count[0] += 1
            return ("str", x[1].replace(words, mended))
        return x
    if isinstance(x, tuple):
        return tuple(_mended(y, words, mended, count) for y in x)
    if isinstance(x, list):
        return [_mended(y, words, mended, count) for y in x]
    if isinstance(x, dict):
        return {k: _mended(v, words, mended, count) for k, v in x.items()}
    return x


def _padded(x, pad: int):
    """X (a command's arguments) with PAD spaces after its last string."""
    done = [False]
    def text(y):
        return isinstance(y, tuple) and len(y) == 2 and y[0] == "str" and isinstance(y[1], str)
    def walk(y):
        if done[0]:
            return y
        if text(y):
            if y[1] == "<name>":
                return y
            done[0] = True
            return ("str", y[1] + " " * pad)
        if isinstance(y, (list, tuple)):
            items = [walk(v) for v in reversed(y)][::-1]
            return items if isinstance(y, list) else tuple(items)
        if isinstance(y, dict):
            vals = {k: walk(y[k]) for k in reversed(list(y))}
            return {k: vals[k] for k in y}
        return y
    return walk(x)


def text_repairs(fixes: Sequence[Tuple[int, int, str, str]], script: int, code: bytes,
                 field_types: bytes = b"", strict: bool = False) -> List[Repair]:
    """FIXES' (TEXT_FIXES' form) for GPL SCRIPT (CODE) as Repair's: each command whole, its strings
    mended (a shorter command padded after its last string unless another print follows; a command with two
    slips has a fix for each). One not found as expected is left out, or with STRICT raises gpl.ScriptError."""
    here: Dict[int, List[Tuple[str, str]]] = {}
    for number, at, words, mended in fixes:
        if number == script:
            here.setdefault(at, []).append((words, mended))
    out = []
    for at, slips in here.items():
        try:
            op = gpl.op_at(code, at, field_types)
            was = gpl.encode_op(op)
            args = op.args
            for words, mended in slips:
                count = [0]
                args = _mended(args, words, mended, count)
                if code[at:at + len(was)] != was or count[0] != 1:
                    raise gpl.ScriptError(f"no {words!r} at {at:X}h")
            now, pad = gpl.encode_op((op.code, args)), 0
            # Padding between consecutive prints would show up as extra spaces in the talk.
            more = op.code == PRINT and code.startswith(bytes((PRINT,)), at + len(was))
            while not more and len(now) < len(was):
                pad += 1
                if pad > 8:
                    raise gpl.ScriptError(f"no string to pad at {at:X}h")
                now = gpl.encode_op((op.code, _padded(args, pad)))
        except gpl.ScriptError:
            if strict:
                raise
            continue
        out.append(Repair(script, at, was, now, text_name(script, at)))
    return out


def repaired(script: int, code: bytes, repairs=None, longest: int = 0) -> bytes:
    """CODE (GPL SCRIPT) with the repairs that fit it (REPAIRS, or Wake of the Ravager's), no longer
    than LONGEST (else the game's: SCRIPT_BUFFER less a margin): one of a different length run from after the
    script's end (after an exit, so a script that ran off its end still stops there), its bytes at AT
    a jump there and exits, and it a jump back."""
    limit = longest or _longest()
    if len(code) > limit:  # (too long already: left as it is, before a jump's 2 bytes could overflow)
        return code
    out, added = bytearray(code), bytearray()
    for r in (REPAIRS if repairs is None else repairs):
        if r.script != script or out[r.at:r.at + len(r.was)] != r.was:
            continue
        if len(r.now) != len(r.was) and len(r.was) < 3:  # (no room there for the jump, 3 bytes)
            continue
        if len(r.now) == len(r.was):
            out[r.at:r.at + len(r.was)] = r.now
            continue
        if not added:
            added.append(EXIT)
        start = len(code) + len(added)
        if start > limit:  # (past the limit: the check below gives the script back unchanged)
            return code
        detour = bytearray(r.now) + bytes((JUMP,)) + (r.at + len(r.was)).to_bytes(2, "big")
        for i in r.relocate:
            detour[i:i + 2] = (int.from_bytes(detour[i:i + 2], "big") + start).to_bytes(2, "big")
        added += detour
        out[r.at:r.at + len(r.was)] = (bytes((JUMP,)) + start.to_bytes(2, "big")).ljust(len(r.was), bytes((EXIT,)))
    if len(out) + len(added) > limit:
        return code
    return bytes(out + added)


def _longest() -> int:
    from .pensasks import LONGEST  # (the longest script the Loader writes)
    return LONGEST


def script_chunks(chunks, out: Dict[Tuple[str, int], bytes]) -> Dict[Tuple[str, int], bytes]:
    """The repaired scripts, each from OUT (the Loader's changes so far) or else CHUNKS (the game's)."""
    changed: Dict[Tuple[str, int], bytes] = {}
    for r in _MASTER:
        key = ("MAS ", r.script)
        code = out.get(key, chunks.get(key))
        if code is not None and (fixed := repaired(r.script, code, [r])) != code:
            changed[key] = fixed
    for script in sorted({r.script for r in REPAIRS} | {t[0] for t in TEXT_FIXES}):
        key = ("GPL ", script)
        code = out.get(key, chunks.get(key))
        if code is not None:
            fixed = repaired(script, code, [r for r in REPAIRS if r.script == script] + text_repairs(TEXT_FIXES, script, code))
            if fixed != code:
                changed[key] = fixed
    return changed
