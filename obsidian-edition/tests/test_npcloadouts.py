"""NPC picture selection from synthetic packs, independent of the art renderer."""
import json
import struct
import unittest
import zipfile
from unittest.mock import patch

from dsloader import dataitems, npcgear


class Loadouts(unittest.TestCase):
    def selected(self, game, actor, types, source_tag):
        with zipfile.ZipFile(npcgear.DATA) as archive:
            variants = json.loads(archive.read("index.json"))[game]["variants"]
        spec = variants[source_tag]
        record = struct.pack("<12xHH", spec["source"], spec["script"])
        rows = [dataitems.Record(1, 0, 2, actor, 0, b"")]
        for i, kind in enumerate(types):
            level = dataitems.NEXT if i else dataitems.FIRST
            item = struct.pack("<10xH", kind).ljust(23 if game == "wake" else 21, b"\0")
            rows.append(dataitems.Record(level, i, dataitems.ITEM, 0, 0, item))
        end = dataitems.HEADER.pack(dataitems.END, 0, 0, 0, 0, 0)
        chunks = {("OJFF", actor): record, ("RDFF", actor): dataitems.chunk(rows, end)}
        with patch.object(npcgear, "_picture", return_value={("BMP ", 1): b""}) as render:
            result = npcgear.object_chunks(chunks, wake=game == "wake")
        if not render.called:
            self.assertEqual(result, {})
            return None
        tag = render.call_args.args[2]
        self.assertEqual(struct.unpack_from("<H", result["OJFF", actor], 12)[0],
                         variants[tag]["picture"])
        return tag

    def test_two_clubs_require_two_copies(self):
        tag = "sl-1742-club-club"
        self.assertIsNone(self.selected("sl", 9, [18, 45], tag))
        self.assertEqual(self.selected("sl", 9, [18, 18], tag), tag)

    def test_wake_prefers_the_first_available_outfit_in_either_pack_order(self):
        tag = "wake-2427-long-sword"
        for pack in ([124, 107, 97], [97, 107, 124]):
            with self.subTest(pack=pack):
                self.assertEqual(self.selected("wake", 201, pack, tag), tag)
        self.assertEqual(self.selected("wake", 201, [124, 107], tag), "wake-2427-short-sword")
        self.assertEqual(self.selected("wake", 201, [124], tag), "wake-2427-great-axe")
        self.assertIsNone(self.selected("wake", 201, [], tag))
