"""Alagorn tells of the Loader's magic items: Kreenfang and Shadowseeker (arms.py), Gutterknot,
Deepbiter, Windlash, Greenbright and the Searing Blade, the axes, daggers, polearms, bow,
chatkcha and cahulaks, the Warden's Plate, Gutterward and Ironbulwark, the Cloak and Boots of
Elvenkind, the Bracers of Defense, Arrowbane and the Sunking Crown (worldgear.py), the Tome of
Understanding (tome.py), the Lanterns of Continual Light and Continual Darkness (worldgear.py),
Inixhide (npcitems.py), the Rings and Cloak of Protection (ring.py, npcitems.py), and the Grey
Isles' Cloak of Displacement (areas/sl): one story for each kind, whichever of it the party
carries, as the game's own.

Alagorn, the wizard wandering the Painted Badlands, identifies magic items from menus by kind:
magic swords, magic weapons, fruit and wands (script 213); rings, armour, shields, necklaces,
clothes and other items (script 212). Each kind's part sees which of the items he knows the party
carries (a local for each, from a query on the item's picture: the Bloodwrath's is -1576), says
there are none, or shows a menu of those, one reply each; a reply's story clears its local, and
when none is left (a local of the script's: DONE) the menu's loop ends.

With the Loader, Shadowseeker, Greenbright and the Searing Blade join the swords, Kreenfang,
Gutterknot, Deepbiter and Windlash the weapons, Inixhide and the Warden's Plate's four pieces the
armour, Gutterward and Ironbulwark the shields, the Cloak and Boots of Elvenkind, the bracers, Arrowbane, the crown and the cloak of
protection the clothes (where the game has its Helm of Contemplation and Chameleon Gloves), the
rings of protection the rings, and the tome and the two lanterns the other items, by their pictures of their own
(icons.py: without the icons' copy he doesn't know them; the tome's, its object's), each only
with its content switch on. As pensasks.py does, nothing
of the game's script moves: commands of it become jumps (64h) to code put after the script's end,
which jumps back:

- each kind's first test for none carried (the tests just before "none"): the new items' locals
  set too, then the game's tests again, the new items counted in the last: none carried goes on
  to "no magic swords" / "no magic weapons"..., any to where the game's test goes;
- the kind's menu: a copy with the new items' replies after the game's last;
- each of the kind's stories' test for none left: the new items counted too.

The new stories are subroutines, as the game's replies are. The weapons' copy (222) would be
longer than the scripts' buffer with its sixteen stories in it, so their lines are in a script of
their own (TOLD_IN: 224), one part each after a 19h, and each story subroutine calls its part
(14h, as his talk calls each of 212's and 213's parts; the 19h ending the part returns).
"""

import logging
from typing import Dict, List, Optional, Tuple

from . import gpl, icons
from .kalzith import _Script
from .pensasks import GOTO, LONGEST, MENU, TEST
from .tome import MANUAL_OBJECT, TOME_OBJECT

SCRIPT = 213  # Alagorn's
LOCAL_READ, LOCAL_SET = 0x8E, 14
QUERY, PARTY, HAS_PICTURE = 0x33, 32766, 72  # a query on the party's items: picture equal
DONE = 15  # the menu loop's local in script 213 (1: leave it; script 212's is 6)
LOCALS = 16  # (the script's locals)
SET, SAY = 0x16, 0x4F
NOTHING = "  Nothing"  # each menu's last reply, leaving it


class Kind:
    def __init__(self, first_reply: str, none_text: str, items: Tuple[Tuple[str, str], ...],
                 pictures: Optional[Dict[str, List[int]]] = None):
        self.first_reply, self.none_text, self.items = first_reply, none_text, items
        self.pictures = pictures or {}  # (the new areas' items', by name: not in icons.py)


SWORDS, WEAPONS = ("  Darkflame", "It's too bad that you have no magic swords I know about. "), \
    ("  Balkazar's Staff", "I don't see any magic weapons that I know anything about. ")
ARMOUR, CLOTHES = ("  Tanelyv's Armor", "You have no magic armor that I know anything about. "), \
    ("  Belt of Might", "Unfortunately, you have no magic clothes that I know anything about. ")
RINGS, OTHER = ("  Light of Dawn", "However, you have no magic rings that I know anything about. "), \
    ("  Orb of Knowledge", "You have no other magic items that I know anything about. ")
SHIELDS = ("  El's Shield", "You have no magic shields that I know anything about. ")
OTHER_SCRIPT = 212  # (rings, armour, clothes and other items: Alagorn's other menus)
SCRIPT_OF = {SWORDS: SCRIPT, WEAPONS: SCRIPT, RINGS: OTHER_SCRIPT, ARMOUR: OTHER_SCRIPT, SHIELDS: OTHER_SCRIPT,
             CLOTHES: OTHER_SCRIPT, OTHER: OTHER_SCRIPT}
# Scripts 212 and 213 with every story would be longer than the scripts' buffer: 212's clothes, and
# its rings and other items, and 213's weapons are told by copies of them, each with only those
# (the Loader's scripts; Kalzith's 218, Semyon's 219). His talk (script 211) calls each part by its
# place in its script (14h): the call for those parts names the copy instead, its places the same.
TALK = 211
COPY_OF = {CLOTHES: 220, RINGS: 221, OTHER: 221, WEAPONS: 222}
CALL, START = 0x14, 0x19
# ... and the weapons' copy with all its stories in it would still be (12,405 bytes, the
# buffer's LONGEST 11,376): their lines are in a script of their own, each story calling its part
TOLD_IN = {222: 224}
EXIT = 0x31
# What script_chunks left out, and why (a kind's part too long, or not as expected), for the
# Loader to tell: each run starts it afresh
LEFT_OUT: List[str] = []
_log = logging.getLogger(__name__)
# (item, story): the slave pens' two (arms.py)
ARMS = {
    SWORDS: (("Shadowseeker",
              "Shadowseeker! The head guards of the Draj slave pens passed it down. With it in hand, "
              "no slave could hide from them, not even behind magic."),),
    WEAPONS: (("Kreenfang",
               "Kreenfang! A kreen elder blessed this gythka before the hunt. A kreen clutch gives it "
               "to its best hunter."),),
}
# ... the slave pens' people's and the arena prisoner's (npcitems.py, ring.py): Inixhide, and the
# rings and cloak of protection, told of as a kind, as the bracers are (one story for all, as the
# game's own of a kind)
PENS = {
    RINGS: (("Ring of Protection",
             "A Ring of Protection! Apprentices of the old schools made them, before the "
             "sorcerer-kings closed the schools. It turns aside blows and curses alike."),),
    ARMOUR: (("Inixhide",
              "Inixhide! It was cut from the first inix ever broken to the harness. The arena's "
              "monster trainers have passed it down since. Claws turn on it as on no common leather."),),
    CLOTHES: (("Cloak of Protection",
               "A Cloak of Protection! Its weave turns aside blades and spells alike -- only a little, "
               "but a little is often enough."),),
}
# ... and the world's (worldgear.py; the tome, tome.py)
MAGIC = {
    SWORDS: (("Greenbright",
              "Greenbright! True iron, forged in the Green Age. A thousand years of sharpening have "
              "worn it short, and the old magic only grew keener for it."),
             ("Searing Blade",
              "The Searing Blade! Glass from the heart of a fire-mountain, and the clerics of fire "
              "sang their flames into it. Whatever it cuts, it burns."),
             ("Mindshard",
              "Mindshard! A psionicist shaped its blade with her mind, and some of her will stayed in "
              "it. It answers a trained mind better than any sword of its kind."),
             ("Stillwater",
              "Stillwater! Carved from the rib of a beast that drank at the last clear pool in the "
              "Tablelands. Its wielder's thoughts stay calm in a fight."),),
    WEAPONS: (("Gutterknot",
               "Gutterknot! A knot of agafari root with an iron spike through it. Every boss of the "
               "Draj low warrens has beaten his way up with it. Churrr was the last."),
              ("Deepbiter",
               "Deepbiter! A dwarf of the Undermountain cut its head from stone no other pick could "
               "mark. It breaks rock as other picks break earth, and bone more easily still."),
              ("Windlash",
               "Windlash! A desert elf chieftain's son had it made, its cords braided with his own "
               "hair."),
              ("Drakejaw",
               "Drakejaw! Its head was cut from the jaw of a drake, teeth and all. Those teeth never "
               "dull."),
              ("Glasshewer",
               "Glasshewer! Knapped from one flawless block of obsidian. The templars gave it to their "
               "slavers to cut down runaways."),
              ("Headsman",
               "Headsman! True iron, the last axe of the arenas' executioners. It has passed from "
               "champion to champion since."),
              ("Galefang",
               "Galefang! The clerics of the air made it for a guardian of their high places. The wind "
               "sharpens it still."),
              ("Linebreaker",
               "Linebreaker! True iron on a long agafari haft, made for a city's gate guards in the "
               "Green Age. Their gate fell all the same."),
              ("Thornwall",
               "Thornwall! A thri-kreen's polearm, its blade a bone hook as long as a man's arm. The "
               "kreen drag riders from their kanks with them."),
              ("Hayneedle",
               "Hayneedle! A slave of the Draj pens carved it from a mekillot's shin, a little each "
               "night. It hides where nothing else would."),
              ("Nightsliver",
               "Nightsliver! Black glass from the lava rifts, cooled on a moonless night so the fire "
               "stayed in it."),
              ("Dunesong",
               "Dunesong! A desert elf made it of wild kank horn, and its string sings like wind over "
               "the dunes. Its arrows fly true. The elves want it back."),
              ("Skycutter",
               "Skycutter! A thri-kreen's chatkcha of obsidian and crystal, blessed by the clerics of "
               "the air."),
              ("Emberlash",
               "Emberlash! Two blades of fire-mountain glass on a cord of giant's hair. Swung, they "
               "hiss like embers."),
              ("Ironwhirl",
               "Ironwhirl! True iron, two hooked blades on a chain, forged for the guards of a temple "
               "now under the sand. Whirled, it is a wall no blade gets through."),),
    # the Warden's Plate, a piece of its story each: for a save with pieces from before 2026-12-21, when the set
    # moved to Wake of the Ravager
    ARMOUR: (("Warden's Helm",
              "The Warden's Helm! The last Warden, Haldren, held the pass below Draj alone in it for "
              "a day and a night. Dagolar robbed his tomb for it. Put it on, and fear slides off you."),
             ("Warden's Arms",
              "The Warden's Arms! The Wyvern Master's bandits took Haldren's arm pieces from a "
              "caravan and hid them behind a wall only the Serpent Boots can find."),
             ("Warden's Legs",
              "The Warden's Legs! Haldren's squire fled east with them and died on the plateaus where "
              "the wagon trains cross. His chest is there still, among the magera."),
             ("Warden's Chest",
              "The Warden's Chest! Fire flinches from it. Balkazar kept it in his school. Find "
              "the other three pieces, and the Warden's Plate is whole again.")),
    # the magic shields
    SHIELDS: (("Gutterward",
               "Gutterward! Agafari planks sealed with sewer pitch. A warrens boss carried it until "
               "the Tari dragged him into the drains."),
              ("Ironbulwark",
               "Ironbulwark! A whole shield of true iron, from the Green Age. Its weight in metal "
               "would buy a village today.")),
    # the Cloak and Boots of Elvenkind
    CLOTHES: (("Cloak of Elvenkind",
               "A Cloak of Elvenkind! The elves weave them of spider silk and songs for their best "
               "runners. Hood up, its wearer all but vanishes."),
              ("Boots of Elvenkind",
               "Boots of Elvenkind! Soft as a kank's belly and silent on any ground. Their wearer can "
               "walk up behind anyone unheard."),
              ("Bracers of Defense",
               "Bracers of Defense! A wizard can't wear armor and cast, so the clever ones wear these. "
               "They ward the whole body as armor would."),
              ("Arrowbane",
               "Arrowbane! A silver circlet made for a caravan master tired of raiders' arrows. No "
               "common arrow, sling stone or chatkcha can harm its wearer."),
              ("Sunking Crown",
               "The Sunking Crown! Taken from the tomb of a king who ruled before Draj was a city. Its "
               "gold still keeps evil from its wearer."),
              ("Ashen Robe",
               "An Ashen Robe! A preserver's robe, stolen by the defiler of the slave pens and grayed "
               "by the ash of all he drained."),
              ("Veiled Robe",
               "A robe of the Veiled Alliance! It wards its wearer, steadies the mind against magic, "
               "and holds more of a wizard's spells ready than the wizard alone could.")),
    OTHER: (("Tome of Understanding",
             "The Tome of Understanding! The water clerics kept such books from before the "
             "sorcerer-kings. Whoever reads it sees more clearly, for good. Then its pages fall "
             "blank."),
            ("Manual of Quickness in Action",
             "The Manual of Quickness in Action! Work through its drills and you'll be quicker for the rest "
             "of your days. It only teaches one reader, though. The ink goes with the lesson."),
            ("Lantern of Continual Light",
             "A Lantern of Continual Light! A cleric put the spell in it long ago, and it's never gone "
             "out. Caravans used to pay well for one."),
            ("Lantern of Continual Darkness",
             "A Lantern of Continual Darkness! It holds the spell of light, cast backward. Murderers "
             "like these. The dark blinds its owner as well as his victims."),),
}


# ... and the Grey Isles' (areas/sl): each with its identity in the areas' book of item numbers, its picture's
# number known only from there (areas.item_numbers); without its area he has no line for it
ISLES = {
    CLOTHES: (("Cloak of Displacement",
               "A Cloak of Displacement! It bends the light, so you never stand quite where you seem "
               "to. An enemy's first blow cuts empty air, and the rest often go wide."),
              ("Cloak of Arachnida",
               "A Cloak of Arachnida! It's woven from spider silk. Webs and holding spells slide right off, "
               "and poison has a hard time taking hold."),),
    RINGS: (("Ring of Fire Resistance",
             "A Ring of Fire Resistance! The stone came out of a fire-mountain. It drinks in heat, so "
             "flames only singe the one who wears it."),),
    # (the Smoking Mirror: Draj's emblem, and the coward's reflection that strangles him; the Flowery Wars and their
    # stone-edged clubs: Veiled Alliance pp. 39-41)
    WEAPONS: (("Smoking Mirror",
               "The Smoking Mirror! It's Draj's own emblem. A coward who looks in sees a dark shape. They "
               "say it climbs out and strangles him."),
              ("Maca",
               "A Draji maca! Their soldiers swing these in the Flowery Wars. The blades along its "
               "edges are obsidian, and the magic keeps them from breaking."),),
}
AREA_ITEMS = {"Cloak of Displacement": "21/displacement-cloak", "Ring of Fire Resistance": "36/fire-ring",
              "Smoking Mirror": "17/smoking-mirror", "Maca": "17/maca",
              "Cloak of Arachnida": "17/arachnida-cloak"}
# ... and the new areas' of a kind he tells of already
AREA_MORE = {"Cloak of Protection": "17/protection-cloak"}


def kinds(arms: bool = True, magic: bool = True, script: int = SCRIPT, pens: bool = True,
          area_items: Optional[Dict[str, int]] = None) -> Tuple[Kind, ...]:
    """Each kind of the script's with the new items of the switches on, and those of the new areas in
    AREA_ITEMS (each identity's object number)."""
    numbers = area_items or {}
    pictures = {name: [-numbers[identity]] for name, identity in AREA_ITEMS.items() if identity in numbers}
    pictures.update((name, _pictures(name) + [-numbers[identity]]) for name, identity in AREA_MORE.items()
                    if identity in numbers)
    out = []
    for kind in (SWORDS, WEAPONS, RINGS, ARMOUR, SHIELDS, CLOTHES, OTHER):
        if SCRIPT_OF[kind] != script:
            continue
        items = (ARMS.get(kind, ()) if arms else ()) + (PENS.get(kind, ()) if pens else ()) \
            + (MAGIC.get(kind, ()) if magic else ()) + tuple(i for i in ISLES.get(kind, ()) if i[0] in pictures)
        if items:
            out.append(Kind(kind[0], kind[1], items, pictures))
    return tuple(out)


KINDS = kinds()


# (a menu line for items of more than one picture: icons.py's names)
BOOKS = {"Tome of Understanding": TOME_OBJECT, "Manual of Quickness in Action": MANUAL_OBJECT}
PICTURES_OF = {"Ring of Protection": ("Ring of Protection +1", "Pehtucl's Ring of Protection +1"),
               "Bracers of Defense": ("Bracers of Defense", *(f"Bracers of Defense AC {ac}" for ac in (9, 8, 5, 4, 2))),
               "Cloak of Protection": ("Cloak of Protection +1",)}


def _pictures(name: str) -> List[int]:
    """The item's pictures of its own, as an item has them (negative): icons.py's, or the
    object's of the tome and the manual."""
    if name in BOOKS:
        return [-BOOKS[name]]
    return [icons.PICTURES[n] - 0x10000 for n in PICTURES_OF.get(name, (name,))]


def _picture(name: str) -> int:
    return _pictures(name)[0]


def _carried(name: str, pictures: Optional[Dict[str, List[int]]] = None) -> tuple:
    """The party carries an item of the name's pictures (as the game's queries; of more than one,
    any of them: "or", as the game's own tests join queries)."""
    queries = [("op", gpl.Op(0, QUERY, [("n", PARTY), 77, 80, [(HAS_PICTURE, 4, ("n", p))]]))
               for p in (pictures or {}).get(name) or _pictures(name)]
    if len(queries) == 1:
        return queries[0]
    out: list = []
    for q in queries:
        out += (["or"] if out else []) + ["(", q, ")"]
    return ("expr", out)


# A menu with more items than the script's locals hold (the game's six weapons, the loop's own, and
# the new ones) keeps the rest in the Loader's flags from FLAGS on (the game's run to 755, the
# Loader's own 756-783, a save keeps 808), set afresh each time the part starts, as the locals are.
# A slot: a local's number, or a flag's negated.
FLAGS = 784
FLAG_SET, FLAG_READ = 13, 141


def _read(slot: int) -> tuple:
    return ("var", LOCAL_READ, slot) if slot >= 0 else ("var", FLAG_READ, -slot)


def _set(slot: int) -> tuple:
    return ("var", LOCAL_SET, slot) if slot >= 0 else ("var", FLAG_SET, -slot)


def _zero(slots: List[int]) -> tuple:
    out: list = []
    for n in slots:
        out += (["and"] if out else []) + ["(", _read(n), "==", ("n", 0), ")"]
    return ("expr", out)


def _locals(expr) -> Optional[List[int]]:
    """The locals an "all of these are 0" test names, or None for another test."""
    if not (isinstance(expr, tuple) and expr[0] == "expr"):
        return None
    parts, out = expr[1], []
    for i in range(0, len(parts), 6):
        group = parts[i:i + 5]
        if len(group) != 5 or group[0] != "(" or group[2] != "==" or group[3] != ("n", 0) \
                or not (isinstance(group[1], tuple) and group[1][:2] == ("var", LOCAL_READ)):
            return None
        out.append(group[1][2])
    return out


def _sets(op) -> Optional[Tuple[int, int]]:
    """(local, picture) for a "local = the party carries an item with this picture" command."""
    if op.code != SET or len(op.args) != 2 or op.args[1][:2] != ("var", LOCAL_SET):
        return None
    value = op.args[0]
    if not (isinstance(value, tuple) and value[0] == "op" and value[1].code == QUERY):
        return None
    tests = value[1].args[3]
    if len(tests) != 1 or tests[0][0] != HAS_PICTURE or not isinstance(tests[0][2], tuple):
        return None
    return op.args[1][2], tests[0][2][1]


def _story_end(ops, start: int) -> int:
    """The index of the return (15h) ending the story starting at ops[START]."""
    return next(i for i in range(start, len(ops)) if ops[i].code == 0x15)


def _nothing(reply) -> bool:
    return reply["text"][0] == "str" and reply["text"][1].strip() == NOTHING.strip()


def told(kinds) -> Tuple[bytes, Dict[str, int]]:
    """A script of the kinds' new stories' lines (TOLD_IN), and where each item's part starts: a
    19h, then each story's lines and a 19h ending it (a call's return, as each part of the
    game's 212 and 213), and an exit after the last."""
    out, places = bytearray(gpl.encode_op((START, []))), {}
    for kind in kinds:
        for item, text in kind.items:
            places[item] = len(out)
            s = _Script()
            s.say(text)
            out += s.bytes(end=False) + gpl.encode_op((START, []))
    return bytes(out + gpl.encode_op((EXIT, []))), places


def with_items(script: bytes, field_types: bytes, kinds=KINDS, told_in: Optional[Tuple[int, Dict[str, int]]] = None,
               why: Optional[List[str]] = None) -> bytes:
    """SCRIPT (the game's) with each kind's new item (unchanged if it isn't as expected, or would be
    too long: the reason in WHY). TOLD_IN: (a script, each item's place in it) whose parts say the
    stories (told()), called from each story instead of its lines here."""
    def unchanged(reason: str) -> bytes:
        if why is not None:
            why.append(reason)
        return script
    if any(gpl.encode_expr(("str", f"  {item}")) in script for kind in kinds for item, _ in kind.items):
        return script  # (done already: the commands made jumps no longer decode)
    ops = gpl.decode(script, field_types)
    at_index = {op.at: i for i, op in enumerate(ops)}
    s = _Script()
    jumps: List[Tuple[int, str]] = []
    for k, kind in enumerate(kinds):
        # the kind's part: its "none carried" line, the tests for none just before it
        none = next((i for i, o in enumerate(ops) if o.code == SAY and o.args[1] == ("str", kind.none_text)), None)
        menu_i = next((i for i, o in enumerate(ops) if o.code == MENU and o.args[0]["replies"]
                       and o.args[0]["replies"][0]["text"] == ("str", kind.first_reply)), None)
        if none is None or menu_i is None or menu_i < 2:
            return unchanged(f"{kind.first_reply.strip()}'s part not found")
        first_test, held, chain = none, [], []
        while first_test >= 2 and ops[first_test - 1].code == 0x3E and ops[first_test - 2].code == TEST \
                and _locals(ops[first_test - 2].args[0]) is not None:
            first_test -= 2
            held = _locals(ops[first_test].args[0]) + held
            chain.insert(0, (_locals(ops[first_test].args[0]), ops[first_test + 1].args[0]))
        done = _locals(ops[menu_i - 2].args[0]) if ops[menu_i - 2].code == TEST else None
        if not held or not done or len(done) != 1:
            return unchanged(f"{kind.first_reply.strip()}'s part not as expected")
        done = done[0]
        # the new items' locals: after the menu's, past the loop's own
        menu = ops[menu_i].args[0]
        used = [r["if"][2] for r in menu["replies"] if isinstance(r["if"], tuple) and r["if"][:2] == ("var", LOCAL_READ)]
        mine = [n for n in range(max(used + held) + 1, LOCALS) if n != done][:len(kind.items)]
        mine += [-(FLAGS + i) for i in range(len(kind.items) - len(mine))]  # (past the locals: flags)
        all_of = held + mine
        entry = f"entry {k}"
        s.label(entry)
        for (item, _), n in zip(kind.items, mine):
            s.op(SET, _carried(item, kind.pictures), _set(n))
        # the game's tests again, each to its own place (the game keeps its ifs and elses
        # nested: skipping one, an else further on goes the wrong way), the new items in the last
        for t, (names, target) in enumerate(chain):
            s.op(TEST, _zero(names + (mine if t == len(chain) - 1 else [])))
            s.op(0x3E, target)
        s.op(GOTO, ("n", ops[none].at))
        jumps.append((ops[first_test].at, entry))

        # the menu: the game's replies, then the new ones
        replies = list(menu["replies"])
        # (before the game's "Nothing", which leaves: it stays last)
        at = next((r for r, reply in enumerate(replies) if _nothing(reply)), len(replies))
        # (the new stories' test for none left, the kind's every local: one subroutine they call)
        s.sub(f"left {k}", lambda all_of=all_of, done=done: s.when(_zero(all_of), lambda: s.set(done, 1)))
        for j, ((item, text), n) in enumerate(zip(kind.items, mine)):
            story = f"story {k} {j}"
            if told_in is not None and item in told_in[1]:
                say = lambda item=item: s.op(CALL, ("n", told_in[1][item]), ("n", told_in[0]))
            else:
                say = lambda text=text: s.say(text)
            s.sub(story, lambda say=say, n=n, k=k: (say(), s.op(SET, ("n", 0), _set(n)), s.call(f"left {k}")))
            replies.insert(at + j, {"text": ("str", f"  {item}"), "goto": ("label", story),
                                    "if": _read(n), "before": [], "after": []})
        copy = f"menu {k}"
        s.label(copy)
        s.op(MENU, dict(menu, replies=replies))
        s.op(GOTO, ("n", ops[menu_i + 1].at))
        jumps.append((ops[menu_i].at, copy))

        # the game's stories: their test for none left counts the new items too
        for r, reply in enumerate(menu["replies"]):
            if _nothing(reply):
                continue
            start = at_index.get(reply["goto"][1]) if reply["goto"][0] == "n" else None
            if start is None:
                return unchanged(f"{kind.first_reply.strip()}'s story {r} not found")
            end = _story_end(ops, start)
            for t in range(start, end - 2):
                names = _locals(ops[t].args[0]) if ops[t].code == TEST else None
                if names is None or ops[t + 1].code != 0x3E or ops[t + 2].args != [("n", 1), ("var", LOCAL_SET, done)]:
                    continue
                left = f"left {k} {r}"
                s.label(left)
                s.op(TEST, _zero(names + mine))
                s.op(0x3E, ops[t + 1].args[0])  # (some left: past the end of the loop's flag)
                s.op(GOTO, ("n", ops[t + 2].at))
                jumps.append((ops[t].at, left))
    added = s.bytes(base=len(script), end=False)
    out = bytearray(script) + added
    if len(out) > LONGEST:
        return unchanged(f"{', '.join(k.first_reply.strip() for k in kinds)}: {len(out)} bytes, past the "
                         f"scripts' buffer ({LONGEST})")
    gpl.put_jumps(out, script, field_types, [(at, s.at[label]) for at, label in jumps])
    return bytes(out)


def _entry(script: bytes, field_types: bytes, kind: Kind) -> Optional[int]:
    """Where the kind's part of SCRIPT starts (after its 19h), as script 211 calls it."""
    ops = gpl.decode(script, field_types)
    none = next((i for i, o in enumerate(ops) if o.code == SAY and o.args[1] == ("str", kind.none_text)), None)
    start = next((j for j in range(none or 0, -1, -1) if ops[j].code == START), None) if none else None
    return ops[start + 1].at if start is not None else None


def _called_from(talk: bytes, field_types: bytes, entry: int, number: int, source: int = OTHER_SCRIPT) -> Optional[bytes]:
    """TALK with its call of SOURCE's ENTRY calling NUMBER's (None: no such call)."""
    old = gpl.encode_op((CALL, [("n", entry), ("n", source)]))
    new = gpl.encode_op((CALL, [("n", entry), ("n", number)]))
    calls = [o.at for o in gpl.decode(talk, field_types)
             if o.code == CALL and o.args == [("n", entry), ("n", source)]]
    if len(calls) != 1 or len(new) != len(old):
        return None
    out = bytearray(talk)
    out[calls[0]:calls[0] + len(new)] = new
    return bytes(out)


def script_chunks(chunks, field_types: bytes, arms: bool = True, magic: bool = True,
                  pens: bool = True,
                  area_items: Optional[Dict[str, int]] = None) -> Dict[Tuple[str, int], bytes]:
    """For the Loader's copy of GPLDATA: Alagorn's talks (his two scripts, and the copies of 212:
    COPY_OF) with the magic items of the switches on (ARMS: Kreenfang and Shadowseeker; PENS:
    Inixhide and the rings and cloak of protection; MAGIC: the world's and the tome; AREA_ITEMS: the
    new areas' numbers). A kind left
    out (its script too long, or not as expected) is logged and in LEFT_OUT, with why."""
    out: Dict[Tuple[str, int], bytes] = {}
    del LEFT_OUT[:]

    def left_out(chosen, reason: str) -> None:
        line = f"Alagorn's {', '.join(k.first_reply.strip() for k in chosen)} menu ({reason})"
        LEFT_OUT.append(line)
        _log.warning("left out: %s", line)
    for number in (SCRIPT, OTHER_SCRIPT):
        key = ("GPL ", number)
        if key not in chunks:
            continue
        groups: Dict[int, List[Kind]] = {}
        for kind in kinds(arms, magic, number, pens, area_items):
            first = (kind.first_reply, kind.none_text)
            groups.setdefault(COPY_OF.get(first, number), []).append(kind)
        for target, chosen in groups.items():
            stories, told_in = None, None
            if target in TOLD_IN:
                if ("GPL ", TOLD_IN[target]) in chunks:
                    left_out(chosen, f"script {TOLD_IN[target]} is the game's")
                    continue
                stories, places = told(chosen)
                told_in = (TOLD_IN[target], places)
                if len(stories) > LONGEST:
                    left_out(chosen, f"its stories' script, {len(stories)} bytes, past the buffer ({LONGEST})")
                    continue
            why: List[str] = []
            changed = with_items(chunks[key], field_types, tuple(chosen), told_in, why)
            if changed == chunks[key]:
                if why:
                    left_out(chosen, "; ".join(why))
                continue
            if target != number:
                if ("GPL ", target) in chunks:
                    left_out(chosen, f"script {target} is the game's")
                    continue
                if ("GPL ", TALK) not in chunks:  # (no talk to call it: told, #851)
                    left_out(chosen, f"his talk ({TALK}) is missing")
                    continue
                talk = out.get(("GPL ", TALK), chunks[("GPL ", TALK)])
                for kind in chosen:
                    entry = _entry(chunks[key], field_types, kind)
                    talk = _called_from(talk, field_types, entry, target, number) if entry is not None and talk else None
                if not talk:
                    left_out(chosen, f"his talk ({TALK}) doesn't call the part as expected")
                    continue
                out[("GPL ", TALK)] = talk
            out[("GPL ", target)] = changed
            if stories is not None:
                out[("GPL ", TOLD_IN[target])] = stories
    return out


# What Alagorn says of two of the game's items, as they are (the user's decision, 2026-11-09): his
# story of the Quicksilver Glove (the game's name; his menus said "Quicksilver Gauntlets") had it
# graft a weapon to the hand, which nothing does: it casts Detonate on whoever it hits (its +0Fh,
# 139); the Helm of Contemplation's, a shield of thought against psionic attacks: it is Gaze
# Reflection (+0Fh 7). Each story's lines (SAY 4Fh, one a screen line) and each menu reply naming
# the glove are run from after the script's end, the old ones jumped over: script 212 and the
# copies of it Alagorn's parts run from (COPY_OF), the old bytes after the jump made exits (as
# scriptfixes' repairs, so the script still reads as commands). Always, as the Loader's other repairs of the
# game's scripts (scriptfixes.py).
MENU_OP, JUMP_OP, EXIT_OP = 0x48, 0x64, 0x31
STORIES = {
    "Wearing a Helm of Contemplation creates a shield of thought around you, ": (
        ("Wearing a Helm of Contemplation creates a shield of thought around you, ",
         "protecting you against all psionic attacks."),
        ("Wearing a Helm of Contemplation turns a creature's gaze back on itself.",)),
    "Quicksilver Gauntlets allow you to graft any one-handed melee weapon to ": (
        ("Quicksilver Gauntlets allow you to graft any one-handed melee weapon to ",
         "your body. The weapon becomes easier to use and does more damage ",
         "than normal."),
        ("The Quicksilver Glove holds a psionic charge. Whatever it strikes is ",
         "blasted from within, and the blast can shatter what the foe wears.")),
}
REPLIES = {"  Quicksilver Gauntlets": "  Quicksilver Glove"}


def retold(script: bytes, field_types: bytes) -> bytes:
    """SCRIPT with STORIES' lines and REPLIES' menu replies as they should read (as it is if it has
    none of them, or would be too long)."""
    import copy
    ops = gpl.decode(script, field_types)
    out, added = bytearray(script), bytearray()
    for i, o in enumerate(ops):
        detour, end = None, None
        if o.code == SAY and len(o.args) == 2 and o.args[1][0] == "str" and o.args[1][1] in STORIES:
            old, new = STORIES[o.args[1][1]]
            said = [ops[i + k] for k in range(len(old))] if i + len(old) < len(ops) else []
            if [p.code for p in said] != [SAY] * len(old) or [p.args[1] for p in said] != [("str", t) for t in old]:
                continue
            end = ops[i + len(old)].at
            detour = b"".join(gpl.encode_op((SAY, [o.args[0], ("str", t)])) for t in new)
        elif o.code == MENU_OP and any(r["text"] in (("str", t) for t in REPLIES) for r in o.args[0]["replies"]):
            menu = copy.deepcopy(o.args[0])
            for r in menu["replies"]:
                if r["text"][0] == "str" and r["text"][1] in REPLIES:
                    r["text"] = ("str", REPLIES[r["text"][1]])
            end = ops[i + 1].at if i + 1 < len(ops) else len(script)
            detour = gpl.encode_op((MENU_OP, [menu]))
        if detour is None or end - o.at < 3:
            continue
        if not added:
            added.append(EXIT_OP)  # (a script that ran off its end still stops there)
        start = len(script) + len(added)
        added += detour + bytes((JUMP_OP,)) + end.to_bytes(2, "big")
        out[o.at:end] = (bytes((JUMP_OP,)) + start.to_bytes(2, "big")).ljust(end - o.at, bytes((EXIT_OP,)))
    if not added or len(out) + len(added) > LONGEST:
        return script
    return bytes(out + added)


def retold_chunks(chunks, field_types: bytes, out: Dict[Tuple[str, int], bytes]) -> Dict[Tuple[str, int], bytes]:
    """Script 212 and its copies (from OUT, the Loader's changes so far, or else CHUNKS) retold."""
    changed: Dict[Tuple[str, int], bytes] = {}
    for number in sorted({OTHER_SCRIPT, *COPY_OF.values()}):
        key = ("GPL ", number)
        code = out.get(key, chunks.get(key))
        if code is not None:
            new = retold(code, field_types)
            if new != code:
                changed[key] = new
    return changed
