"""Steady pace in Wake of the Ravager, its switch on and off (the Options tab's "Steady pace", steady_pace;
Shattered Lands' own tests are test_gamepatch's test_steady_pace and test_launch's). With the box ticked the
sequel's program is copied with the map frame's two far calls made DSCLOG2's (its sites 233 and 234: walking
at full speed, a late frame's next left undrawn); unticked, both calls stay the game's own. The switch is read
once a start, as the copy is made (ravager.prepare), so the tests look at the copy's bytes: of a made-up
program, and, with DSUN_WOTR naming the player's own Wake of the Ravager folder (never in the repository),
of the game's."""

import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import gamepatch, launch, ravager, ravportraits, sfxvolume  # noqa: E402

WOTR = os.environ.get("DSUN_WOTR")
PACE = frozenset(gamepatch.STEADY_PACE)
# The map frame's two far calls in the sequel's program: where, the call's first three bytes (the game's own),
# and DSCLOG2's site put over them (INT F5h and the site's number)
CALLS = {"pace_pass": (0x21AB6, bytes.fromhex("9ab92b"), bytes((0xCD, ravager.VEC_SITE, 233))),
         "pace_draw": (0x21AFA, bytes.fromhex("9a7814"), bytes((0xCD, ravager.VEC_SITE, 234)))}


def made_up_game(folder):
    """FOLDER a Wake of the Ravager folder for the copy's maker: a DSUN.EXE of the game's size holding nothing
    but the bytes each of the Loader's patches expects where it expects them."""
    data = bytearray(ravager.WOTR_SIZE)
    for p in ravager.PATCHES:
        data[p.offset:p.offset + len(p.original)] = p.original
    with open(os.path.join(folder, "DSUN.EXE"), "wb") as f:
        f.write(data)
    return folder


class SteadyPaceTests(unittest.TestCase):
    def copies(self, start, game_dir):
        """The sequel's program as START(game folder, dos folder, settings) copies it from GAME_DIR, with the
        switch on (the default) and off: the two DSUNLOG2.EXE files' bytes. The start's slow copies of the
        game's data are stood in for (the program is all the switch changes)."""
        def writer(name, answer=()):
            def write(game_dir, dest, *rest):
                with open(dest, "wb") as f:
                    f.write(name.encode())
                return list(answer)
            return write
        out = []
        for settings in ({}, {"steady_pace": False}):
            with tempfile.TemporaryDirectory() as dos, \
                    mock.patch.object(ravager, "write_resources", writer("resources", ("light_slot", ravportraits.SKIP))), \
                    mock.patch.object(ravager, "write_scripts", writer("scripts")), \
                    mock.patch.object(ravager, "write_objects", writer("objects")), \
                    mock.patch.object(ravager, "write_regions", return_value=[]), \
                    mock.patch.object(ravager, "write_pointer"):
                start(game_dir, dos, settings)
                with open(os.path.join(dos, ravager.PATCHED_EXE), "rb") as f:
                    out.append(f.read())
        return out

    def check(self, on, off):
        """ON has DSCLOG2's two sites, OFF the game's two calls, and the copies differ nowhere else."""
        for name, (offset, call, site) in CALLS.items():
            self.assertEqual(on[offset:offset + 3], site, name)
            self.assertEqual(off[offset:offset + 3], call, name)
        self.assertEqual([at for at in range(len(on)) if on[at] != off[at]],
                         [at for offset, _, _ in CALLS.values() for at in range(offset, offset + 3)])

    def test_the_two_patches_are_the_map_frames_calls(self):
        """The patches the switch is for (gamepatch.STEADY_PACE, Shattered Lands' names): in the sequel's
        table, each a far call's first three bytes made DSCLOG2's site, its relocated segment left."""
        by = {p.name: p for p in ravager.PATCHES}
        for name, (offset, call, site) in CALLS.items():
            self.assertEqual((by[name].offset, by[name].original, by[name].replacement), (offset, call, site), name)

    def test_off_leaves_out_the_two_patches_and_nothing_else(self):
        """What a start leaves out (ravager.skipped): neither of them by default or with the box ticked; with
        it unticked both, and whatever else it left out before."""
        on = ravager.skipped({})
        self.assertEqual(on & PACE, frozenset())
        self.assertEqual(ravager.skipped({"steady_pace": True}), on)
        self.assertEqual(ravager.skipped({"steady_pace": False}), on | PACE)

    def test_the_copy_on_and_off(self):
        """The copy a start makes (ravager.prepare) of a made-up program."""
        def start(game_dir, dos, settings):
            self.assertIsNone(ravager.prepare(game_dir, dos, settings))
        with tempfile.TemporaryDirectory() as game_dir:
            self.check(*self.copies(start, made_up_game(game_dir)))

    def test_every_start_reads_the_players_switch(self):
        """What every start of the sequel does first, whatever runs it (launch._prepare_wotr), with the
        settings as the Options tab saved them: the copy in the Loader's dos folder has the game's calls with
        the box unticked. (The roster's and the saves' part of the start is stood in for.)"""
        def start(game_dir, dos, settings):
            with mock.patch.object(launch, "DOS_DIR", dos), mock.patch.object(launch, "find_game_dir", lambda *given: None), \
                    mock.patch.object(ravager, "widen_files"), mock.patch.object(sfxvolume, "set_roster"):
                launch._prepare_wotr(game_dir, settings)
        with tempfile.TemporaryDirectory() as game_dir:
            self.check(*self.copies(start, made_up_game(game_dir)))

    @unittest.skipUnless(WOTR, "DSUN_WOTR: the player's Wake of the Ravager folder")
    def test_the_games_own_program_on_and_off(self):
        """The same of the game's DSUN.EXE: the two far calls are where the patches say, and the copy made
        with the box unticked has them as the game does."""
        with open(ravager.find_file(WOTR, "DSUN.EXE"), "rb") as f:
            game = f.read()
        for name, (offset, call, _) in CALLS.items():
            self.assertEqual(game[offset:offset + 3], call, name)

        def start(game_dir, dos, settings):
            self.assertIsNone(ravager.prepare(game_dir, dos, settings))
        on, off = self.copies(start, WOTR)
        self.check(on, off)
        for offset, _, _ in CALLS.values():
            self.assertEqual(off[offset:offset + 5], game[offset:offset + 5])  # (the whole call: its segment too)
            self.assertEqual(on[offset + 3:offset + 5], game[offset + 3:offset + 5])  # (the segment DOS relocates)


if __name__ == "__main__":
    unittest.main()
