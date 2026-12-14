"""Manual Memory tools mapping must follow the new party when slot one moves."""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
try:
    import tkinter  # noqa: F401  (viewer's import)
except ImportError:  # no tkinter in this Python
    viewer = None
else:
    from dsloader import viewer


@unittest.skipIf(viewer is None, "needs tkinter")
class ReassignLinkTests(unittest.TestCase):
    def test_stride_derived_member_gets_its_own_sheet(self):
        raw = json.loads((ROOT / "layouts/shattered_lands.json").read_text(encoding="utf-8"))
        raw["auto_locate"] = False
        host = viewer.Viewer.__new__(viewer.Viewer)
        host.layout = viewer.Layout(raw)
        host.assign_slot = Mock()
        host.assign_slot.get.return_value = "1"
        host.hit_list = Mock()
        host.hit_list.curselection.return_value = (0,)
        host.hex_slot = Mock()
        host.prev_hex, host.changed_at = {}, {}
        data = bytearray(4096)
        for i, name in enumerate((b"Alpha", b"Bravo", b"Charlie", b"Delta")):
            creature = (256 if i < 2 else 768) + (i % 2) * 0x3a
            sheet = (1536 if i < 2 else 2304) + (i % 2) * 0x47
            data[creature+40:creature+40+len(name)] = name
            data[creature+34:creature+40] = data[sheet+27:sheet+33] = bytes([12+i])*6
            data[creature+6] = data[sheet+16] = i+1
            data[sheet+8] = 30+i
        host.guest = Mock()
        host.guest.snapshot.return_value = bytes(data)
        for base, expected, hp in ((256, "Bravo", "31"), (768, "Delta", "33")):
            host.hits = [base+40]
            host.assign_hit()
            name, bases, fields = host.layout.decode_slot(1, lambda a, n: data[a:a+n])
            self.assertEqual(name, expected)
            self.assertEqual(dict(fields)["Max HP"], hp, bases)
