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
from dsloader import art, doccreatures, gff, kraxis, npcgear, npcloadouts, ravgear, ravitems, sprites, worldgear

SL = os.environ.get("DSUN_SL")
WAKE = os.environ.get("DSUN_WOTR")
# Shattered Lands' pictures with nothing in their hands (the redrawn figures the sequel's start from all are)
BARE_HANDED = ("48", "150", "195", "384", "750", "924", "1118", "1750", "1781")


class Equipment(unittest.TestCase):
    def test_incomplete_final_frame(self):
        bank = sprites.encode_frames([[[1, 2]], [[3, 4]]])
        edits = struct.pack("<HH", 0, 2) + bytes([0, 0, 5, 1, 0, 6])
        made, _ = npcgear._bank(bank, BytesIO(edits), {})
        self.assertEqual(art.decode_frame(made, 0)[2], [[1, 2]])
        self.assertEqual(art.decode_frame(made, 1)[2], [[5, 6]])
        with self.assertRaises(ValueError):
            npcgear._bank(bank, BytesIO(edits[:-3]), {})

    def test_house_agent(self):
        """The Isles' house agent can be fought, and has the sword and bow he is drawn with."""
        root = Path(__file__).resolve().parents[1]
        layout = json.loads((root / "areas/sl/merchants-isle.json").read_text(encoding="utf-8"))
        agents = [actor for actor in layout["actors"] if actor.get("group") == "Agent"]
        self.assertEqual([actor["loot"] for actor in agents], [[{"item": "short-sword"}, 1017, 1070, 1022]])
        self.assertEqual(agents[0]["attacked"], {"actions": [{"fight": "self"}]})
        anchors = json.loads((root / "art/grey-isles/sl/anchors.json").read_text(encoding="utf-8"))
        self.assertEqual(len(anchors["agent"]["combat"]), 14)

    def test_index(self):
        with zipfile.ZipFile(npcgear.DATA) as archive:
            self.assertIsNone(archive.testzip())
            index = json.loads(archive.read("index.json"))
            for game, count in (("sl", 120), ("wake", 108)):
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

    def test_two_handed_weapons_leave_the_arms(self):
        """People drawn bare-handed keep every pixel of their bodies when they get a two-handed weapon: an arm cut
        away for a second grip came out loose from the shoulder. (The snake-bodied 2847 gives up a dagger.)"""
        long = ("staff", "polearm", "spear", "lotulis", "trikal", "great-axe", "great-sword", "gythka")
        with zipfile.ZipFile(npcgear.DATA) as archive:
            for tag in archive.namelist():
                game, _, rest = tag.partition("-")
                source, _, kind = rest.partition("-")
                if not kind.endswith(long) or tag == "wake-2847-quarterstaff" or game == "sl" and source not in BARE_HANDED:
                    continue
                data, at, cleared = archive.read(tag), 0, 0
                while at < len(data):
                    count, = struct.unpack_from("<H", data, at)
                    cleared += sum(c == 255 for _, _, c in struct.iter_unpack("<bbB", data[at + 2:at + 2 + 3 * count]))
                    at += 2 + 3 * count
                with self.subTest(tag=tag):
                    self.assertEqual(cleared, 0)

    def test_shields_have_a_face_and_an_inside(self):
        """A round shield shows its rim and boss from the front, and its boards, not the face, from behind."""
        looks = {"sl": {"wood": 184, "leather": 140, "boss": 156, "boards": 128},
                 "wake": {"wood": 110, "leather": 205, "boss": 232, "boards": 221}}
        shields = 0
        with zipfile.ZipFile(npcgear.DATA) as archive:
            for tag in archive.namelist():
                game, _, kind = tag.partition("-")
                stuff = next((s for s in ("wood", "leather") if kind.endswith(s + "-shield")), None)
                if not stuff:
                    continue
                shields += 1
                data, at, frames = archive.read(tag), 0, []
                while at < len(data):
                    count, = struct.unpack_from("<H", data, at)
                    frames.append([c for _, _, c in struct.iter_unpack("<bbB", data[at + 2:at + 2 + 3 * count])])
                    at += 2 + 3 * count
                stand = 15 if tag.startswith("wake-914-") else 0  # (its first fifteen pictures are another body's)
                front, behind = frames[stand:stand + 2]
                look = looks[game]
                with self.subTest(tag=tag):
                    self.assertGreaterEqual(front.count(look[stuff]), 5)
                    self.assertIn(look["boss"], front)
                    self.assertGreaterEqual(behind.count(look["boards"]), 15)
                    self.assertNotIn(look["boss"], behind)
        self.assertGreaterEqual(shields, 16)

    def check_game(self, source, wake):
        output = npcgear.object_chunks(source, wake=wake)
        every = {}
        with zipfile.ZipFile(npcgear.DATA) as archive:
            index = json.loads(archive.read("index.json"))["wake" if wake else "sl"]
            self.assertEqual({i for kind, i in output if kind == "OJFF"}, set(npcloadouts.WAKE if wake else npcloadouts.SL))
            for obj in (npcloadouts.WAKE if wake else npcloadouts.SL):
                self.assertEqual(output["OJFF", obj][:12], source["OJFF", obj][:12])
            for tag, spec in index["variants"].items():
                made = npcgear._picture(source, archive, tag, spec, wake)
                every.update(made)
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
        self.check_colours(source, every, wake)
        return output

    def check_colours(self, source, every, wake):
        """What the weapons add keeps its colour in every area: no number an area's palette changes, but
        those the figure itself is drawn in."""
        if wake:
            palettes = ravitems.region_palettes(WAKE)
        else:
            scripts = gff.read_gff(Path(SL, "GPLDATA.GFF").read_bytes())
            palettes = [chunk for (kind, _), chunk in scripts.items() if kind == "PAL "]
        self.assertGreater(len(palettes), 10)
        colours = [art.palette_colours(p) for p in palettes]
        changed = {c for c in range(256) if any(sum((x - y) ** 2 for x, y in zip(a[c], b[c])) > 5000
                                                for a in colours for b in colours)}
        self.assertIn(40 if wake else 91, changed)

        def used(chunks, kind, number):
            chunk = chunks[kind, number]
            return {c for i in range(struct.unpack_from("<H", chunk, 4)[0])
                    for row in art.decode_frame(chunk, i)[2] for c in row}
        with zipfile.ZipFile(npcgear.DATA) as archive:
            variants = json.loads(archive.read("index.json"))["wake" if wake else "sl"]["variants"]
        for tag, spec in variants.items():
            old, new = spec["source"], spec["picture"]
            keys = [(kind, number) for kind, number in every
                    if kind in ("BMP ", "CBMP") and number in ((new,) if wake else (new, new + 1))]
            own = set().union(*(used(source, kind, old + number - new) for kind, number in keys))
            for kind, number in keys:
                self.assertEqual(used(every, kind, number) & changed - own, set(), (tag, kind, number))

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

    @unittest.skipUnless(SL, "needs Shattered Lands")
    def test_empty_hands(self):
        """The blade comes out of every pose and nothing else moves. A figure someone else redrew is left as it is."""
        source = gff.read_gff(Path(SL, "SEGOBJEX.GFF").read_bytes())
        with zipfile.ZipFile(npcgear.UNARMED) as archive:
            self.assertIsNone(archive.testzip())
            pictures = {int(number): spec for number, spec in json.loads(archive.read("index.json")).items()}
        self.assertEqual(set(pictures), {980, 1484, 1563})  # (Pehtucl's, Kurzak's and the robed man's)
        for picture, spec in pictures.items():
            made, number = npcgear.unarmed(source, picture, lambda: 5000)
            self.assertEqual(number, 5000)
            changed = 0
            for kind, new in made:
                if kind == "SCMD":
                    continue
                before, after = source[kind, picture + new - number], made[kind, new]
                for i in range(struct.unpack_from("<H", before, 4)[0]):
                    old, bare = art.decode_frame(before, i), art.decode_frame(after, i)
                    self.assertEqual(old[:2], bare[:2])
                    changed += sum(a != b for x, y in zip(old[2], bare[2]) for a, b in zip(x, y))
            self.assertGreater(changed, 100, picture)
            other = {**source, ("SCMD", spec["script"]): b"another figure's"}
            self.assertIsNone(npcgear.unarmed(other, picture, lambda: 5000))
        self.assertIsNone(npcgear.unarmed(source, 354, lambda: self.fail("no copy is needed")))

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
