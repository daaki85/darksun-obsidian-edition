"""Check both routes to Dragonsbane against the game files."""
import os
import struct
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from dsloader import champions, dataitems, game, gff, gpl, kraxis, people, worldgear


@unittest.skipUnless(os.environ.get("DSUN_SL"), "needs Shattered Lands")
class KraxisTest(unittest.TestCase):
    def read(self, name):
        return gff.read_gff((Path(os.environ["DSUN_SL"]) / name).read_bytes())

    def test_hands(self):
        c = self.read("SEGOBJEX.GFF")
        records, _ = dataitems.records(worldgear.data_chunks(c, {})["RDFF", 271])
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
        for fought in (False, True):
            i = index[0x16E5]
            seen = []
            for _ in range(30):
                op = ops[i]
                if op.at == 0x174B:
                    break
                seen.append(op.at)
                if op.code == 0x18 and op.at != 0x1720:
                    self.assertEqual(op.args, [("var", 141, 272)])
                if op.code == 0x64 or (op.code == 0x3E and not fought and op.at != 0x1731):
                    i = index[op.args[0][1]]
                else:
                    i += 1  # follow the full-pack fallback
            self.assertEqual(op.at, 0x174B)
            for at in (0x1720, 0x173C):
                self.assertEqual(at in seen, not fought)
