"""The dialogue portraits' names (dsloader/speakers.py): the tables hold together, and, with the games' files
(DSUN_SL, DSUN_WOTR: skipped without them), every face a script of either game shows has a
name (but two silent ones), and every face named is one a script shows."""

import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import areas, art, gff, gpl, isles, saidin, speakers  # noqa: E402

# Faces a script shows that never have a line under them (no one to name): the sequel's 123 (GPL 53), set
# just before another face takes the window
SILENT = {False: set(), True: {123}}
# Faces only the Loader's copy of GPLDATA has (named for the Journal, shown by no stock script): Celgor's own
# (celgor.FACE)
LOADER_FACES = {False: {121}, True: set()}
# Faces a script gives only by a number it keeps (the sequel's number 15, in GPL 148, 155 and 175: Tyr's traders and
# passers-by, the Veiled Alliance's members)
GIVEN_FACES = {False: set(), True: {9, 14, 26, 130, 135, 136, 169}}


def places_spoken(folder: str) -> dict:
    """{portrait: the scripts it has a line in}, as faces_spoken reads them."""
    with open(os.path.join(folder, "GPLDATA.GFF"), "rb") as f:
        scripts, field_types = gpl.load_scripts(f.read())
    seen: dict = {}
    for (kind, number), data in scripts.items():
        face = None
        for op in gpl.walk(gpl.decode(data, field_types)):
            if op.code == 0x54:
                face = op.args[0][1] if op.args[0][0] == "n" else None
            elif op.code == 0x4F and face and any(s not in ("MORE", "CLEAR", "END") for s in gpl.strings(op.args[1:])):
                seen.setdefault(face, set()).add(number)
    return seen


def faces_spoken(folder: str) -> dict:
    """{portrait: lines shown under it}, every script in FOLDER's GPLDATA.GFF read in order."""
    with open(os.path.join(folder, "GPLDATA.GFF"), "rb") as f:
        scripts, field_types = gpl.load_scripts(f.read())
    seen: dict = {}
    for data in scripts.values():
        face = None
        for op in gpl.decode(data, field_types):
            for sub in gpl.walk(op):
                value = sub.args[0] if sub.code == 0x54 and sub.args else None
                if value is not None:
                    face = value[1] if isinstance(value, tuple) and value[0] == "n" else None
                    if face:
                        seen.setdefault(face, 0)
                elif sub.code == 0x4F and face:
                    seen[face] += sum(1 for s in gpl.strings(sub.args[1:]) if s not in ("MORE", "CLEAR", "END"))
    return seen


class TablesTests(unittest.TestCase):
    def test_a_face_named_or_shared_never_both(self):
        for sequel, (named, shared) in ((False, (speakers.SL_NAMED, speakers.SL_SHARED)),
                                        (True, (speakers.RAV_NAMED, speakers.RAV_SHARED))):
            with self.subTest(sequel=sequel):
                self.assertFalse(set(named) & set(shared))
                self.assertTrue(all(name.strip() for name in list(named.values()) + list(shared.values())))
                self.assertNotIn(0, set(named) | set(shared))  # (0: the emblem, narration)

    def test_a_face_told_apart_is_a_shared_one(self):
        for people, shared in ((speakers.SL_PEOPLE, speakers.SL_SHARED), (speakers.RAV_PEOPLE, speakers.RAV_SHARED)):
            self.assertLessEqual(set(people), set(shared))
            for face, who in people.items():
                scripts = [n for numbers in who.values() for n in numbers]
                self.assertEqual(len(scripts), len(set(scripts)), f"face {face}: a script given to two people")
        self.assertLessEqual(set(speakers.SL_MARKS), set(speakers.SL_PEOPLE))

    def test_inn_and_mine(self):
        self.assertEqual(speakers.told(10024, "", area=0x32), "Reyhan")
        self.assertEqual(speakers.told(10024, "", area=0x38), "The head digger")

    def test_wake_trader_and_children(self):
        self.assertEqual(speakers.named(10033), "Trader")
        self.assertEqual(speakers.told_apart(10066)["Winter / Prosser"], (227,))
        self.assertEqual(speakers.told_apart(10066)["Prosser"], (233,))

    def test_lookups(self):
        self.assertEqual(speakers.named(119), "The Announcer")
        self.assertIsNone(speakers.named(6))
        self.assertEqual(speakers.shared(6), "Guard")
        self.assertEqual(speakers.named(speakers.RAV_PORTRAITS + 18), "Uhubito")
        self.assertIsNone(speakers.named(speakers.RAV_PORTRAITS + 119 + 1000))


class NewMapTests(unittest.TestCase):
    """On a map of ours a face is the layout's person: Draj's Chimali spoke as Old One-Eye in the talk log
    (played, 2026-12-23)."""

    def setUp(self):
        from unittest import mock
        layout = {"area": 17, "name": "Market of Draj", "speakers": {"32": "The king", "tectuktitlay": "Tectuktitlay"}, "actors": [
            {"at": [0, 0, 118], "face": 27, "sheet": {"name": "Chimali"}},
            {"at": [0, 0, 90], "face": 90, "sheet": {"name": "Drajian Guard"}},
            {"at": [0, 0, 90], "face": 90, "sheet": {"name": "Drajian Guard"}},
            {"at": [0, 0, 126], "face": 82, "sheet": {"name": "Captive"}},
            {"at": [0, 0, {"art": "x/pilot", "base": 105, "stats": {"name": "Old Pilot"}}], "face": 82},
            {"at": [0, 0, {"art": "x/son", "base": 78, "stats": {"name": "Heir"}}], "face": "son"},
            {"at": [0, 0, {"art": "grey-isles/druid", "base": 17, "stats": {"name": "Druid"}}]},
            {"at": [0, 0, {"art": "grey-isles/patriarch", "base": 78, "stats": {"name": "Prisoner"}}]},
            {"at": [0, 0, {"art": "grey-isles/patriarch", "base": 78, "stats": {"name": "Patriarch"}}]}]}
        patch = mock.patch("dsloader.areas.saved_layouts", lambda game, staged=True, sure=True: [("a.json", layout)] if game == "sl" else [])
        patch.start()
        self.addCleanup(patch.stop)
        # (the journal heads an entry with the name areaquests reads, which follows a map saved while the Loader is open)
        named = mock.patch("dsloader.areaquests.maps", lambda game: ((17, layout["name"], ()),) if game == "sl" else ())
        named.start()
        self.addCleanup(named.stop)
        speakers.new_maps.cache_clear()
        self.addCleanup(speakers.new_maps.cache_clear)

    def test_its_people_have_their_names(self):
        # (the prisoner and the patriarch share a face of ours: naming both would give the prisoner away)
        self.assertEqual(speakers.new_maps(False)[17].speakers,
                         {27: "Chimali", 32: "The king", 82: "Captive / Old Pilot", 90: "Drajian Guard",
                          isles.face_number("son"): "Heir", isles.face_number("druid"): "Druid",
                          isles.face_number("tectuktitlay"): "Tectuktitlay"})
        self.assertIsNone(speakers.on_new_map(27, 60))
        self.assertIsNone(speakers.on_new_map(speakers.RAV_PORTRAITS + 27, 17))

    def test_a_bad_face_costs_only_itself(self):
        from unittest import mock
        from types import SimpleNamespace
        from dsloader import dicelog
        for given, kept in (({"nobody": "Guard", "32": "The king", "33": 5}, {32: "The king"}), (["Guard"], {})):
            for sequel in (False, True):
                speakers.new_maps.cache_clear()
                layout = {"area": 17, "speakers": given}
                with mock.patch("dsloader.areas.saved_layouts", lambda game, staged, sure=True, found=layout: [(None, found)]):
                    self.assertEqual(speakers.new_maps(sequel)[17].speakers, kept)
                    log = SimpleNamespace(speaker_names={}, learned_speakers={})
                    face = 27 + (speakers.RAV_PORTRAITS if sequel else 0)
                    self.assertTrue(dicelog.DiceLog.speaker(log, face, 1))

    def test_the_log_and_the_journal(self):
        from types import SimpleNamespace
        from dsloader import dicelog, journal, quests
        log = SimpleNamespace(speaker_names={33: "Algy"}, learned_speakers={82: "Izgg"})
        name = lambda portrait, area=None: dicelog.DiceLog.speaker(log, portrait, area)  # noqa: E731
        self.assertEqual([name(27, 17), name(27, 60), name(27), name(82, 17), name(82, 60), name(33, 17)],
                         ["Chimali", "Old One-Eye", "Old One-Eye", "Captive / Old Pilot", "Bowyer", "Algy"])
        self.assertEqual([journal.region_name(n, quests.SL) for n in (17, 41, 31)],
                         ["Market of Draj", "The slave pens", "Cedrilte"])
        self.assertEqual(journal.region_name(17, quests.WOTR), "Area 11h")


class OurFacesTests(unittest.TestCase):
    def test_each_has_a_number_of_its_own_and_every_colour_in_both_games(self):
        numbers = [isles.face_number(name) for name in isles.FACES]
        self.assertEqual(numbers, sorted(set(numbers)))
        self.assertTrue(isles.FIRST_FACE <= numbers[0] and numbers[-1] < 256)
        self.assertEqual((isles.face_number("heir"), isles.face_number("kank")), (isles.face_number("son"), 0))
        for name in isles.DRAJ_FACES + isles.KIND_FACES + isles.LATE_FACES:
            face = isles.chunk(f"sl/{name}/talk.chunk", False)
            self.assertEqual(art.decode_frame(face)[:2], (32, 32), name)
            self.assertTrue(all(p is not None for row in isles.mapped_face(face) for p in row), name)

    def test_draj_shows_and_names_them(self):
        for area, given in ((48, ("maxtlixoco", "tionaca", "chimali", "tectuktitlay")), (11, ("chimali",))):
            for name in given:
                self.assertEqual(speakers.on_new_map(isles.face_number(name), area), name.capitalize())
        self.assertEqual(speakers.on_new_map(isles.face_number("draj-serf"), 11), "Serf")
        # (the game's own warrior speaks here first, and the log took his face for the Serf's: played 2026-12-23)
        self.assertEqual(speakers.on_new_map(39, 11), "Warrior")
        self.assertEqual(speakers.on_new_map(isles.face_number("jaguar-warrior"), 46), "Jaguar Warrior")

    def test_nobody_on_our_maps_talks_under_the_plain_emblem(self):
        # (portrait 0 is a stone emblem, and the talk log heads its lines "[Narration]")
        for file, layout in areas.saved_layouts("sl", staged=False):
            for actor in layout.get("actors", []):
                kind = actor["at"][2] if len(actor["at"]) > 2 else None
                name = actor.get("sheet", {}).get("name")
                own = ""
                if isinstance(kind, dict):  # (one of our figures speaks under its own)
                    name = name or kind.get("stats", {}).get("name")
                    own = "giant" if kind["art"] == "ssi/giant" else kind["art"].split("/")[-1]
                if actor.get("talk") and name:  # (chests and signs talk without a name)
                    face = actor.get("face", own)
                    self.assertTrue(isles.face_number(face) if isinstance(face, str) else face, (file, name))


class GameFilesTests(unittest.TestCase):
    def test_our_faces_take_numbers_neither_game_uses(self):
        for folder in filter(None, (os.environ.get("DSUN_SL"), os.environ.get("DSUN_WOTR"))):
            with open(os.path.join(folder, "GPLDATA.GFF"), "rb") as f:
                stock = max(n for kind, n in gff.read_gff(f.read()) if kind == "PORT")
            self.assertLess(stock, isles.FIRST_FACE)

    @unittest.skipUnless(os.environ.get("DSUN_SL"), "needs DSUN_SL, the Shattered Lands folder")
    def test_the_journal_has_their_pictures(self):
        pictures = art.GameArt(os.environ["DSUN_SL"])
        for name in isles.FACES:
            self.assertTrue(pictures.portrait(isles.face_number(name)), name)

    def check(self, folder, sequel):
        spoken = faces_spoken(folder)
        named = set(speakers.RAV_NAMED if sequel else speakers.SL_NAMED)
        shared = set(speakers.RAV_SHARED if sequel else speakers.SL_SHARED)
        self.assertEqual(set(spoken) - named - shared, SILENT[sequel], "faces shown with no name")
        # (the silent ones stay silent: a script that gives one a line needs its name)
        self.assertEqual({face: spoken.get(face) for face in SILENT[sequel]},
                         {face: 0 for face in SILENT[sequel]}, "a silent face has lines now: name it")
        self.assertEqual((named | shared) - set(spoken) - LOADER_FACES[sequel] - GIVEN_FACES[sequel], set(), "names for faces no script shows")

    def tell(self, folder, sequel):
        """Every line of a script that is one person's has that person's name, or none; and each has a line that does."""
        from unittest import mock
        first = speakers.RAV_PORTRAITS if sequel else 0
        found, wrong = set(), []
        path = os.path.join(folder, "GPLDATA.GFF")
        with open(path, "rb") as f:
            scripts, field_types = gpl.load_scripts(f.read())
        with mock.patch.object(saidin, "_path", lambda sequel: path), mock.patch.dict(saidin._kept, clear=True):
            for face, people in (speakers.RAV_PEOPLE if sequel else speakers.SL_PEOPLE).items():
                for name, numbers in people.items():
                    for number in numbers:
                        for op in gpl.walk(gpl.decode(scripts["GPL ", number], field_types)):
                            for said in gpl.strings(op.args) if op.code == 0x4F else ():
                                who = speakers.told(first + face, said)
                                if who == name:
                                    found.add((face, name))
                                elif who and face not in speakers.SL_MARKS:
                                    wrong.append((face, number, who, said))
        self.assertEqual(wrong, [])
        people, shared = ((speakers.RAV_PEOPLE, speakers.RAV_SHARED) if sequel else (speakers.SL_PEOPLE, speakers.SL_SHARED))
        # (Sirah was "Sirah / miner" in her own talk: a playtest, 2026-12-27. The rest are single narrated lines)
        spoken = places_spoken(folder)
        self.assertEqual({(face, number) for face, name in shared.items() if " / " in name
                          for number in spoken.get(face, ()) if number not in {n for who in people[face].values() for n in who}},
                         set(), "talk under a face of two names that no one is given")
        self.assertEqual({(face, name) for face, people in (speakers.RAV_PEOPLE if sequel else speakers.SL_PEOPLE).items()
                          for name in people} - found, set(), "people no line tells")

    @unittest.skipUnless(os.environ.get("DSUN_SL"), "needs DSUN_SL, the Shattered Lands folder")
    def test_the_words_tell_shattered_lands_people_apart(self):
        self.tell(os.environ["DSUN_SL"], False)

    @unittest.skipUnless(os.environ.get("DSUN_WOTR"), "needs DSUN_WOTR, the Wake of the Ravager folder")
    def test_the_words_tell_the_sequels_people_apart(self):
        self.tell(os.environ["DSUN_WOTR"], True)

    @unittest.skipUnless(os.environ.get("DSUN_WOTR"), "needs DSUN_WOTR, the Wake of the Ravager folder")
    def test_those_the_playtest_met(self):
        from unittest import mock
        path = os.path.join(os.environ["DSUN_WOTR"], "GPLDATA.GFF")
        with mock.patch.object(saidin, "_path", lambda sequel: path), mock.patch.dict(saidin._kept, clear=True):
            for face, said, who in ((34, "Greetings, Meggyn. My name is Sirah.", "Sirah"),
                                    (34, "Welcome once again to the Mothersmilk Mine", "Miner"),
                                    (51, "Kill them yourself, Kalaobuta! If your security is so lax as to allow this", "Gripnens"),
                                    (52, "We must be convincing, Gripnens. The Tyrians hunger for defilers' power.", "Draxan templar")):
                self.assertEqual(speakers.told(speakers.RAV_PORTRAITS + face, said), who, said)
        self.assertEqual(speakers.RAV_SHARED[9], speakers.CITIZEN)  # (Zytka, who was "Someone")

    @unittest.skipUnless(os.environ.get("DSUN_SL"), "needs DSUN_SL, the Shattered Lands folder")
    def test_shattered_lands(self):
        self.check(os.environ["DSUN_SL"], False)

    @unittest.skipUnless(os.environ.get("DSUN_WOTR"), "needs DSUN_WOTR, the Wake of the Ravager folder")
    def test_wake_of_the_ravager(self):
        self.check(os.environ["DSUN_WOTR"], True)


if __name__ == "__main__":
    unittest.main()
