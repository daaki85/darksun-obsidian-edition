"""The mod's sounds (sounds.py): RESOURCE.GFF's BVOC chunks in the game's own form, under numbers
the game leaves free, and the Loader asking DSCLOG for them (the hiding's, a picked pocket's)."""

import os
import struct
import unittest
import wave

from dsloader import gamepatch, gff, gpl, ravscripts, scriptfixes, sounds

GPLDATA = os.environ.get("DSUN_GPLDATA")
RESOURCE = os.path.join(os.path.dirname(GPLDATA), "RESOURCE.GFF") if GPLDATA else None
WOTR = os.environ.get("DSUN_WOTR")


class ChunkTests(unittest.TestCase):

    def test_two_sounds(self):
        chunks = sounds.chunks()
        self.assertEqual(set(chunks), {("BVOC", sounds.HIDE_SOUND), ("BVOC", sounds.PICK_SOUND)})
        for (_, number), data in chunks.items():
            self.assertTrue(data.startswith(b"Creative Voice File\x1a"))
            self.assertEqual(struct.unpack_from("<HHH", data, 20), (26, 0x010A, 0x1129))
            size = data[27] | data[28] << 8 | data[29] << 16
            self.assertEqual((data[26], data[30], data[31]), (1, 0x83, 0))  # (8000 a second, 8-bit)
            self.assertEqual(len(data), 26 + 4 + size + 1)
            self.assertEqual(data[-1], 0)
            self.assertLess(len(data), sounds.MOST)
            self.assertLess(number, 255)  # (the game's routine takes a byte; FFh plays nothing)

    def test_samples_are_the_files(self):
        with wave.open(os.path.join(sounds.FOLDER, "hide.wav"), "rb") as w:
            samples = w.readframes(w.getnframes())
        self.assertEqual(sounds.chunks()[("BVOC", sounds.HIDE_SOUND)][32:-1], samples)

    def test_other_kinds_left_out(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            with wave.open(os.path.join(folder, "x.wav"), "wb") as w:
                w.setnchannels(2), w.setsampwidth(1), w.setframerate(8000), w.writeframes(b"\x80" * 8)
            with self.assertRaises(ValueError):
                sounds.read_wav(os.path.join(folder, "x.wav"))


def priorities(program: bytes, header: int, table: int, count: int, at: int) -> list:
    """Each digital sound's priority in PROGRAM: the byte AT of the descriptor its entry of TABLE (kind, far pointer) names."""
    found = []
    for n in range(count):
        kind, offset, segment = struct.unpack_from("<HHH", program, table + 6 * n)
        assert kind >> 8 == 5, n
        found.append(program[header + segment * 16 + offset + at])
    return found


@unittest.skipUnless(GPLDATA, "DSUN_GPLDATA (the game's files) not given")
class QuestSoundTests(unittest.TestCase):
    """The sound of a quest's experience is never skipped for one already playing (the arena's crowd)."""

    def test_nothing_outranks_it(self):
        with open(os.path.join(os.path.dirname(GPLDATA), "DSUN.EXE"), "rb") as f:
            stock = f.read()
        before, after = (priorities(program, 0x5400, 0x40622, 131, 6) for program in (stock, gamepatch.patched(stock)))
        self.assertLess(before[53], before[58])  # (58: the crowd's loop)
        self.assertEqual(after[53], max(after))
        self.assertEqual([n for n in range(131) if before[n] != after[n]], [53])

    @unittest.skipUnless(WOTR, "DSUN_WOTR (the sequel's folder) not given")
    def test_the_sequel_ranks_none(self):
        with open(os.path.join(WOTR, "DSUN.EXE"), "rb") as f:
            self.assertEqual(set(priorities(f.read(), 0x5200, sounds.RAV_SOUND_TABLE - 1, sounds.RAV_SOUNDS, 8)), {1})


def silent_awards(path: str, sound: int, repairs, longest: int = 0) -> set:
    """The scripts of PATH, mended with REPAIRS, that pay the whole party (21h, 32766) 1,000 or more without SOUND within
    14 commands on the way: the jumps to the repairs and back are followed."""
    with open(path, "rb") as f:
        scripts, types = gpl.load_scripts(f.read())
    silent = set()
    for (kind, number), code in scripts.items():
        if kind != "GPL ":
            continue
        code = scriptfixes.repaired(number, code, [r for r in repairs if r.script == number], longest)
        ops = gpl.decode(code, types)
        index = {op.at: i for i, op in enumerate(ops)}
        order = []  # (as the game runs it, a repair's commands where the jump to them stands)
        for i, op in enumerate(ops):
            if i and ops[i - 1].code == scriptfixes.EXIT and op.at >= len(scripts[kind, number]):
                break
            if op.code == scriptfixes.JUMP and op.args[0][1] > op.at and op.args[0][1] in index:
                j = index[op.args[0][1]]
                while j < len(ops) and ops[j].code != scriptfixes.JUMP:
                    order.append(ops[j])
                    j += 1
            else:
                order.append(op)
        for i, op in enumerate(order):
            if op.code == 0x21 and op.args[0] == ("n", 32766) and (op.args[1][0] != "n" or op.args[1][1] >= 1000):
                if not any(o.code == 0x5D and o.args[0] == ("n", sound) for o in order[max(0, i - 14):i + 15]):
                    silent.add(number)
    return silent


@unittest.skipUnless(GPLDATA, "DSUN_GPLDATA (the game's files) not given")
class HeardAwardTests(unittest.TestCase):
    """Every quest's experience the scripts pay the party by themselves plays the reward's sound (the user's, 2026-12-30)."""

    def test_shattered_lands(self):
        self.assertEqual(silent_awards(GPLDATA, 53, ()), {47, 62, 66, 68, 75, 76, 91, 92, 97, 100, 101})
        self.assertEqual(silent_awards(GPLDATA, 53, scriptfixes.REPAIRS), set())

    @unittest.skipUnless(WOTR, "DSUN_WOTR (the sequel's folder) not given")
    def test_the_sequel(self):
        path = os.path.join(WOTR, "GPLDATA.GFF")
        self.assertEqual(silent_awards(path, 221, ()),
                         {1, 9, 14, 37, 70, 74, 109, 110, 118, 187, 188, 198, 246, 272, 274, 300, 301})
        self.assertEqual(silent_awards(path, 221, ravscripts.SCRIPT_DETOURS, ravscripts.SEQUEL_LONGEST), set())


@unittest.skipUnless(RESOURCE and os.path.exists(RESOURCE), "DSUN_GPLDATA (the game's files) not given")
class GameTests(unittest.TestCase):

    def test_like_the_games(self):
        """The game's own sounds have the same header and blocks (its BVOC 53, the quest's)."""
        with open(RESOURCE, "rb") as f:
            chunks = gff.read_gff(f.read())
        own = chunks[("BVOC", 53)]
        mine = sounds.chunks()[("BVOC", sounds.PICK_SOUND)]
        self.assertEqual(own[:26], mine[:26])
        self.assertEqual((own[26], own[30], own[31], own[-1]), (mine[26], mine[30], mine[31], mine[-1]))
        numbers = {n for k, n in chunks if k == "BVOC"}
        self.assertTrue(numbers.isdisjoint({sounds.HIDE_SOUND, sounds.PICK_SOUND}))
        self.assertLess(max(numbers), sounds.HIDE_SOUND)

    def test_no_script_plays_them(self):
        with open(GPLDATA, "rb") as f:
            scripts, types = gpl.load_scripts(f.read())
        played = set()
        for data in scripts.values():
            try:
                ops = gpl.decode(data, types)
            except (ValueError, IndexError, struct.error):
                continue
            played |= {op.args[0][1] for op in ops if op.code == 0x5D and op.args and op.args[0][0] == "n"}
        self.assertTrue(played)
        self.assertTrue(played.isdisjoint({sounds.HIDE_SOUND, sounds.PICK_SOUND}))


class RavagerChunkTests(unittest.TestCase):

    def test_same_sounds_sequel_numbers(self):
        mine, theirs = sounds.chunks(), sounds.rav_chunks()
        self.assertEqual(set(theirs), {("BVOC", sounds.RAV_HIDE_SOUND), ("BVOC", sounds.RAV_PICK_SOUND)})
        self.assertEqual(theirs[("BVOC", sounds.RAV_HIDE_SOUND)], mine[("BVOC", sounds.HIDE_SOUND)])
        self.assertEqual(theirs[("BVOC", sounds.RAV_PICK_SOUND)], mine[("BVOC", sounds.PICK_SOUND)])
        self.assertLess(sounds.RAV_PICK_SOUND, sounds.RAV_SOUNDS)


@unittest.skipUnless(WOTR and os.path.exists(os.path.join(WOTR, "RESOURCE.GFF")), "DSUN_WOTR (the sequel's files) not given")
class RavagerGameTests(unittest.TestCase):
    """The sequel's own sounds leave RAV_HIDE_SOUND and RAV_PICK_SOUND free (140 and 141 are its own), and the
    Loader's copy of its RESOURCE.GFF has them."""

    @classmethod
    def setUpClass(cls):
        with open(os.path.join(WOTR, "RESOURCE.GFF"), "rb") as f:
            cls.data = f.read()
        cls.chunks = gff.read_gff(cls.data)

    def test_free_in_the_sequel(self):
        numbers = {n for k, n in self.chunks if k == "BVOC"}
        self.assertIn(sounds.HIDE_SOUND, numbers)  # (why the sequel's numbers differ)
        self.assertTrue(numbers.isdisjoint({sounds.RAV_HIDE_SOUND, sounds.RAV_PICK_SOUND}))
        own = self.chunks[("BVOC", 53)]
        mine = sounds.rav_chunks()[("BVOC", sounds.RAV_PICK_SOUND)]
        self.assertEqual(own[:26], mine[:26])

    def test_the_table_names_them(self):
        """The sequel's table of sounds: 241 entries, each digital (kind 5) with a descriptor naming its own BVOC
        (+6; 0's names 1's), the mod's two among them; the next entry another kind (past the table)."""
        with open(os.path.join(WOTR, "DSUN.EXE"), "rb") as f:
            exe = f.read()
        segment = sounds.RAV_SOUND_TABLE - 0x0D2E
        for n in range(sounds.RAV_SOUNDS):
            kind, at = struct.unpack_from("<BH", exe, sounds.RAV_SOUND_TABLE + n * 6)
            self.assertEqual(kind, 5, n)
            self.assertEqual(struct.unpack_from("<H", exe, segment + at + 6)[0], max(n, 1))
        self.assertNotEqual(exe[sounds.RAV_SOUND_TABLE + sounds.RAV_SOUNDS * 6], 5)

    def test_no_spell_record_plays_them(self):
        """The spell records' sounds (DATA 0-319, 73 bytes: +0Fh cast, +13h flying, +16h landing)."""
        heard = {rec[at] for (k, n), rec in self.chunks.items() if k == "DATA" and n < 320 and len(rec) >= 0x17
                 for at in (0x0F, 0x13, 0x16)}
        self.assertTrue(heard)
        self.assertTrue(heard.isdisjoint({sounds.RAV_HIDE_SOUND, sounds.RAV_PICK_SOUND}))

    def test_no_script_plays_them(self):
        with open(os.path.join(WOTR, "GPLDATA.GFF"), "rb") as f:
            scripts, types = gpl.load_scripts(f.read())
        played = set()
        for data in scripts.values():
            try:
                ops = gpl.decode(data, types)
            except (ValueError, IndexError, struct.error):
                continue
            played |= {op.args[0][1] for op in ops if op.code == 0x5D and op.args and op.args[0][0] == "n"}
        self.assertTrue(played)
        self.assertTrue(played.isdisjoint({sounds.RAV_HIDE_SOUND, sounds.RAV_PICK_SOUND}))

    def test_the_loader_s_copy_has_them(self):
        from dsloader import ravager
        out, done = ravager.resources_fixed(self.data)
        self.assertIn(ravager.MOD_SOUNDS, done)
        copy = gff.read_gff(out)
        for number, data in sounds.rav_chunks().items():
            self.assertEqual(copy[number], data)


if __name__ == "__main__":
    unittest.main()
