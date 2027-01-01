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

The new stories are subroutines, as the game's replies are, and each story's lines are in the script
that shows its menu: the game clears a script's locals when it comes back from another (0D0BEh), and
with them which items the party carries.

The arena's weapons and the missiles have no part in the game's scripts, and the weapons' menu has no
room for them: two kinds of his own (OWN), whole parts of a script of the Loader's (OWN_SCRIPT), each
a new reply of his menu of weapons and armour (script 211), after "Magic melee weapons".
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
SET, SAY, WHILE = 0x16, 0x4F, 0x63  # (63h: past the loop when the test before it fails)
WHICH = "What item were you interested in? "  # (as the game's of his weapons)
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
NECKLACES = ("  Silver Necklace", "You have no magic necklaces that I know anything about. ")
OTHER_SCRIPT = 212  # (rings, armour, clothes and other items: Alagorn's other menus)
SCRIPT_OF = {SWORDS: SCRIPT, WEAPONS: SCRIPT, RINGS: OTHER_SCRIPT, ARMOUR: OTHER_SCRIPT, SHIELDS: OTHER_SCRIPT,
             NECKLACES: OTHER_SCRIPT, CLOTHES: OTHER_SCRIPT, OTHER: OTHER_SCRIPT}
# Scripts 212 and 213 with every story would be longer than the scripts' buffer: 212's clothes, and
# its rings, necklaces and other items, and 213's weapons are told by copies of them, each with only those
# (the Loader's scripts; Kalzith's 218, Semyon's 219). His talk (script 211) calls each part by its
# place in its script (14h): the call for those parts names the copy instead, its places the same.
TALK = 211
COPY_OF = {CLOTHES: 220, RINGS: 221, NECKLACES: 221, OTHER: 221, WEAPONS: 222}
CALL, START = 0x14, 0x19
# The kinds of his own: (the reply his talk's menu gets, what he says when the party carries none)
OWN_SCRIPT = 224
ARENA = ("  Arena weapons", "I don't see any arena weapons that I know anything about. ")
MISSILES = ("  Missile weapons", "I don't see any missile weapons that I know anything about. ")
OWN = (ARENA, MISSILES)
MELEE_REPLY = "  Magic melee weapons"  # (his talk's reply they come after)
EXIT = 0x31
# What script_chunks left out, and why (a kind's part too long, or not as expected), for the
# Loader to tell: each run starts it afresh
LEFT_OUT: List[str] = []
_log = logging.getLogger(__name__)
# (item, story): the slave pens' two (arms.py)
ARMS = {
    SWORDS: (("Shadowseeker",
              "The head guard of the Draj slave pens carried Shadowseeker. A slave hid from him with a "
              "spell, and he walked right up to her."),),
    WEAPONS: (("Kreenfang",
               "A thri-kreen elder blessed Kreenfang for the best hunter in the clutch. They fought for a "
               "whole day over who that was."),),
}
# ... the slave pens' people's and the arena prisoner's (npcitems.py, ring.py): Inixhide, and the
# rings and cloak of protection, told of as a kind, as the bracers are (one story for all, as the
# game's own of a kind)
PENS = {
    RINGS: (("Ring of Protection",
             "There were schools for wizards once, before the sorcerer-kings. The students made rings like "
             "this for practice. Some of them lost a finger."),),
    ARMOUR: (("Inixhide",
              "Inixhide was cut from the first inix ever broken to the harness. A beast trainer wore it in "
              "the arena, and he died of old age."),),
    CLOTHES: (("Cloak of Protection",
               "I knew a wizard who slept in a cloak like this. One night a thief stabbed him, and the knife "
               "slid off."),),
}
# ... and the world's (worldgear.py; the tome, tome.py)
MAGIC = {
    SWORDS: (("Greenbright",
              "Greenbright was a long sword once! They've been sharpening it for a thousand years, and this "
              "is all that's left."),
             ("Searing Blade",
              "The clerics of fire sang over the Searing Blade for days. It never cooled down. The last man "
              "who owned it burned through three scabbards."),
             ("Mindshard",
              "A psionicist made Mindshard without touching it. She stared at a lump of obsidian until it "
              "was a sword."),
             ("Stillwater",
              "Stillwater is carved from an inix rib. The man who carried it never raised his voice, not even in "
              "a fight."),
             ("Bone Great Sword +1",
              "Thieves kept killing the guards at a well. The clerics of water blessed this great sword for "
              "the next one. He ran out of thieves."),
             ("Great Sword +2",
              "This great sword is steel! A merchant house gave it to its best guard. Then the house had to "
              "hire four more to watch the sword."),
             ("Great Sword +3",
              "This great sword is older than the sorcerer-kings! I've never held a blade this old. They had "
              "steel for every soldier in those days."),),
    WEAPONS: (("Gutterknot",
               "Gutterknot! A knot of agafari root with an iron spike through it. Every boss of the "
               "Draj low warrens has beaten his way up with it. Churrr was the last."),
              ("Deepbiter",
               "Deepbiter! A dwarf swore he'd dig through a hill with this pick. It took him sixty years. He "
               "could have walked around it in a day."),
              ("Drakejaw",
               "Somebody killed a drake and made Drakejaw out of its jaw. He lost two fingers on the teeth "
               "while he was carving it."),
              ("Glasshewer",
               "Glasshewer is chipped from one block of obsidian. A templar gave it to his best slaver for "
               "bringing back forty runaways."),
              ("Headsman",
               "The arena's executioners used Headsman. Then a champion they were supposed to kill took it "
               "away from them."),
              ("Galefang",
               "The clerics of the air gave Galefang to the guard of their mountain shrine. He got bored up "
               "there and sold it to an elf."),
              ("Linebreaker",
               "A guard held a city gate with Linebreaker in the Green Age. The city burned down behind him, "
               "and he was still holding the gate."),
              ("Spellthorn",
               "A champion of the arena won forty fights with Spellthorn before anyone noticed the magic in it. "
               "It was quickly confiscated to prevent the gladiator from using it."),
              ("Hayneedle",
               "A slave in the Draj pens carved Hayneedle from a mekillot's shin. He did a little each night "
               "and hid it in his straw."),
              ("Nightsliver",
               "Nightsliver is glass from the lava rifts. An assassin kept it up his sleeve until the day he "
               "tripped."),
              ("Emberlash",
               "Emberlash! The blades are volcanic glass, and the cord is giant's hair. The giant woke up "
               "while they were cutting it."),
              ("Ironwhirl",
               "Somebody dug Ironwhirl out of a temple under the sand. There was a dead guard in there, still "
               "holding the chain."),
              ("Gythka +2",
               "An elf took this gythka from a thri-kreen who came to eat him. Then he sold it back to the "
               "pack."),),
    ARENA: (("Cahulaks +1",
             "A gladiator pulled his rival off a kank with these cahulaks. The man was waving to the crowd "
             "at the time."),
            ("Cahulaks +2",
             "These cahulaks killed a champion of the Draj arena. The man who threw them was a farmer, just "
             "taken as a slave."),
            ("Lotulis +1",
             "A gladiator cut a notch in this lotulis for every win! I count nineteen. I hope they set him free "
             "after the last one."),
            ("Lotulis +2",
             "A lotulis of steel! A noble gave it to his gladiator to show off his money. The gladiator sold "
             "it and went back to his bone one."),
            ("Obsidian Lotulis +1",
             "The glass in this lotulis came out of the pits near Urik. So did the slave who won his freedom "
             "with it."),
            ("Double Spear +1",
             "The arena made a gladiator fight two men at once. He won with this spear, so the next time "
             "they sent three."),
            ("Double Spear +2",
             "This double spear is agafari wood, from the forest near Nibenay. It's almost as hard as "
             "bronze. The slaves who cut it ruin an axe on every tree."),
            ("Trikal +1",
             "A slaver used to hook runaways by the leg with this trikal. Then a runaway got hold of the "
             "other end."),
            ("Trikal +2",
             "This trikal was made for a wizard's son! The boy wasn't strong, so his father put a spell in "
             "it. The first swing took down a wall."),),
    # (no more than 25 replies in a menu, the game's limit: its weapons and the mod's fill that one)
    MISSILES: (("Windlash",
                "An elf chieftain's son wanted a sling that nobody would steal. So he braided Windlash out of "
                "his own hair. Somebody stole it anyway."),
               ("Dunesong",
                "The elf who made Dunesong sang to it while he worked. The string still hums the same tune."),
               ("Skycutter",
                "A thri-kreen climbed a mountain to have Skycutter blessed. The clerics of the air saw him "
                "coming and barred the door for two days."),
               ("Javelin +1",
                "Ssurrans made this javelin. Their hunters lie still in the hot sand until the prey walks up "
                "to them. I nearly stepped on one once."),
               ("Darts +1",
                "The wizard who owned these darts was running out of spells. He used his last one on the "
                "darts."),
               ("Chill Arrows",
                "An archer who had studied magic made these arrows. He shot a raider at high noon, and the "
                "man couldn't stop shivering."),
               ("Shocking Arrows",
                "A wizard packed lightning into the tips of these arrows. I knew an archer who carried a "
                "quiver of them. Nobody would walk next to him."),
               ("Vampiric Arrows",
                "Vampiric Arrows! They drink the life out of a man and give it to the archer. One hit me "
                "when I was young. I swear the archer looked younger."),),
    # the Warden's Plate, a piece of its story each: for a save with pieces from before 2026-12-21, when the set
    # moved to Wake of the Ravager
    ARMOUR: (("Warden's Helm",
              "Haldren was the last Warden. He held the pass below Draj in this helm, all alone. Dagolar robbed "
              "his tomb for it."),
             ("Warden's Arms",
              "These are Haldren's arm plates. Bandits robbed the caravan that carried them, and the Warden was "
              "buried without them."),
             ("Warden's Legs",
              "The Warden's squire ran off to hide these leg plates, and he died for it."),
             ("Warden's Chest",
              "Haldren, the last Warden, walked out of a burning fort in this. Balkazar hung it up in his school "
              "like a trophy."),
             # the Chitinward
             ("Chitinward",
              "A pack of thri-kreen hunted a cilops for nine days to get the Chitinward. For the first four, "
              "it was hunting them."),
             ("Chitinward Arms",
              "The arms of the Chitinward! You can still see where the kreen bit through the cilops' shell."),
             ("Chitinward Legs",
              "An elf stole the legs of the Chitinward once. The pack ran for three days and nights to get "
              "them back."),),
    # the magic shields
    SHIELDS: (("Gutterward",
               "Gutterward is agafari wood sealed with sewer pitch. A gang boss carried it until the Tari "
               "dragged him into the drains."),
              ("Ironbulwark",
               "That's Ironbulwark! A whole shield of iron, from the Green Age. A noble once sold a village to "
               "buy it.")),
    # the Cloak and Boots of Elvenkind
    CLOTHES: (("Cloak of Elvenkind",
               "The elves weave these cloaks out of spider silk. I sat down on a dune once, and an elf stood "
               "up beside me."),
              ("Boots of Elvenkind",
               "Boots of Elvenkind! An elf in a pair of these stole my purse. I only saw the footprints."),
              ("Bracers of Defense",
               "I had a pair of these bracers once! They saved me from a knife in Draj. A templar saw it "
               "happen, and he took them away from me."),
              ("Arrowbane",
               "A caravan master had Arrowbane made because raiders kept shooting at him. They kept missing, "
               "so they shot his kank."),
              ("Sunking Crown",
               "The Sunking Crown! It came out of a king's tomb. Something followed the robber home. It "
               "scratched at his door every night, but it never came in."),
              ("Ashen Robe",
               "This robe was white when a preserver wore it. Then the defiler of the slave pens stole it, "
               "and his ash turned it gray."),
              ("Veiled Robe",
               "A robe of the Veiled Alliance! The wizard who wore it hid spells in the seams. Don't let a "
               "templar see you in it."),
              ("Boots of Speed",
               "Boots of Speed! They were made for a messenger between the city-states. He got to Urik so "
               "fast that they took him for a spy."),
              ("Girdle of Back Defense",
               "A templar had this girdle made after someone tried to stab him from behind. The next man "
               "came from the front."),
              ("Golden Girdle of Urnst",
               "The Golden Girdle of Urnst! In the tales, Urnst walks out of every sword fight without a scratch. "
               "Nobody can tell me who he was."),),
    NECKLACES: (("Amulet of Magic Resistance",
                 "Defilers wear these amulets when they fight each other. I saw two of them give up on "
                 "spells and use their fists."),
                ("Eternal Light Coin",
                 "Grave robbers dig these coins out of old tombs. They never stop shining, and that's how "
                 "the templars catch the robbers."),),
    OTHER: (("Tome of Understanding",
             "An old cleric of water wrote the Tome of Understanding. He put everything he knew into it and died "
             "that night."),
            ("Manual of Quickness in Action",
             "A dancer from Balic drew every page of the Manual of Quickness in Action. She made only the one, "
             "and thieves have stolen it eleven times."),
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
               "A Cloak of Displacement! It bends the light around you. I tried to shake hands with a man "
               "who wore one, and I missed."),
              ("Cloak of Arachnida",
               "Someone fed a giant spider for years to get enough silk for the Cloak of Arachnida. I hear it "
               "lived on tax collectors."),
              # (the silk wyrm: its bite paralyzes for days, and it drinks from what it wraps up. The 1991 Dark Sun
              # set, Wanderer's Journal p. 95)
              ("Wyrm Silk Robe",
               "A silk wyrm wraps its prey in this and drinks the blood for days. One caught a friend of mine. We "
               "cut him loose, and he sold the silk before he could walk!"),),
    RINGS: (("Ring of Fire Resistance",
             "A smith in Urik had the Ring of Fire Resistance made. He'd burned his beard off twice."),),
    # (the Way at court, and a ring of mind shielding against it: The Will and the Way, PDF p. 9)
    NECKLACES: (("Kalkin's Necklace",
                 "A chain like Kalkin's Necklace keeps mind readers out. Nobles pay a fortune for one, and then the "
                 "templars wonder what they're hiding."),
                # (Ular Lael, a trainer of beasts who fights in the arena: The Complete Gladiator's Handbook p. 27)
                ("Ular's Collar",
                 "I saw Ular wear this collar in Draj's arena. She sat down in a jaguar's cage, and the jaguar moved "
                 "over to make room."),),
    # (Master of the Two Moons is Tectuktitlay's own title: the 1991 Dark Sun set, PDF p. 168)
    SWORDS: (("Moonlight",
              "Moonlight! Tectuktitlay put his magic into it under both moons. Then he gave it to his high "
              "templar. How did you get it away from him?"),),
    # (the Smoking Mirror: Draj's emblem, and the coward's reflection that strangles him; the Flowery Wars and their
    # stone-edged clubs: Veiled Alliance pp. 39-41)
    WEAPONS: (("Last Word",
               "Last Word was a judge's staff, back before the sorcerer-kings. One tap on the head, and the trial "
               "was over!"),
              ("Smoking Mirror",
               "The Smoking Mirror is named for Draj's emblem. They say a coward who looks into one sees a dark "
               "shape. Then it climbs out and strangles him."),
              ("Maca",
               "The Draji swing clubs like this Maca in their Flowery Wars. The obsidian teeth usually "
               "break off in the first fight. This one still has them all!"),
              ("Stoneheart",
               "That's a golem's heart on a stick! It's still humming. Put it down slowly, and over there."),),
    ARMOUR: (("Grey Scale Chest",
              "That's the chest piece of the Grey Scale! The Druid of the Grey Isles made it for his son. "
              "Then the boy's mother ran off with him, and all the Druid had left was the armor."),
             ("Grey Scale Helm",
              "That's an old helm, but the Druid of the Grey Isles has worked on it! He put all four "
              "elements into it, and they hate each other."),
             # (Draj's jaguar warriors and the last jaguars, and the great pyramid: Veiled Alliance pp. 39-41)
             ("Jaguar Helm",
              "Draj's best warriors wear a jaguar's head into battle, like this Jaguar Helm. Soon they'll have "
              "more warriors than jaguars!"),
             ("Moonscale",
              "The Moon Priests of Draj scrub this Moonscale before every feast. I hear the last priest who "
              "scratched it went up the pyramid himself."),),
    # (braxat hunt people by night and can talk: the 1991 Dark Sun set, Wanderer's Journal and its monster pages)
    SHIELDS: (("Braxat Shield",
               "That's a braxat's shell! One of them stopped a trader I knew and asked him the way to a well. Then "
               "it ate his kank."),),
}
AREA_ITEMS = {"Cloak of Displacement": "21/displacement-cloak", "Last Word": "12/last-word", "Grey Scale Chest": "25/chest",
              "Grey Scale Helm": "25/helm", "Ring of Fire Resistance": "36/fire-ring",
              "Smoking Mirror": "46/smoking-mirror", "Maca": "46/maca",
              "Cloak of Arachnida": "46/arachnida-cloak", "Stoneheart": "46/stoneheart", "Moonlight": "48/moonlight",
              "Kalkin's Necklace": "47/kalkin-necklace", "Jaguar Helm": "48/jaguar-helm", "Moonscale": "48/moonscale-chest",
              "Braxat Shield": "42/braxat-shield",
              "Wyrm Silk Robe": "46/silk-robe", "Ular's Collar": "50/ulars-collar"}
# ... and the new areas' of a kind he tells of already, there or above
AREA_MORE = {"Cloak of Protection": ("46/protection-cloak",), "Ring of Protection": ("48/founders-ring",),
             "Moonscale": ("48/moonscale-arms", "48/moonscale-legs")}


def kinds(arms: bool = True, magic: bool = True, script: int = SCRIPT, pens: bool = True,
          area_items: Optional[Dict[str, int]] = None) -> Tuple[Kind, ...]:
    """Each kind of the script's with the new items of the switches on, and those of the new areas in
    AREA_ITEMS (each identity's object number)."""
    numbers = area_items or {}
    pictures = {name: [-numbers[identity]] for name, identity in AREA_ITEMS.items() if identity in numbers}
    for name, identities in AREA_MORE.items():
        more = [-numbers[identity] for identity in identities if identity in numbers]
        if more:
            pictures[name] = (pictures.get(name) or _pictures(name)) + more
    out = []
    for kind in (SWORDS, WEAPONS, RINGS, ARMOUR, SHIELDS, NECKLACES, CLOTHES, OTHER, *OWN):
        if SCRIPT_OF.get(kind, OWN_SCRIPT) != script:
            continue
        items = (ARMS.get(kind, ()) if arms else ()) + (PENS.get(kind, ()) if pens else ()) \
            + (MAGIC.get(kind, ()) if magic else ()) + tuple(i for i in ISLES.get(kind, ()) if i[0] in pictures)
        if items:
            out.append(Kind(kind[0], kind[1], items, pictures))
    return tuple(out)


KINDS = kinds()


# (a menu line for items of more than one picture: icons.py's names)
PICTURES_OF = {"Ring of Protection": ("Ring of Protection +1", "Pehtucl's Ring of Protection +1"),
               "Bracers of Defense": ("Bracers of Defense", *(f"Bracers of Defense AC {ac}" for ac in (9, 8, 5, 4, 2))),
               "Cloak of Protection": ("Cloak of Protection +1",),
               "Eternal Light Coin": ("Eternal Light Coin necklace",),
               "Spellthorn": ("Spellthorn", "Spellthorn Polearm")}
# (... and items known by their objects' pictures: the tome; the game's Gythka +1, made +2, and its
# Cahulaks +1, with its shining icon or without: icons.SHINE)
OBJECTS_OF = {"Tome of Understanding": (TOME_OBJECT,), "Manual of Quickness in Action": (MANUAL_OBJECT,),
              "Gythka +2": (2534,), "Cahulaks +1": (2653, 30003)}


def _pictures(name: str) -> List[int]:
    """The item's pictures of its own, as an item has them (negative): icons.py's, or its objects'."""
    if name in OBJECTS_OF:
        return [-number for number in OBJECTS_OF[name]]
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


def own_parts(kinds) -> Tuple[bytes, Dict[str, int]]:
    """A script of KINDS' parts, shaped as the game's of a kind, and where each starts (by its first
    reply): a 19h, then each part and a 19h ending it (a call's return), and an exit after the last."""
    out, places = bytearray(gpl.encode_op((START, []))), {}
    for kind in kinds:
        places[kind.first_reply] = len(out)
        s = _Script()
        slots = list(range(len(kind.items)))
        for (item, _), n in zip(kind.items, slots):
            s.op(SET, _carried(item, kind.pictures), _set(n))
        s.when(_zero(slots), lambda: (s.say(kind.none_text), s.op(START)))
        s.say(WHICH)
        s.label("menu")
        s.op(TEST, _zero([DONE]))
        s.op(WHILE, ("label", "done"))
        s.sub("left", lambda: s.when(_zero(slots), lambda: s.set(DONE, 1)))
        replies = []
        for (item, text), n in zip(kind.items, slots):
            s.sub(item, lambda text=text, n=n: (s.say(text), s.set(n, 0), s.call("left")))
            replies.append({"text": ("str", f"  {item}"), "goto": ("label", item), "if": _read(n),
                            "before": [], "after": []})
        s.sub("nothing", lambda: s.set(DONE, 1))
        replies.append({"text": ("str", NOTHING), "goto": ("label", "nothing"), "if": ("n", 1),
                        "before": [], "after": []})
        s.op(MENU, {"before": [], "title": ("str", "What item do you show him?"), "replies": replies})
        s.op(GOTO, ("label", "menu"))
        s.label("done")
        s.op(START)
        out += s.bytes(base=len(out), end=False) + gpl.encode_op((START, []))
    return bytes(out + gpl.encode_op((EXIT, []))), places


def with_own(talk: bytes, field_types: bytes, places: Dict[str, int]) -> Optional[bytes]:
    """TALK (his, 211) with a reply for each of own_parts' PLACES after "Magic melee weapons", calling it
    (None: no such menu)."""
    ops = gpl.decode(talk, field_types)
    for op, after in zip(ops, ops[1:]):
        if op.code != MENU:
            continue
        replies = list(op.args[0]["replies"])
        at = next((i for i, r in enumerate(replies) if r["text"] == ("str", MELEE_REPLY)), None)
        if at is None:
            continue
        s = _Script()
        for i, (name, place) in enumerate(places.items(), 1):
            s.sub(name, lambda place=place: s.op(CALL, ("n", place), ("n", OWN_SCRIPT)))
            replies.insert(at + i, dict(replies[at], text=("str", name), goto=("label", name)))
        s.op(MENU, dict(op.args[0], replies=replies))
        s.op(GOTO, ("n", after.at))
        out = bytearray(talk) + s.bytes(base=len(talk), end=False)
        gpl.put_jumps(out, talk, field_types, [(op.at, len(talk))])
        return bytes(out)
    return None


def with_items(script: bytes, field_types: bytes, kinds=KINDS, why: Optional[List[str]] = None) -> bytes:
    """SCRIPT (the game's) with each kind's new item (unchanged if it isn't as expected, or would be
    too long: the reason in WHY)."""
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
            s.sub(story, lambda text=text, n=n, k=k: (s.say(text), s.op(SET, ("n", 0), _set(n)), s.call(f"left {k}")))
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
            why: List[str] = []
            changed = with_items(chunks[key], field_types, tuple(chosen), why)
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
    own = kinds(arms, magic, OWN_SCRIPT, pens, area_items)
    if own and ("GPL ", SCRIPT) in chunks:
        parts, places = own_parts(own)
        talk = out.get(("GPL ", TALK), chunks.get(("GPL ", TALK)))
        talk = with_own(talk, field_types, places) if talk else None
        if ("GPL ", OWN_SCRIPT) in chunks:
            left_out(own, f"script {OWN_SCRIPT} is the game's")
        elif not talk:
            left_out(own, f"his talk ({TALK}) is missing, or has no menu of weapons")
        elif max(len(parts), len(talk)) > LONGEST:
            left_out(own, f"{len(parts)} bytes, past the scripts' buffer ({LONGEST})")
        else:
            out[("GPL ", OWN_SCRIPT)], out[("GPL ", TALK)] = parts, talk
    return out


# What Alagorn says of two of the game's items, as they are (the user's decision, 2026-11-09): his
# story of the Quicksilver Glove (the game's name; his menus said "Quicksilver Gauntlets") had it
# graft a weapon to the hand, which nothing does: it casts Detonate on whoever it hits (its +0Fh,
# 139); the Helm of Contemplation's, a shield of thought against psionic attacks: it is Gaze
# Reflection (+0Fh 7). Each story's lines (SAY 4Fh, one a screen line) and each menu reply naming
# one of REPLIES' items are run from after the script's end, the old ones jumped over: script 212 and the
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
# (his menus' names for these aren't the names the items have: issue 1948. "Balkazar's Staff" and "Dagolar's Dagger" stay:
# they are in full what the items' names, 15 letters at most, cut short)
REPLIES = {"  Quicksilver Gauntlets": "  Quicksilver Glove", "  Swift Bite": "  Swiftbite", "  Darkflame": "  Dark Flame",
           "  Terror Dagger": "  Terror Blade", "  Black Mace": "  Blackmace", "  Drake Leather": "  Drake Armor",
           "  Shimmer Leather": "  Shimmer Armor", "  Grey Scale": "  Grey's Scale"}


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
    """Scripts 212 and 213 and their copies (from OUT, the Loader's changes so far, or else CHUNKS) retold."""
    changed: Dict[Tuple[str, int], bytes] = {}
    for number in sorted({SCRIPT, OTHER_SCRIPT, *COPY_OF.values()}):
        key = ("GPL ", number)
        code = out.get(key, chunks.get(key))
        if code is not None:
            new = retold(code, field_types)
            if new != code:
                changed[key] = new
    return changed
