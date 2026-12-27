"""Wake of the Ravager's leftover playtest finds (2026-12-27): the view put back on the party (ravview.py), and the talks
and scenes mended in ravscripts.SCRIPT_DETOURS."""

import os
import struct
import unittest

from dsloader import gpl, ravager, ravscripts, ravview, scriptfixes, targeting, widesheet

WOTR = os.environ.get("DSUN_WOTR", "")
HDR = 0x20000
NAMES = ("order_asks_again", "order_glad_once", "thugs_leave_alone", "thugs_talked", "silent_steps_seldom", "alhena_guards_watch",
         "murderers_attack", "armor_only_ordered", "acar_hands_the_note", "cup_to_the_pack", "mushroom_to_the_pack",
         "masina_asked_again", "ptar_nothing_to_give", "sultans_guards_faces")


class Guest:
    def __init__(self):
        self.mem = bytearray(0x40000)

    def read(self, at, size):
        return bytes(self.mem[at:at + size])

    def write(self, at, data):
        self.mem[at:at + len(data)] = data


class Game:
    """The least of a game the view needs: a leader, an area, a fight or none, the limits and the camera."""
    ds = 0x1000

    def __init__(self, square, bounds, view):
        self.guest, self.square, self.fight, self.area = Guest(), square, False, 0x32
        self.guest.write(self.ds * 16 + ravview.LIMITS, struct.pack("<4h", *bounds))
        self.look_at(view)

    def look_at(self, view):
        self.guest.write(self.ds * 16 + targeting.CAMERA, struct.pack("<hh", *view))

    def leader_square(self):
        return self.square

    def in_combat(self):
        return self.fight

    def region(self):
        return self.area

    def pan(self):
        return struct.unpack("<hh", self.guest.read(HDR + targeting.TSR_PAN, 4))


class ViewTests(unittest.TestCase):
    def test_limits_the_party_stands_outside_of_after_a_load(self):
        gd, view = Game((100, 80), (0, 0, 320, 200), (0, 0)), ravview.View()
        view.update(gd, HDR, True, 0.0)
        self.assertEqual((0, 0), gd.pan())  # (one look could be the middle of a move)
        view.update(gd, HDR, False, 0.1)
        self.assertEqual(ravview.WHOLE_MAP, ravview.limits(gd))
        self.assertEqual((100 * 16 + 8 - 160, 80 * 16 + 8 - 100), gd.pan())

    def test_a_scripts_own_limits_stay(self):
        gd, view = Game((10, 5), (0, 0, 320, 200), (0, 0)), ravview.View()
        view.update(gd, HDR, True, 0.0)
        gd.guest.write(gd.ds * 16 + ravview.LIMITS, struct.pack("<4h", 640, 0, 960, 200))  # (a script's, after the load)
        for now in (0.1, 0.2, 0.3):
            view.update(gd, HDR, False, now)
        self.assertEqual((640, 0, 960, 200), ravview.limits(gd))
        self.assertEqual((0, 0), gd.pan())

    def test_a_leader_put_away_moves_nothing(self):
        gd, view = Game((-1, -1), (0, 0, 320, 200), (0, 0)), ravview.View()
        for loading, now in ((True, 0.0), (False, 0.1), (False, 0.2)):
            view.update(gd, HDR, loading, now)
        self.assertEqual((0, 0, 320, 200), ravview.limits(gd))

    def test_back_to_the_leader_once_after_a_fight(self):
        gd, view = Game((10, 5), ravview.WHOLE_MAP, (1200, 900)), ravview.View()
        gd.fight = True
        view.update(gd, HDR, False, 0.0)
        gd.fight = False
        view.update(gd, HDR, False, 1.0)
        self.assertEqual((0, 0), gd.pan())
        view.update(gd, HDR, False, 1.0 + ravview.FIGHT_REST)
        moved = gd.pan()
        self.assertEqual((168 - 160 - 1200, 88 - 100 - 900), moved)
        view.update(gd, HDR, False, 9.0)  # (dragged away again in peace: the player's own)
        self.assertEqual(moved, gd.pan())

    def test_a_leader_in_sight_after_a_fight(self):
        gd, view = Game((10, 5), ravview.WHOLE_MAP, (0, 0)), ravview.View()
        gd.fight = True
        view.update(gd, HDR, False, 0.0)
        gd.fight = False
        for now in (1.0, 3.0):
            view.update(gd, HDR, False, now)
        self.assertEqual((0, 0), gd.pan())


class MedallionTests(unittest.TestCase):
    def test_a_name_and_a_note(self):
        self.assertEqual(17, ravager.GAME_NAMED[3014])
        self.assertIn("stone", widesheet.BLURBS[widesheet._worn_key(bytes(20), "Medallion")])

    @unittest.skipUnless(WOTR, "needs the game's files (DSUN_WOTR)")
    def test_the_games_own_word(self):
        from dsloader import gff
        with open(os.path.join(WOTR, "RESOURCE.GFF"), "rb") as f:
            lines = gff.read_gff(f.read())["TEXT", 1000].split(b"\n")
        self.assertEqual((b"Key", b"Medallion"), (lines[15].strip(), lines[16].strip()))


@unittest.skipUnless(WOTR, "needs the game's files (DSUN_WOTR)")
class TalkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(WOTR, ravager.SCRIPT_FILE), "rb") as f:
            cls.scripts, cls.types = gpl.load_scripts(f.read())

    def added(self, name):
        """The commands NAME's repair adds after its script's end."""
        repair = next(r for r in ravscripts.SCRIPT_DETOURS if r.what == name)
        code = self.scripts["GPL ", repair.script]
        fixed = scriptfixes.repaired(repair.script, code, [repair], ravscripts.SEQUEL_LONGEST)
        self.assertNotEqual(code, fixed, name)
        return [o for o in gpl.decode(fixed, self.types) if o.at > len(code)]

    def test_each_fits_the_games_script(self):
        for name in NAMES:
            repair = next(r for r in ravscripts.SCRIPT_DETOURS if r.what == name)
            code = self.scripts["GPL ", repair.script]
            self.assertEqual(repair.was, code[repair.at:repair.at + len(repair.was)], name)

    def test_alhenas_guards_go_to_the_side_that_fights_nobody(self):
        moved = [tuple(value for _, value in o.args) for o in self.added("alhena_guards_watch")
                 if o.code == 0x22 and o.args[3] == ("n", 1)]
        self.assertEqual([(18, -kind, 1, 1) for kind in ravscripts._JANN_GUARDS], moved)

    def test_the_sultans_guards_have_a_face_each(self):
        self.assertEqual([[("n", 155)], [("n", 156)]], [o.args for o in self.added("sultans_guards_faces") if o.code == 0x54])

    def test_the_mushroom_is_handed_over_or_laid_down(self):
        words = [o.args[1][1].strip() for o in self.added("mushroom_to_the_pack") if o.code == scriptfixes.PRINT and o.args[1][0] == "str"]
        self.assertEqual(["she lays your mushroom on the ground.", "she hands you your mushroom."], words)

    def test_every_jump_lands_on_a_command(self):
        for name in NAMES:
            ops = self.added(name)
            at = {o.at for o in ops}
            for o in ops:
                if o.code in (0x3E, 0x3F) and o.args[0][1] > min(at):
                    self.assertIn(o.args[0][1], at, name)


if __name__ == "__main__":
    unittest.main()
