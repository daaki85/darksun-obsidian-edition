"""Who each dialogue portrait is, in both games, from a read of every script line shown with it.

The game's dialogue window shows only a face (a script's command 54h names the portrait), never a name. These
tables were made by reading every script of both games' GPLDATA.GFF in order, each spoken line with the face
it is shown under, and naming each face from what is said under it ("I'm Kurzak, leader of the guards", the
replies' "You must be Magnolia", the narration's "Kurzak glances quickly at Mirlon") and from the pictures.
The method, the order the names come in and how to check the tables again: DEVELOPMENT-SCREENS.md's "Who
each portrait is" (test_speakers reads both games' scripts and fails on a face with lines and no name).

Three tables a game:
  * NAMED: a face only one person in the game speaks with. Its name stands over a name the Loader learns
    (a talk is often started on someone else: the Announcer calls out mid-fight, "started on" a fighter;
    Kurzak's call to the arena runs on no one), and none is learned for it;
  * SHARED: a face the game gives to several people (a guard's, a villager's) or to two named ones: a role, or
    "A / B" for the two it can be. A name learned from a talk with one of them never stands for it, or everyone
    with that face would take the name of the last one met, in the talks already kept too;
  * PEOPLE: who those several are, each by the scripts their talk is in. The words of a line say which script it
    is from (saidin.py), so each line has its own speaker's name (told). MARKS are for two people in one script:
    the arena's two bound prisoners, Semyon and the one with a ring in his loincloth, share a face and GPL 5.
On a map of ours the people speak under the games' faces too, so there the map's own names stand over both
tables (new_maps), and nothing is learned from them: Draj's Captives have a villager's face.
A name the player gives a face (settings.json's "speakers") wins over both. Shattered Lands' tables are keyed
by its portrait numbers, the sequel's by its own numbers. The Loader keeps a sequel face as RAV_PORTRAITS + the
game's number (ravlog.SequelText), and named, shared and number take that number: so the two games' names never
mix, and one lookup serves both."""

from functools import lru_cache
from typing import Dict, FrozenSet, NamedTuple, Optional, Sequence, Tuple

from . import saidin

# The sequel's dialogue portraits are its own (its PORTRAIT numbers aren't SL's faces): the Loader keeps them
# as RAV_PORTRAITS + the number, so the names given and learned (settings.json's "speakers", "speakers_learned")
# stay apart from Shattered Lands', and none of SL's own (SL_NAMED) is taken for one of them.
RAV_PORTRAITS = 10000

# Shattered Lands: a face, one person
SL_NAMED: Dict[int, str] = {
    3: "Mirlon", 5: "Kurzak", 12: "The Tari chief", 13: "The chief's daughter",
    15: "Nestmaster Churrr", 17: "Mikquetzl", 18: "The Master of the Watergate",
    25: "Dagolar", 27: "Old One-Eye", 30: "Laussa", 31: "Jasmine", 33: "Algernon",
    35: "The Druid of the Steaming Waters", 36: "The Drajian templar", 37: "Commander Arant", 40: "Dakaren",
    49: "Tobrian", 51: "Madame Larissa", 54: "Drisana", 56: "Katura", 61: "Chahl", 62: "Uskuye",
    64: "Chaya", 65: "Mehtar", 66: "Kwerin", 67: "Krikor", 70: "Prince Clikk-tunk!", 71: "Queen Cheee-smak-tunk!",
    75: "Chaero", 76: "The Wyvern Master", 77: "Tara", 78: "The Druid of the Howling Wind", 79: "Wyrmias",
    80: "Wyrmias", 85: "Blind One", 94: "The genie", 96: "The Outcast",
    99: "The mayor of Gedron", 100: "Legcrusher", 105: "Demothi", 108: "Loweman", 109: "Nnamdi", 110: "Toonuu",
    113: "Jark", 116: "Merzol", 117: "Dinos", 119: "The Announcer",
    121: "Celgor",  # (the Loader's own: celgor.FACE)
}

# Shattered Lands: a face the game gives to several people
SL_SHARED: Dict[int, str] = {
    1: "The Trustee", 2: "Scar", 4: "Nirveli / Tuketu", 6: "Guard", 8: "Tari", 9: "Tari", 10: "Skull Temple guard",
    11: "Skull Elder", 14: "Low warren Tari", 16: "Mikquetzl's worshipper", 19: "The Bridge of Memory",
    20: "Cedrilte villager", 22: "The statue", 23: "The statue", 24: "The statue", 26: "Serf / Dominy",
    28: "Drajian soldier", 21: "Jake / Dagolar's prisoner", 29: "Ssurran", 32: "Magera", 38: "Karas / Gedron villager", 39: "Warrior",
    41: "Teaquetzl elder / the ranger", 42: "Spirit", 43: "Villager", 44: "Freed slave", 45: "Keldar / Theofil",
    46: "Drajian templar", 47: "Slaver", 48: "Hototo / Dagger", 50: "Caravan guard", 53: "Weaponsmith",
    55: "Metiklt / Hesutu", 57: "Alhena / Azami", 58: "Makhlad / Tidzio", 59: "Melkor / Lukyan", 60: "Father Garyn / Maris",
    63: "The visionary", 68: "Mindhome folk", 69: "Dark spider", 72: "Cursed prisoner", 73: "Inner Eye follower",
    74: "Guard", 81: "Linara / Gilal", 82: "Bowyer", 83: "Kharn raider", 86: "Balkazar's guard", 87: "Babau",
    88: "Balkazar / Egrus", 91: "Psurlon", 92: "The hermit / Kalinin", 93: "Fighter", 103: "Teaquetzl soldier",
    114: "Teaquetzl villager", 120: "Ghost",
    7: "Pehtucl",
    52: "Kel / Notaku",
    95: "Arantarl",
    118: "Semyon / The dying prisoner",
    84: "Tanelyv",
}

# Wake of the Ravager (its own portrait numbers): a face, one person
RAV_NAMED: Dict[int, str] = {
    1: "Dariya", 2: "Dmitri", 3: "Firegazer", 4: "Jerrid", 6: "Boric", 7: "Silvain", 8: "Matthias Morthen",
    10: "Granger", 11: "Jumah", 12: "Wren", 15: "Kovar's servant", 16: "Gilad", 17: "Helmine", 18: "Uhubito",
    20: "Bohumir", 21: "Aleka", 22: "Zhur", 23: "Notaku", 25: "Satinka", 27: "Brotel", 28: "Soothsurg",
    29: "Blick", 30: "Glade", 31: "Kiril", 32: "Masina Windcaller", 33: "Trader", 35: "Asim Drac",
    36: "Velden", 39: "Donno", 40: "Donno", 42: "Kovar", 45: "Galinix", 46: "Mug", 47: "The Lord Warrior",
    54: "Bakula",  # (the opening talk's, script 146; Arslan names her in script 131; the face's only use)
    57: "Kalaobuta",  # (script 299: Gripnens names her; before the fight she speaks under face 52, script 301)
    58: "Shandel", 61: "Raenika",
    63: "Aravinda", 70: "Fori", 72: "Snaggle", 79: "Heroga", 80: "Fayina", 83: "El", 84: "El", 88: "Cleave",
    89: "Zorani", 93: "Zeegrat", 98: "Winchester",
    107: "Stitches", 108: "Drisha", 109: "Generoe", 118: "Melantha", 119: "Quelles", 120: "Alhena",
    122: "Utella", 124: "The Elder Brain", 127: "Gamemaster Yiss", 131: "Acar", 132: "Arslan", 134: "Surrakina",
    139: "Traxiss", 140: "Leaftop", 142: "Oredon", 143: "The Sultan", 145: "Chander", 146: "Ulbin", 151: "Romila",
    157: "Paviss", 158: "Tantris", 160: "Proctor", 161: "Jestris", 162: "Solurnis", 166: "Halla", 167: "Runner",
    177: "Galinix", 178: "Garzak", 179: "Hiuwar",
}

CITIZEN = "Citizen of Tyr"  # (script 155: one of twenty names at random, under five faces)

# Wake of the Ravager: a face the game gives to several people
RAV_SHARED: Dict[int, str] = {
    5: "Magnolia", 9: CITIZEN, 14: CITIZEN, 19: "Davin / miner", 24: "Reyhan / the head digger", 26: "Merchant", 34: "Sirah / miner", 37: "Merchant", 41: "Draxan soldier",
    43: "Shopkeeper", 44: "Ikibod / Abelard", 48: "Sorrows guard", 49: "Sick miner", 50: "Draxan defiler",
    51: "Draxan", 52: "Draxan templar", 55: "Frangel / miner", 56: "Miner",
    59: "Merchant", 60: "Sorrows guard", 62: "Draxan", 64: "Miner", 65: "Asquir",
    66: "Winter / Prosser", 67: "Rovel", 68: "Alliance member", 69: "Verini rebel", 71: "Ladle / the receptionist",
    73: "Nortemus / Zydeko", 74: "Trader", 75: "Traveller", 76: CITIZEN, 77: "The Lady", 81: "Oberhan",
    82: "Scout / miner", 86: "Freed miner", 87: "Cleave", 91: "Alliance member", 92: "Melody", 94: "Ptar",
    95: "Miner", 96: "Temple guardian", 100: "Verini guard", 101: "Rhone / Talo / Silvan", 102: "Verini",
    103: "Yerath / Kell", 104: "Elovan / Xarax", 105: "Verini guard", 110: "Alliance member", 111: "Guard",
    112: "Beggar", 113: "Dream", 115: "Thug", 116: "Thug", 117: "Miner", 121: "Greshard", 125: "Mind flayer",
    126: "Mind flayer", 128: "Mind flayer", 129: "Mind flayer", 133: "Miner", 137: "Yuan-ti", 138: "Yuan-ti",
    141: "Humbleton warrior", 144: "Spy", 147: "Miner boss", 149: "Warrior", 150: "Traveller", 152: "Draxan",
    153: "Bandit", 154: "Irma / Kimindi", 155: "Jann guard", 156: "Jann guard", 159: "Yuan-ti guard",
    163: "Yuan-ti", 164: "Voice", 165: "Mind flayer", 168: "Thesisa / Raenika", 170: "Nnamdi", 173: "Voice", 175: "Islander",
    106: "Keign", 130: "Alliance member", 135: "Merchant", 136: "Alliance member", 169: "Alliance member",
    90: "Jakath / Verini",
    97: "Grimmel / Warrior",
    99: "Slobogan / Warrior",
}

# Who speaks under a shared face: {face: {name: the scripts their talk is in}}. Only people the game names or
# whose part is plain; a line from any other script keeps the face's word in the table above.
SL_PEOPLE: Dict[int, Dict[str, Tuple[int, ...]]] = {
    1: {"The Trustee": (8, 146, 147), "Dagger's slaver": (135,)},
    2: {"Scar": (4, 137, 144), "Warrior": (135,)},
    4: {"Nirveli": (134,), "Tuketu": (176,)},
    21: {"Dagolar": (48,), "Jake": (50, 51, 53), "Dagolar's prisoner": (55,)},
    26: {"Serf": (60, 61, 130), "Slave": (128,), "Dominy": (189,)},
    29: {"Ssurran": (88,), "The rogue shaman": (129,), "Ssovan": (160,)},
    38: {"Karas": (84, 97), "Gedron villager": (70,)},
    39: {"Freed slave": (63,), "Gladiator": (142,), "Kasha": (150,), "Uzoma": (151,), "Guard": (152, 173, 179),
         "Warrior": (177, 208)},
    41: {"The ranger": (100,), "Teaquetzl elder": (184, 188)},
    42: {"Cragg": (102,), "Spirit": (20, 82)},
    45: {"Keldar": (48, 52), "Theofil": (148, 153)},
    48: {"The elven leader": (46,), "Hototo": (132,), "Dagger": (135,), "Guard": (187,)},
    52: {"Kel": (25,), "Notaku": (86, 155, 156, 157, 158, 159)},
    55: {"Metiklt": (32,), "Hesutu": (35,)},
    57: {"Alhena": (36,), "Azami": (40,)},
    58: {"Makhlad": (31,), "Tidzio": (34,)},
    59: {"Lukyan": (40,), "Freed slave": (63,), "Melkor": (71,), "Teaquetzl villager": (188,)},
    60: {"Maris": (166,), "Father Garyn": (174,)},
    63: {"Renegade": (99,), "The visionary": (178, 186)},
    69: {"Churr-te-tunk!": (192,)},
    81: {"Linara": (67, 68), "Gilal": (140,)},
    88: {"Balkazar": (6, 7, 9, 81, 162), "Cragg": (102,), "Egrus": (107,)},
    92: {"The hermit": (79, 100), "King Dwyer": (102,), "Kalinin": (208,)},
    93: {"Drajian messenger": (58,), "Fighter": (62, 108, 144), "Armorer": (185,)},
    95: {"Guardian": (9,), "Arantarl": (109,)},
    118: {"Semyon": (2, 5)},
    120: {"A'Poss": (1,), "Zeefram": (64,), "King Dwyer": (105,), "Tanelyv": (161,), "Cragg": (168,),
          "Tristram": (170,), "Tynan": (190,), "Ghost": (48, 49, 101, 102, 163, 217)},
}
RAV_PEOPLE: Dict[int, Dict[str, Tuple[int, ...]]] = {
    9: {CITIZEN: (155,)},
    14: {CITIZEN: (155,), "Merchant": (148,)},
    19: {"Davin": (115,), "Miner": (270, 284)},
    24: {"Reyhan": (140,), "The head digger": (280,)},
    34: {"Miner": (145, 278), "Sirah": (296,)},
    37: {"Merchant": (39,), CITIZEN: (133,), "The Master Switchman": (295,), "Gargal": (328,)},
    44: {"Abelard": (97, 98, 303, 304), "Ikibod": (113,)},
    48: {CITIZEN: (155,), "Sorrows guard": (328,)},
    51: {"Shaima Kranix": (226,), "Draxan": (9, 66), "Gripnens": (299, 301), "Draxan templar": (320,)},
    52: {"Draxan templar": (7, 17, 187, 188), "Kalaobuta": (301,), "Draxan": (313,)},
    55: {"Miner": (267, 270, 279), "Frangel": (328,)},
    65: {"Asquir": (99, 104, 105)},
    66: {"Verini child": (187,), "Winter / Prosser": (227,), "Prosser": (233,)},
    68: {"Alliance member": (175, 181)},
    71: {"The receptionist": (143,), "Ladle": (329,)},
    73: {"Nortemus": (206, 211, 212, 213, 214), "Zydeko": (199, 230, 231)},
    74: {"Trader": (148,), "Thug": (149,)},
    75: {"Traveller": (42,), "Alliance member": (175,)},
    76: {CITIZEN: (133, 155), "Tyrian guard": (298,)},
    81: {"Merchant": (43,), "Tyrian soldier": (52,), "Oberhan": (297, 298, 300)},
    82: {"Scout": (236, 237), "Miner": (270, 285)},
    86: {"Freed miner": (86,), "Warrior": (253,)},
    90: {"Verini": (208,), "Jakath": (195, 224)},
    94: {"Ptar": (29, 38, 40, 45, 46, 47), "Beasthead giant": (261, 263)},
    97: {"Grimmel": (73, 74), "Warrior": (253,)},
    99: {"Warrior": (253,), "Slobogan": (276,)},
    101: {"Rhone": (200, 211, 215, 216, 232), "Talo": (217,), "Silvan": (223, 226)},
    103: {"Yerath": (223,), "Kell": (225,)},
    104: {"Elovan": (221,), "Xarax": (229,), "Farmer": (233,)},
    111: {"Guard": (15, 106, 107, 300), "Draxan guard": (298,)},
    113: {"Dream": (307,), "Miner": (324,)},
    121: {"Greshard": (36, 247), "Villager": (53,)},
    133: {CITIZEN: (155,), "Miner": (283,)},
    141: {"Humbleton warrior": (48,), "Miner": (282,)},
    149: {"Alliance member": (175,), "Warrior": (246,)},
    152: {"Draxan": (30, 141), "Miner": (291,)},
    153: {"Bandit": (39, 42, 52), "Alliance member": (175,)},
    154: {"Irma": (36, 251), "Villager": (53,), "Kimindi": (274,)},
    168: {"Thesisa": (257,), "Raenika": (317,)},
}
# ... and where one script holds two of them: {face: {name: the lines and replies that are only theirs}}
SL_MARKS: Dict[int, Dict[str, Tuple[str, ...]]] = {
    118: {"The dying prisoner": ("I'll untie you!", "You're not worth letting loose.", "Uunh....")},
}


def number(portrait: int) -> int:
    """The game's own number of the Loader's PORTRAIT (the sequel's without RAV_PORTRAITS)."""
    return portrait - RAV_PORTRAITS if portrait >= RAV_PORTRAITS else portrait


class NewMap(NamedTuple):
    """A map of ours: its name, and who speaks there under which face, by its number in the game."""
    name: str
    speakers: Dict[int, str]


@lru_cache(maxsize=2)
def new_maps(sequel: bool) -> Dict[int, NewMap]:
    """{area: its NewMap} of the maps added to a game, read once from their layouts (areas/): a talker's face and
    name, "A / B" for one of the game's faces two of them have, and the layout's own "speakers"
    ({"tectuktitlay": "Tectuktitlay"}) for a face that speaks from nowhere. A face of ours that two people share
    has no name here: the talk log learns who it is from the one the party talks to."""
    from . import areas, isles
    out = {}
    for _, layout in areas.saved_layouts("wotr" if sequel else "sl", staged=False, sure=False):
        names: Dict[int, Dict[str, None]] = {}
        for actor in layout.get("actors", []):
            kind = actor["at"][2] if len(actor.get("at", [])) > 2 else None
            stats = kind.get("stats", {}) if isinstance(kind, dict) else {}
            name = actor.get("sheet", {}).get("name") or stats.get("name")
            face = actor.get("face")
            if face is None and isinstance(kind, dict):  # (one of our figures speaks under its own)
                face = str(kind.get("art", "")).split("/")[-1]
            if isinstance(face, str):
                face = isles.face_number(face)
            if name and type(face) is int and face:
                names.setdefault(face, {})[name] = None
        speakers = {face: " / ".join(who) for face, who in names.items() if face < isles.FIRST_FACE or len(who) == 1}
        given = layout.get("speakers")
        if isinstance(given, dict):  # an unknown face is left out: every map's names come through here
            numbers = ((int(face) if face.isdecimal() else isles.face_number(face), name) for face, name in given.items())
            speakers.update((face, name) for face, name in numbers if face and isinstance(name, str))
        out[layout["area"]] = NewMap(layout.get("name", ""), speakers)
    return out


def on_new_map(portrait: int, area: Optional[int]) -> Optional[str]:
    """Who speaks under the Loader's PORTRAIT on the map of ours numbered AREA, or None (the games' own maps)."""
    ours = new_maps(portrait >= RAV_PORTRAITS).get(area)
    return ours.speakers.get(number(portrait)) if ours else None


def named(portrait: int) -> Optional[str]:
    """The one person who speaks with the Loader's PORTRAIT (SL's number, or RAV_PORTRAITS + the sequel's),
    or None (a face shared, or not in its game's tables)."""
    return (RAV_NAMED if portrait >= RAV_PORTRAITS else SL_NAMED).get(number(portrait))


def shared(portrait: int) -> Optional[str]:
    """The role or the two people a shared face (the Loader's PORTRAIT, as named's) stands for, or None."""
    return (RAV_SHARED if portrait >= RAV_PORTRAITS else SL_SHARED).get(number(portrait))


WRITTEN = "A written page"  # (a letter, a book: Wake of the Ravager's parchment, textlog.writing)
NARRATION = "Narration"  # (no one's: the window shows an emblem, not a face, or the face of the one before)


def narrated(portrait: int, text: str, replies: Sequence[str] = ()) -> bool:
    """TEXT isn't said by the one with PORTRAIT, whose face was left there: the story tells it (saidin)."""
    scripts = None if replies else saidin.scripts(portrait >= RAV_PORTRAITS)
    return scripts is not None and scripts.narrated(text)


def told_apart(portrait: int) -> Dict[str, Tuple[int, ...]]:
    """The people the words of a line tell apart under a shared face (the Loader's PORTRAIT): {name: scripts}."""
    return (RAV_PEOPLE if portrait >= RAV_PORTRAITS else SL_PEOPLE).get(number(portrait), {})


def told(portrait: int, text: str, replies: Sequence[str] = (), area: Optional[int] = None) -> Optional[str]:
    """Which of the people with PORTRAIT's shared face says TEXT and is offered REPLIES, by the words alone; None
    where they don't tell (a mumble both prisoners have, the scripts not there to read)."""
    # Short farewells can match the other speaker's script. The inn is in Tyr.
    if portrait == RAV_PORTRAITS + 24:
        if area == 0x32:
            return "Reyhan"
        if area in (0x38, 0x39, 0x3A):
            return "The head digger"
    people = told_apart(portrait)
    if not people:
        return None
    sequel = portrait >= RAV_PORTRAITS
    said = {saidin.plain(words) for words in (text, *replies)}
    for name, marks in ({} if sequel else SL_MARKS.get(portrait, {})).items():
        if said.intersection(marks):
            return name
    scripts = saidin.scripts(sequel)
    if scripts is None:
        return None
    whose = {number: name for name, numbers in people.items() for number in numbers}

    def owner(numbers: FrozenSet[int]) -> Optional[str]:  # (a piece that others say too tells nothing)
        names = {whose.get(n) for n in numbers}
        return names.pop() if len(names) == 1 else None

    names = {owner(numbers) for words in (text, *replies) for numbers in scripts.find(words).values()} - {None}
    return names.pop() if len(names) == 1 else None
