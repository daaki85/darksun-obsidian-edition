"""Who each dialogue portrait is, in both games, from a read of every script line shown with it.

The game's dialogue window shows only a face (a script's command 54h names the portrait), never a name. These
tables were made by reading every script of both games' GPLDATA.GFF in order, each spoken line with the face
it is shown under, and naming each face from what is said under it ("I'm Kurzak, leader of the guards", the
replies' "You must be Magnolia", the narration's "Kurzak glances quickly at Mirlon") and from the pictures.
The method, the order the names come in and how to check the tables again: DEVELOPMENT-SCREENS.md's "Who
each portrait is" (test_speakers reads both games' scripts and fails on a face with lines and no name).

Two tables a game:
  * NAMED: a face only one person in the game speaks with. Its name stands over a name the Loader learns
    (a talk is often started on someone else: the Announcer calls out mid-fight, "started on" a fighter;
    Kurzak's call to the arena runs on no one), and none is learned for it;
  * SHARED: a face the game gives to several people (a guard's, a villager's) or to two named ones. A name
    learned from a talk started on its speaker (DiceLog._follow_talk) wins; else this name, a role or "A / B"
    for the two it can be.
On a map of ours the people speak under the games' faces too, so there the map's own names stand over both
tables (new_maps), and nothing is learned from them: Draj's Captives have a villager's face.
A name the player gives a face (settings.json's "speakers") wins over both. Shattered Lands' tables are keyed
by its portrait numbers, the sequel's by its own numbers. The Loader keeps a sequel face as RAV_PORTRAITS + the
game's number (ravlog.SequelText), and named, shared and number take that number: so the two games' names never
mix, and one lookup serves both."""

from functools import lru_cache
from typing import Dict, NamedTuple, Optional

# The sequel's dialogue portraits are its own (its PORTRAIT numbers aren't SL's faces): the Loader keeps them
# as RAV_PORTRAITS + the number, so the names given and learned (settings.json's "speakers", "speakers_learned")
# stay apart from Shattered Lands', and none of SL's own (SL_NAMED) is taken for one of them.
RAV_PORTRAITS = 10000

# Shattered Lands: a face, one person
SL_NAMED: Dict[int, str] = {
    3: "Mirlon", 5: "Kurzak", 12: "The Tari chief", 13: "The chief's daughter",
    15: "Nestmaster Churrr", 17: "Mikquetzl", 18: "The Master of the Watergate", 21: "Dagolar's prisoner",
    25: "Dagolar", 27: "Old One-Eye", 30: "Laussa", 31: "Jasmine", 33: "Algernon",
    35: "The Druid of the Steaming Waters", 36: "The Drajian templar", 37: "Commander Arant", 40: "Dakaren",
    49: "Tobrian", 51: "Madame Larissa", 54: "Drisana", 56: "Katura", 61: "Chahl", 62: "Uskuye",
    64: "Chaya", 65: "Mehtar", 66: "Kwerin", 67: "Krikor", 70: "Prince Clikk-tunk!", 71: "Queen Cheee-smak-tunk!",
    75: "Chaero", 76: "The Wyvern Master", 77: "Tara", 78: "The Druid of the Howling Wind", 79: "Wyrmias",
    80: "Wyrmias", 85: "Blind One", 94: "The genie", 95: "Arantarl", 96: "The Outcast",
    99: "The mayor of Gedron", 100: "Legcrusher", 105: "Demothi", 108: "Loweman", 109: "Nnamdi", 110: "Toonuu",
    113: "Jark", 116: "Merzol", 117: "Dinos", 118: "Semyon", 119: "The Announcer",
    121: "Celgor",  # (the Loader's own: celgor.FACE)
}

# Shattered Lands: a face the game gives to several people
SL_SHARED: Dict[int, str] = {
    1: "The Trustee", 2: "Scar", 4: "Nirveli / Tuketu", 6: "Guard", 8: "Tari", 9: "Tari", 10: "Skull Temple guard",
    11: "Skull Elder", 14: "Low warren Tari", 16: "Mikquetzl's worshipper", 19: "The Bridge of Memory",
    20: "Cedrilte villager", 22: "The statue", 23: "The statue", 24: "The statue", 26: "Serf / Dominy",
    28: "Drajian soldier", 29: "Ssurran", 32: "Magera", 38: "Karas / Gedron villager", 39: "Warrior",
    41: "Teaquetzl elder / the ranger", 42: "Spirit", 43: "Villager", 44: "Freed slave", 45: "Keldar / Theofil",
    46: "Drajian templar", 47: "Slaver", 48: "Hototo", 50: "Caravan guard", 53: "Weaponsmith",
    55: "Metiklt / Hesutu", 57: "Alhena / Lukyan", 58: "Makhlad / Tidzio", 59: "Melkor", 60: "Father Garyn",
    63: "The visionary", 68: "Mindhome folk", 69: "Dark spider", 72: "Cursed prisoner", 73: "Inner Eye follower",
    74: "Guard", 81: "Linara / Gilal", 82: "Bowyer", 83: "Kharn raider", 86: "Balkazar's guard", 87: "Babau",
    88: "Balkazar / Egrus", 91: "Psurlon", 92: "The hermit / Kalinin", 93: "Fighter", 103: "Teaquetzl soldier",
    114: "Teaquetzl villager", 120: "Ghost",
    7: "Pehtucl",
    52: "Kel",
    84: "Tanelyv",
}

# Wake of the Ravager (its own portrait numbers): a face, one person
RAV_NAMED: Dict[int, str] = {
    1: "Dariya", 2: "Dmitri", 3: "Firegazer", 4: "Jerrid", 6: "Boric", 7: "Silvain", 8: "Matthias Morthen",
    10: "Granger", 11: "Jumah", 12: "Wren", 15: "Kovar's servant", 16: "Gilad", 17: "Helmine", 18: "Uhubito",
    20: "Bohumir", 21: "Aleka", 22: "Zhur", 23: "Notaku", 25: "Satinka", 27: "Brotel", 28: "Soothsurg",
    29: "Blick", 30: "Glade", 31: "Kiril", 32: "Masina Windcaller", 33: "The Alliance trader", 35: "Asim Drac",
    36: "Velden", 39: "Donno", 40: "Donno", 42: "Kovar", 45: "Galinix", 46: "Mug", 47: "The Lord Warrior",
    54: "Bakula",  # (the opening talk's, script 146; Arslan names her in script 131; the face's only use)
    58: "Shandel", 61: "Raenika",
    63: "Aravinda", 70: "Fori", 72: "Snaggle", 79: "Heroga", 80: "Fayina", 83: "El", 84: "El", 88: "Cleave",
    89: "Zorani", 90: "Jakath", 93: "Zeegrat", 97: "Grimmel", 98: "Winchester", 99: "Slobogan", 
    107: "Stitches", 108: "Drisha", 109: "Generoe", 118: "Melantha", 119: "Quelles", 120: "Alhena",
    122: "Utella", 124: "The Elder Brain", 127: "Gamemaster Yiss", 131: "Acar", 132: "Arslan", 134: "Surrakina",
    139: "Traxiss", 140: "Leaftop", 142: "Oredon", 143: "The Sultan", 145: "Chander", 146: "Ulbin", 151: "Romila",
    157: "Paviss", 158: "Tantris", 160: "Proctor", 161: "Jestris", 162: "Solurnis", 166: "Halla", 167: "Runner",
    177: "Galinix", 178: "Garzak", 179: "Hiuwar",
}

# Wake of the Ravager: a face the game gives to several people
RAV_SHARED: Dict[int, str] = {
    5: "Magnolia", 19: "Davin / miner", 24: "Reyhan", 34: "Sirah / miner", 37: "Gargal", 41: "Draxan soldier",
    43: "Shopkeeper", 44: "Ikibod / Abelard", 48: "Sorrows guard", 49: "Sick miner", 50: "Draxan defiler",
    51: "Shaima Kranix / Draxan", 52: "Draxan templar", 55: "Frangel / miner", 56: "Miner",
    57: "Draxan templar", 59: "Merchant", 60: "Sorrows guard", 62: "Draxan", 64: "Miner", 65: "Asquir",
    66: "Winter / Prosser", 67: "Rovel", 68: "Alliance member", 69: "Verini rebel", 71: "Ladle",
    73: "Nortemus / Zydeko", 74: "Trader", 75: "Traveller", 76: "Acayib / guard", 77: "The Lady", 81: "Oberhan",
    82: "Scout / miner", 86: "Freed miner", 87: "Cleave", 91: "Alliance member", 92: "Melody", 94: "Ptar",
    95: "Miner", 96: "Temple guardian", 100: "Verini guard", 101: "Rhone / Talo", 102: "Verini",
    103: "Yerath / Kell", 104: "Elovan / Xarax", 105: "Verini guard", 110: "Alliance member", 111: "Guard",
    112: "Beggar", 113: "Dream", 115: "Thug", 116: "Thug", 117: "Miner", 121: "Greshard", 125: "Mind flayer",
    126: "Mind flayer", 128: "Mind flayer", 129: "Mind flayer", 133: "Miner", 137: "Yuan-ti", 138: "Yuan-ti",
    141: "Humbleton warrior", 144: "Spy", 147: "Miner boss", 149: "Warrior", 150: "Traveller", 152: "Draxan",
    153: "Bandit", 154: "Irma / Kimindi", 156: "Jann guard", 159: "Yuan-ti guard", 163: "Yuan-ti", 164: "Voice",
    165: "Mind flayer", 168: "Thesisa / Raenika", 170: "Nnamdi", 173: "Voice", 175: "Islander",
    106: "Keign",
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
