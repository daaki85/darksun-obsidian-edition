"""Exercise the NPC artwork with both games and with mismatched source files."""
from io import BytesIO
import json
import os
from pathlib import Path
import struct
import sys
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dsloader import art, doccreatures, gff, kraxis, npcgear, npcloadouts, ravgear, sprites, worldgear

SL = os.environ.get("DSUN_SL")
WAKE = os.environ.get("DSUN_WOTR")


class Equipment(unittest.TestCase):
    def test_incomplete_final_frame(self):
        bank = sprites.encode_frames([[[1, 2]], [[3, 4]]])
        edits = struct.pack("<HH", 0, 2) + bytes([0, 0, 5, 1, 0, 6])
        made, _ = npcgear._bank(bank, BytesIO(edits))
        self.assertEqual(art.decode_frame(made, 0)[2], [[1, 2]])
        self.assertEqual(art.decode_frame(made, 1)[2], [[5, 6]])
        with self.assertRaises(ValueError):
            npcgear._bank(bank, BytesIO(edits[:-3]))

    def test_index(self):
        with zipfile.ZipFile(npcgear.DATA) as archive:
            self.assertIsNone(archive.testzip())
            index = json.loads(archive.read("index.json"))
            for game, count in (("sl", 109), ("wake", 105)):
                entries = index[game]
                actors = npcloadouts.WAKE if game == "wake" else npcloadouts.SL
                self.assertEqual(len(actors), count)
                variants = entries["variants"]
                self.assertEqual({t for options in actors.values() for t, _ in options}, set(variants))
                used = set()
                for tag, spec in variants.items():
                    self.assertIn(tag, archive.namelist())
                    number = spec["picture"]
                    self.assertFalse({number, number+1} & used)
                    used.update((number, number+1))

    def check_game(self, source, wake):
        output = npcgear.object_chunks(source, wake=wake)
        with zipfile.ZipFile(npcgear.DATA) as archive:
            index = json.loads(archive.read("index.json"))["wake" if wake else "sl"]
            self.assertEqual({i for kind, i in output if kind == "OJFF"}, set(npcloadouts.WAKE if wake else npcloadouts.SL))
            for obj in (npcloadouts.WAKE if wake else npcloadouts.SL):
                self.assertEqual(output["OJFF", obj][:12], source["OJFF", obj][:12])
            for tag, spec in index["variants"].items():
                made = npcgear._picture(source, archive, tag, spec, wake)
                old, new = spec["source"], spec["picture"]
                before = source["SCMD", spec["script"]]
                after = made["SCMD", new]
                self.assertEqual(before[:72], after[:72])
                self.assertEqual(len(before), len(after))
                for pos in range(72, len(before), 8):
                    self.assertEqual(before[pos:pos+5], after[pos:pos+5])
                    self.assertEqual(before[pos+7], after[pos+7])
                for (kind, number), data in made.items():
                    self.assertNotIn((kind, number), source)
                    if kind != "SCMD":
                        count, = struct.unpack_from("<H", data, 4)
                        self.assertEqual(data[4:6], source[kind, old+number-new][4:6])
                        for i in range(count):
                            art.decode_frame(data, i)
        return output

    @unittest.skipUnless(SL, "needs Shattered Lands")
    def test_sl(self):
        objects = Path(SL, "SEGOBJEX.GFF")
        source = gff.read_gff(objects.read_bytes())
        source.update(worldgear.data_chunks(source, {}))
        self.assertNotIn(("OJFF", 271), npcgear.object_chunks(source))
        plain = npcgear.object_chunks(gff.read_gff(objects.read_bytes()))
        self.assertNotIn(("OJFF", 2562), plain)
        self.assertNotIn(("OJFF", 203), plain)
        source["RDFF", 271] = kraxis.prepare(objects, Path(SL, "GPLDATA.GFF"))[0]
        out = self.check_game(source, False)
        self.assertNotEqual(plain["OJFF", 22], out["OJFF", 22])
        self.assertNotEqual(out["OJFF", 271][12:14], out["OJFF", 110][12:14])
        source["BMP ", 563] += b"x"
        self.assertNotIn(("OJFF", 271), npcgear.object_chunks(source))

    @unittest.skipUnless(SL and WAKE, "needs both games")
    def test_wake(self):
        _, source = doccreatures.rav_mod_chunks(WAKE)
        before = npcgear.object_chunks(source, wake=True)
        self.assertNotIn(("OJFF", 464), before)
        source.update(ravgear.from_files(source, SL, WAKE))
        after = self.check_game(source, True)
        self.assertNotEqual(before["OJFF", 202], after["OJFF", 202])
        source["SCMD", 2427] += b"x"
        self.assertNotIn(("OJFF", 202), npcgear.object_chunks(source, wake=True))
