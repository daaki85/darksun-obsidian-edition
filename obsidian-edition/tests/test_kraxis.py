"""Check both routes to Dragonsbane against the game files."""
import os
import struct
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from dsloader import champions, dataitems, game, gff, gpl, icons, kraxis, launch, kalzith, people, prepcache, worldgear


@unittest.skipUnless(os.environ.get("DSUN_SL"), "needs Shattered Lands")
class KraxisTest(unittest.TestCase):
    def read(self, name):
        return gff.read_gff((Path(os.environ["DSUN_SL"]) / name).read_bytes())

    def test_hands(self):
        c = self.read("SEGOBJEX.GFF")
        root = Path(os.environ["DSUN_SL"])
        rdff, _ = kraxis.prepare(root / "SEGOBJEX.GFF", root / "GPLDATA.GFF")
        records, _ = dataitems.records(rdff)
        types = self.read("GPLDATA.GFF")["IT1R", 1]
        pack = []
        for i in dataitems.top_items(records):
            data = records[i].data
            kind, = struct.unpack_from("<H", data, game.ITEM_TYPE)
            size = game.ITEM_TYPE_SIZE
            pack.append((kind, data, types[kind * size:(kind + 1) * size]))
        self.assertEqual([n for n, d, _ in pack if d[game.ITEM_PLUS]], [2, 47])
        self.assertIn(dataitems.placed(worldgear.game_object_item(c, 2605)), [d for _, d, _ in pack])
        for commander in (False, True):
            moves = people.plan(pack, set(), commander=commander)
            self.assertIn((47, people.RIGHT), moves)
            self.assertEqual((2, people.LEFT) in moves, commander)
            self.assertNotIn((2, people.RIGHT), moves)

        gd = Mock()
        gd.sheet.return_value = records[1].data
        gd.item_type_record.side_effect = lambda data: next(t for _, d, t in pack if d == data)
        for number, name, both in ((271, b"Army Commander", True), (110, b"Army Commander", False),
                                   (271, b"Chahl", False)):
            rec = bytearray(records[0].data)
            struct.pack_into("<h", rec, champions.CREATURE_OBJECT, -number)
            rec[game.CREATURE_NAME:game.CREATURE_NAME + 16] = name.ljust(16, b"\0")
            gd.creature.return_value = rec
            with patch.object(people.ring, "Items") as items:
                items.return_value.chain.side_effect = [[], [], [(i, d) for i, d, _ in pack]]
                moves = people.People.moves(gd, 6)
            self.assertEqual((2, people.LEFT) in moves, both)
            self.assertIn((47, people.RIGHT), moves)

    def test_victory(self):
        c = self.read("GPLDATA.GFF")
        fields = next(v for (k, _), v in c.items() if k == "GPLX")[gpl.FIELD_TYPES_AT:]
        arena = {o.at: o for o in gpl.decode(c["GPL ", 2], fields)}
        self.assertEqual(arena[0xACC].args, [("n", 0xFAA), ("n", 62)])
        script = kraxis.script_chunks(c, fields)[kraxis.KEY]
        ops = gpl.decode(script, fields)
        index = {o.at: i for i, o in enumerate(ops)}
        spawn = index[ops[index[0x1229]].args[0][1]]
        self.assertEqual(ops[spawn].args[0], ("n", -271))
        self.assertEqual(ops[spawn + 1].args, [("n", 1), kraxis.MARK])
        self.assertEqual([o.at for o in ops if kraxis.MARK in o.args], [ops[spawn + 1].at])
        self.assertEqual(ops[index[0x48D]].args, [("n", 1), ("var", 13, 272)])
        for flags in (set(), {272}, {272, kraxis.FLAG}, {kraxis.FLAG}):
            # An old commander has only 272, a new one has 396 even on a direct warp.
            condition = None
            i = index[0x16E5]
            seen = []
            for _ in range(30):
                op = ops[i]
                if op.at == 0x174B:
                    break
                seen.append(op.at)
                if op.code == 0x18 and op.at != 0x1720:
                    self.assertEqual(op.args, [kraxis.TEST])
                    condition = op.args[0][2] in flags
                if op.code == 0x64 or (op.code == 0x3E and condition is False and op.at != 0x1731):
                    i = index[op.args[0][1]]
                else:
                    i += 1  # follow the full-pack fallback
            self.assertEqual(op.at, 0x174B)
            for at in (0x1720, 0x173C):
                self.assertEqual(at in seen, kraxis.FLAG not in flags, flags)

    def test_other_script_using_flag_disables_pair(self):
        chunks, fields = gpl.load_scripts((Path(os.environ["DSUN_SL"]) / "GPLDATA.GFF").read_bytes())
        for code in (gpl.encode_op((0x16, [("n", 1), kraxis.MARK])), gpl.encode_op((0x18, [kraxis.TEST]))):
            chunks["MAS ", 1] = code
            self.assertEqual(kraxis.script_chunks(chunks, fields), {})

    def test_mismatched_script(self):
        root = Path(os.environ["DSUN_SL"])
        source = (root / "GPLDATA.GFF").read_bytes()
        script = bytearray(gff.read_gff(source)[kraxis.KEY])
        script[0x122C] ^= 1
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "GPLDATA.GFF")
            path.write_bytes(icons.with_chunks(source, {kraxis.KEY: bytes(script)}))
            self.assertIsNone(kraxis.prepare(root / "SEGOBJEX.GFF", path))
            self.check_start(tmp, script=path)

    def check_start(self, tmp, script=None, armed=False):
        root = Path(os.environ["DSUN_SL"])
        original = launch.find_file

        def find(folder, name):
            if script and name == kalzith.SCRIPTS_FILE:
                return str(script)
            return original(folder, name)

        dos = Path(tmp, "dos")
        dos.mkdir(exist_ok=True)
        with patch.object(launch, "DOS_DIR", str(dos)), patch.object(launch, "find_file", find):
            self.assertIsNone(launch.prepare_patched_game(str(root), {}))
        objects = gff.read_gff((dos / icons.OBJECTS_FILE).read_bytes())
        scripts = gff.read_gff((dos / kalzith.SCRIPTS_FILE).read_bytes())
        self.assertEqual(scripts[kraxis.KEY][0x1229] == 0x64, armed)
        types = self.read("GPLDATA.GFF")["IT1R", 1]
        pack = []
        for data in dataitems.items_of(objects["RDFF", 271]):
            kind, = struct.unpack_from("<H", data, game.ITEM_TYPE)
            size = game.ITEM_TYPE_SIZE
            pack.append((kind, data, types[kind * size:(kind + 1) * size]))
        self.assertEqual(sum(k == 47 for k, _, _ in pack), int(armed))
        hands = [(i, h) for i, h in people.plan(pack, set(), commander=True) if h in (people.LEFT, people.RIGHT)]
        self.assertEqual(hands, [(47, people.RIGHT), (2, people.LEFT)] if armed else [(2, people.RIGHT)])

    def test_failed_objects_leave_ending_alone(self):
        root = Path(os.environ["DSUN_SL"])
        with tempfile.TemporaryDirectory() as tmp, patch.object(launch, "DOS_DIR", tmp), \
                patch.object(icons, "write_objects", side_effect=OSError("write failed")):
            self.assertIsNone(launch.prepare_patched_game(str(root), {}))
            self.assertFalse(Path(tmp, icons.OBJECTS_FILE).exists())
            scripts = gff.read_gff(Path(tmp, kalzith.SCRIPTS_FILE).read_bytes())
            stock = self.read("GPLDATA.GFF")[kraxis.KEY]  # (gifts.py changes another place of this script)
            self.assertEqual(scripts[kraxis.KEY][0x1229], stock[0x1229])

    def test_cached_objects_reverted_after_script_or_region_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.check_start(tmp, armed=True)
            for writer in ("write_scripts", "write_region"):
                # (a start with nothing changed writes nothing, so this one is made to build again)
                records = prepcache._read(str(Path(tmp, "dos")))
                del records[launch.SL_START]
                prepcache._write(str(Path(tmp, "dos")), records)
                with patch.object(kalzith, writer, side_effect=OSError("write failed")):
                    self.check_start(tmp)
                self.check_start(tmp, armed=True)

    def test_objects_not_restored_leave_no_region_naming_them(self):
        """The scripts' copy and then the objects' remade both not written (a disk with no room left): the
        region copies whose people are the objects copy's own go too, as the game stops on a person whose
        object isn't there, and the start says what is left out."""
        root = Path(os.environ["DSUN_SL"])
        regions = [worldgear.region_file(r) for r in worldgear.regions(worldgear.GIFTS + worldgear.MAGIC)]
        with tempfile.TemporaryDirectory() as tmp, patch.object(launch, "DOS_DIR", tmp):
            made, write, placed = [], icons.write_objects, []

            def once(*args, **kwargs):  # (the start's own copy written, the one without the commander not)
                made.append(kwargs)
                if len(made) > 1:
                    placed.extend(name for name in regions if Path(tmp, name).exists())
                    return False, (), False
                return write(*args, **kwargs)
            with patch.object(kalzith, "write_scripts", side_effect=OSError("No space left on device")), \
                    patch.object(icons, "write_objects", once):
                self.assertIsNone(launch.prepare_patched_game(str(root), {}))
            self.assertTrue(len(made) == 2 and placed)
            self.assertFalse(Path(tmp, icons.OBJECTS_FILE).exists())
            self.assertEqual([name for name in regions if Path(tmp, name).exists()], [])
            self.assertTrue(any("the new items, people and icons" in what for what in launch.LEFT_OUT))
