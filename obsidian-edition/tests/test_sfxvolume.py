"""sfxvolume: the sound effects' starting volume in both games, and a loaded game's in the roster; and
Shattered Lands' music volume and its bar's top, which the roster keeps beside it."""
import os
import tempfile
import unittest
from unittest import mock

from dsloader import earlystart, gamepatch, gff, ownsaves, ravager, sfxvolume
from test_core import build_gff

SL_PREF = bytes.fromhex("0100643f64010001000100")  # (Shattered Lands' roster as the game saves it)
RAV_PREF = bytes.fromhex("0000ff3fff01010001")  # (the sequel's CHARSAVE.GFF as GOG installs it)


def roster(pref: bytes) -> bytes:
    return build_gff({("CHAR", 15): b"x" * 8, ("PREF", 100): pref, ("TEXT", 0): b"t"})


def sl_pref(music: int, effects: int, top: int) -> bytes:
    """Shattered Lands' PREF with this music volume, sound effect volume and music bar's top (its +2, +3
    and +4), the rest as the game saves it."""
    return SL_PREF[:2] + bytes((music, effects, top)) + SL_PREF[5:]


class NotNow(earlystart.Alone):
    """A start whose build question was answered Not now."""

    def wanted(self):
        return False


class SfxVolumeTests(unittest.TestCase):

    def test_saved_preferences(self):
        from pathlib import Path
        path = Path(self.folder(SL_PREF), "CHARSAVE.GFF")
        for wrong in (RAV_PREF, SL_PREF, bytes(12)):
            self.assertFalse(sfxvolume.keep_preferences(str(path), wrong))
            self.assertEqual(path.read_bytes(), roster(SL_PREF))
        new = sl_pref(10, 20, 30)
        self.assertTrue(sfxvolume.keep_preferences(str(path), new))
        self.assertEqual(path.read_bytes(), roster(new))

    def setUp(self):
        # Fake games here: the Grey Isles' Act 1 layouts (areas/sl, built in every Shattered Lands
        # start) would fail on them and leave "the new areas" in LEFT_OUT for later tests.
        from pathlib import Path
        from dsloader import areas
        p = mock.patch.object(areas, "LAYOUTS", Path(__file__).resolve().parent / "no-layouts")
        p.start()
        self.addCleanup(p.stop)
    def folder(self, pref: bytes, cloud: bytes = b"") -> str:
        d = tempfile.mkdtemp()
        self.addCleanup(__import__("shutil").rmtree, d)
        with open(os.path.join(d, "CHARSAVE.GFF"), "wb") as f:
            f.write(roster(pref))
        if cloud:
            os.mkdir(os.path.join(d, "cloud_saves"))
            with open(os.path.join(d, "cloud_saves", "charsave.gff"), "wb") as f:
                f.write(roster(cloud))
        return d

    def pref(self, path: str) -> bytes:
        with open(path, "rb") as f:
            return gff.read_gff(f.read())[("PREF", 100)]

    def test_the_patches_start_where_the_levels_say(self):
        """The data the patches write is the levels the roster gets: the sequel's full, Shattered
        Lands' in DOSBox-X 79; both games start at the game's 100 and 63."""
        rav = {p.name: p for p in ravager.PATCHES}["sfx_volume_full"]
        sl = {p.name: p for p in gamepatch.PATCHES}["sfx_volume_dosbox_x"]
        self.assertEqual((rav.original, rav.replacement), (bytes(sfxvolume.GAME), bytes(sfxvolume.FULL)))
        self.assertEqual((sl.original, sl.replacement), (bytes(sfxvolume.GAME), bytes(sfxvolume.SL_DOSBOX_X)))
        self.assertEqual(gamepatch.SFX_VOLUME_DBX, (sl.name,))

    def test_the_notch_is_the_sound_effects_alone(self):
        """The two bytes are the game's MUSIC volume and its SOUND EFFECT volume, not a slider and a volume of
        the sound effects (the game menu's code, 7F549h and 7F678h: the first goes to the music driver's
        routine, which cuts it at 100, and its bar's top is the byte after the two; the second is cut at 127
        and goes to the sound driver). The notch was written as (159, 79): the music volume moved with it,
        which no ear could tell (159 plays as 100) but the game menu could: the game makes the bar's top
        whatever music volume the driver would not take, so a loaded game's music bar had its top at 159: the
        bar under two thirds at full volume, and, with the music switched on in the menu, nine presses of the
        down arrow that did nothing (playtest/logs/2026-12-14-music-volume-notch.md). The notch leaves the
        music where the game has it."""
        sl = {p.name: p for p in gamepatch.PATCHES}["sfx_volume_dosbox_x"]
        self.assertEqual(sfxvolume.SL_DOSBOX_X, (sfxvolume.GAME[0], 79))
        self.assertEqual(sl.replacement[0], sl.original[0])
        self.assertEqual(sfxvolume.GAME[0], sfxvolume.MUSIC_TOP)  # (the game starts its music at the top)
        self.assertEqual(SL_PREF[sfxvolume.TOP_AT], sfxvolume.MUSIC_TOP)  # (and the bar's top there, as saved)

    def test_the_sequels_roster_made_full(self):
        d = self.folder(RAV_PREF)
        self.assertEqual(sfxvolume.set_roster(d, *sfxvolume.ravager_level()), [os.path.join(d, "CHARSAVE.GFF")])
        pref = self.pref(os.path.join(d, "CHARSAVE.GFF"))
        self.assertEqual(pref, bytes.fromhex("0000ff7fff01010001"))  # (the rest as it was)
        self.assertEqual(sfxvolume.set_roster(d, *sfxvolume.ravager_level()), [])  # (once)

    def test_its_date_stays(self):
        """Made anew, an older roster passed for the newer of two (ownsaves.bring; round eleven)."""
        d = self.folder(RAV_PREF)
        path = os.path.join(d, "CHARSAVE.GFF")
        os.utime(path, (1000, 1000))
        self.assertEqual(sfxvolume.set_roster(d, *sfxvolume.ravager_level()), [path])
        self.assertEqual(os.path.getmtime(path), 1000)

    def test_a_volume_the_player_chose_stays(self):
        chosen = bytes.fromhex("0000502801")  # (music 80, effects 40)
        d = self.folder(chosen + RAV_PREF[5:])
        self.assertEqual(sfxvolume.set_roster(d, *sfxvolume.ravager_level()), [])
        self.assertEqual(sfxvolume.set_roster(d, *sfxvolume.sl_level(True)), [])

    def test_shattered_lands_follows_the_engine_both_ways(self):
        d = self.folder(SL_PREF, cloud=SL_PREF)
        paths = [os.path.join(d, "CHARSAVE.GFF"), os.path.join(d, "cloud_saves", "charsave.gff")]
        self.assertEqual(sfxvolume.set_roster(d, *sfxvolume.sl_level(True)), paths)  # (GOG's cloud_saves too)
        for path in paths:
            self.assertEqual(sfxvolume.level(open(path, "rb").read()), sfxvolume.SL_DOSBOX_X)
        self.assertEqual(sfxvolume.set_roster(d, *sfxvolume.sl_level(False)), paths)  # (back for GOG's DOSBox)
        for path in paths:
            self.assertEqual(self.pref(path), SL_PREF)

    def test_a_roster_the_old_notch_wrote_is_put_right(self):
        """A roster the Loader gave (159, 79) before: as it wrote it (the bar's top still the game's 100),
        and as the game saved it after a load (the top 159 too). In DOSBox-X the music is back at the game's
        100 with the bar's top, the effects still the notch's 79; in GOG's DOSBox (and for Dark Sun
        Recompiled) the effects are the game's 63 again as well. Once: a second start changes nothing."""
        for dosbox_x, effects in ((True, 79), (False, 63)):
            for top in (100, 159):
                with self.subTest(dosbox_x=dosbox_x, top=top):
                    d = self.folder(sl_pref(159, 79, top), cloud=sl_pref(159, 79, top))
                    paths = [os.path.join(d, "CHARSAVE.GFF"), os.path.join(d, "cloud_saves", "charsave.gff")]
                    self.assertEqual(sfxvolume.set_roster(d, *sfxvolume.sl_level(dosbox_x)), paths)
                    for path in paths:
                        self.assertEqual(self.pref(path), sl_pref(100, effects, 100))
                    self.assertEqual(sfxvolume.set_roster(d, *sfxvolume.sl_level(dosbox_x)), [])

    def test_what_the_159_left_in_a_roster_is_put_right(self):
        """What a game played on from the old notch's 159 saved (the numbers the play of 14 December read,
        playtest/logs/2026-12-14-music-volume-notch.md): the down arrow pressed in vain (153 down to 105, the
        top following it), the up arrow's 106 with its top, the top left at 159 or at 105 once the down arrow
        had worked, the 255 the menu writes when it cannot read the music driver's volume, an effects volume
        the player set since. A music volume above 100 plays as 100, so 100 is written, and the top is the
        game's 100 again; a music volume the player set under it and an effects volume the player set stay.
        The effects' 79 goes back to the game's 63 for GOG's DOSBox whatever the music volume is."""
        for before, in_x, in_gog in (
                ((153, 79, 153), (100, 79, 100), (100, 63, 100)),
                ((105, 79, 105), (100, 79, 100), (100, 63, 100)),
                ((106, 79, 106), (100, 79, 100), (100, 63, 100)),
                ((255, 79, 159), (100, 79, 100), (100, 63, 100)),
                ((100, 79, 159), (100, 79, 100), (100, 63, 100)),
                ((94, 79, 159), (94, 79, 100), (94, 63, 100)),    # (the music the player's, and it stays)
                ((99, 79, 105), (99, 79, 100), (99, 63, 100)),
                ((159, 92, 159), (100, 92, 100), (100, 92, 100)),  # (the effects the player's)
                ((88, 50, 100), None, None)):                      # (both the player's, the top right: nothing)
            for dosbox_x, after in ((True, in_x), (False, in_gog)):
                with self.subTest(before=before, dosbox_x=dosbox_x):
                    d = self.folder(sl_pref(*before))
                    path = os.path.join(d, "CHARSAVE.GFF")
                    changed = sfxvolume.set_roster(d, *sfxvolume.sl_level(dosbox_x))
                    self.assertEqual(changed, [path] if after else [])
                    self.assertEqual(self.pref(path), sl_pref(*(after or before)))

    def test_the_notch_follows_the_effects_whatever_the_music(self):
        """The notch is the sound effect volume's, so a music volume the player set keeps no roster from it
        (the two were matched as a pair while the first was taken for the effects' slider): with the effects
        the game's 63, a start in DOSBox-X gives them the 79, and a start in GOG's DOSBox takes the 79 back.
        79 is the notch's alone: the game's arrows move the volume in sevens from 63, 127 or 1 (7F678h), and
        none of those reaches it. The music volume stays the player's both ways."""
        d = self.folder(sl_pref(94, 63, 100))
        path = os.path.join(d, "CHARSAVE.GFF")
        self.assertEqual(sfxvolume.set_roster(d, *sfxvolume.sl_level(False)), [])
        self.assertEqual(sfxvolume.set_roster(d, *sfxvolume.sl_level(True)), [path])
        self.assertEqual(self.pref(path), sl_pref(94, 79, 100))
        self.assertEqual(sfxvolume.set_roster(d, *sfxvolume.sl_level(True)), [])
        self.assertEqual(sfxvolume.set_roster(d, *sfxvolume.sl_level(False)), [path])
        self.assertEqual(self.pref(path), sl_pref(94, 63, 100))
        for value in (63, 127, 1):  # (what the arrows can reach: the game's start, the top, the least with sound)
            self.assertNotEqual((sfxvolume.SL_DOSBOX_X[1] - value) % 7, 0)

    def test_a_roster_the_game_left_at_255_gets_the_notch(self):
        """The game's own roster after its menu wrote 255 for a music volume it could not read (as the
        sequel's roster has it, as GOG installs it): the music is written as the 100 it plays as, and the
        effects, still the game's 63, get DOSBox-X's notch, which the 255 kept from them before."""
        d = self.folder(sl_pref(255, 63, 100))
        path = os.path.join(d, "CHARSAVE.GFF")
        self.assertEqual(sfxvolume.set_roster(d, *sfxvolume.sl_level(True)), [path])
        self.assertEqual(self.pref(path), sl_pref(100, 79, 100))
        self.assertEqual(sfxvolume.set_roster(d, *sfxvolume.sl_level(False)), [path])
        self.assertEqual(self.pref(path), SL_PREF)

    def test_the_sequels_music_byte_is_left_as_gog_has_it(self):
        """Wake of the Ravager's roster keeps the 255 its first byte and its bar's top have as GOG installs
        it: its menu has no music volume bar (the bar beside its music note is MESSAGE DELAY, the word at
        DS:26B7h), and nothing of the Loader's put a number of its own there."""
        d = self.folder(RAV_PREF)
        path = os.path.join(d, "CHARSAVE.GFF")
        sfxvolume.set_roster(d, *sfxvolume.ravager_level())
        pref = self.pref(path)
        self.assertEqual((pref[sfxvolume.MUSIC_AT], pref[sfxvolume.TOP_AT]), (255, 255))
        self.assertEqual(sfxvolume.FULL[0], RAV_PREF[sfxvolume.MUSIC_AT])

    def test_the_loader_sets_shattered_lands_roster_for_its_engine(self):
        """prepare_patched_game sets the roster for the engine the game starts in, once the patched
        program is made (here with every other copy left out: the program runs all the same). A start
        that fails leaves the roster: test_audit_prepare's test_a_start_that_fails_leaves_the_roster."""
        from dsloader import dosboxx, launch, wotrart
        d, dos = self.folder(SL_PREF), tempfile.mkdtemp()
        self.addCleanup(__import__("shutil").rmtree, dos)
        self.addCleanup(launch.LEFT_OUT.clear)
        open(os.path.join(d, "DSUN.EXE"), "wb").close()
        path = os.path.join(d, "CHARSAVE.GFF")
        # (the copies in a folder of the test's, never the mod's own dos folder; no look beside for the sequel)
        with mock.patch.object(gamepatch, "write_patched", lambda *a, **k: None), \
                mock.patch.object(launch, "DOS_DIR", dos), mock.patch.object(wotrart, "find_resources", lambda *a: None):
            before = open(path, "rb").read()
            self.assertIsNone(launch.prepare_patched_game(d, {dosboxx.SETTING: dosboxx.DOSBOX_X}, NotNow()))
            self.assertEqual((open(path, "rb").read(), sorted(os.listdir(d))), (before, ["CHARSAVE.GFF", "DSUN.EXE"]))
            self.assertIsNone(launch.prepare_patched_game(d, {dosboxx.SETTING: dosboxx.DOSBOX_X}))
            self.assertEqual(sfxvolume.level(open(path, "rb").read()), sfxvolume.SL_DOSBOX_X)
            self.assertIsNone(launch.prepare_patched_game(d, {dosboxx.SETTING: dosboxx.GOG}))
            self.assertEqual(sfxvolume.level(open(path, "rb").read()), sfxvolume.GAME)

    def test_the_notch_is_dosbox_x_s_alone_not_the_recompiled_programs(self):
        """The effects' starting volume a notch up is for DOSBox-X's mixer (sfxvolume). A start on Dark Sun
        Recompiled got it too whenever DOSBox-X was the settings' engine or one was found, though the game
        was not run in it: the patch in the program and the level in the roster. Dark Sun Recompiled does
        not apply the Sound Blaster's mixer, so the notch changes no sound there (measured, 2026-12-13);
        it keeps the game's own level now, as GOG's DOSBox does, and its copy of the program no longer
        depends on whether a DOSBox-X is found."""
        from dsloader import dosboxx, launch, wotrart
        d, dos = self.folder(SL_PREF), tempfile.mkdtemp()
        self.addCleanup(__import__("shutil").rmtree, dos)
        self.addCleanup(launch.LEFT_OUT.clear)
        open(os.path.join(d, "DSUN.EXE"), "wb").close()
        path = os.path.join(d, "CHARSAVE.GFF")
        skips = []

        def write_patched(source, target, skip=frozenset()):
            skips.append(frozenset(skip) & frozenset(gamepatch.SFX_VOLUME_DBX))
        settings = {dosboxx.SETTING: dosboxx.DOSBOX_X}
        with mock.patch.object(gamepatch, "write_patched", write_patched), \
                mock.patch.object(launch, "DOS_DIR", dos), mock.patch.object(wotrart, "find_resources", lambda *a: None):
            with mock.patch.object(launch, "RECOMPILED_NOW", os.path.join(dos, "dsun")):
                self.assertIsNone(launch.prepare_patched_game(d, dict(settings)))
            self.assertEqual(sfxvolume.level(open(path, "rb").read()), sfxvolume.GAME)
            with mock.patch.object(launch, "RECOMPILED_NOW", None):  # (in DOSBox-X itself: the notch)
                self.assertIsNone(launch.prepare_patched_game(d, dict(settings)))
            self.assertEqual(sfxvolume.level(open(path, "rb").read()), sfxvolume.SL_DOSBOX_X)
        self.assertEqual(skips, [frozenset(gamepatch.SFX_VOLUME_DBX), frozenset()])

    def test_the_sequels_start_sets_its_roster_last(self):
        """Wake of the Ravager's start (launch._prepare_wotr) sets the roster's volume after its copies
        and files are made, as Shattered Lands': a start whose copy can't be made, or whose roster and
        saves can't be converted, leaves the level as it was."""
        from dsloader import launch
        d = self.folder(RAV_PREF)
        path = os.path.join(d, "CHARSAVE.GFF")
        made = {"prepare": lambda *a: None, "widen_files": lambda game_dir: []}

        def held(game_dir):
            raise OSError("file in use")
        with mock.patch.object(launch, "find_game_dir", lambda *a: None):
            for fails in ({"prepare": lambda *a: "not the GOG release's DSUN.EXE"}, {"widen_files": held}):
                with mock.patch.multiple(ravager, **dict(made, **fails)), self.assertRaises(launch.LaunchError):
                    launch._prepare_wotr(d, {})
                self.assertEqual(self.pref(path), RAV_PREF, "after a failed " + next(iter(fails)))
            with mock.patch.multiple(ravager, **made):
                launch._prepare_wotr(d, {})
        self.assertEqual(sfxvolume.level(open(path, "rb").read()), sfxvolume.FULL)
        self.assertEqual(self.pref(path)[sfxvolume.DIFFICULTY_AT], sfxvolume.BALANCED)

    def test_a_new_sequel_starts_balanced(self):
        """GOG's roster holds Easy, which the first load gave a game begun at Balanced: every foe with half
        the hit points it had before (played 2026-12-28)."""
        d = self.folder(RAV_PREF, cloud=RAV_PREF)
        paths = [os.path.join(d, "CHARSAVE.GFF"), os.path.join(d, "cloud_saves", "charsave.gff")]
        self.assertEqual(sfxvolume.start_balanced(d), paths)
        for path in paths:
            self.assertEqual(self.pref(path), b"\1" + RAV_PREF[1:])  # (the rest as it was)
        self.assertEqual(sfxvolume.start_balanced(d), [])  # (once)

    def test_easy_stays_once_there_is_a_save(self):
        """Easy may be the player's choice then. Quick saves and autosaves (SAVQ) count, wherever they are."""
        for where, name in (("", "SAVE01.SAV"), ("", "savq07.sav"), ("cloud_saves", "SAVB02.SAV")):
            with self.subTest(where=where, name=name):
                d = self.folder(RAV_PREF, cloud=RAV_PREF)
                open(os.path.join(d, where, name), "wb").close()
                self.assertEqual(sfxvolume.start_balanced(d), [])
        d, own = self.folder(RAV_PREF), tempfile.mkdtemp()
        self.addCleanup(__import__("shutil").rmtree, own)
        open(os.path.join(own, "SAVQ01.SAV"), "wb").close()
        with mock.patch.object(ownsaves, "folder", lambda *a: own):
            self.assertEqual(sfxvolume.start_balanced(d), [])

    def test_a_harder_game_stays(self):
        for difficulty in (1, 2, 3):
            self.assertEqual(sfxvolume.start_balanced(self.folder(bytes((difficulty,)) + RAV_PREF[1:])), [])

    def test_no_roster_or_no_pref_changes_nothing(self):
        d = tempfile.mkdtemp()
        self.addCleanup(os.rmdir, d)
        self.assertEqual(sfxvolume.set_roster(d, *sfxvolume.ravager_level()), [])
        self.assertIsNone(sfxvolume.level(build_gff({("CHAR", 15): b"x"})))
        self.assertIsNone(sfxvolume.level(build_gff({("PREF", 100): b"\0\0\x64"})))  # (too short)
        with open(os.path.join(d, "CHARSAVE.GFF"), "wb") as f:
            f.write(b"not a gff")
        self.addCleanup(os.remove, os.path.join(d, "CHARSAVE.GFF"))
        self.assertEqual(sfxvolume.set_roster(d, *sfxvolume.ravager_level()), [])


if __name__ == "__main__":
    unittest.main()
