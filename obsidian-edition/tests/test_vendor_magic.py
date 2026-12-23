"""The magic for the vendors of Draj and the Isles: the Cloak of Arachnida's +4 on the paralysis/poison/death save
alone (DSCLOG's CLOAK_SAVE, DSCLOG2's PROT_SAVE and RACE_POISON, run in Unicorn), the same in the dice log and the
saves panel's lists, and what each item is called, tells and shows."""
import json
import os
import struct
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import alagorn, areaitems, game, isles, ravlog, widesheet  # noqa: E402

import test_displacement as disp  # noqa: E402
import test_ravprotect as tr  # noqa: E402

r = disp.r
SPIDER, SPIDER_2 = game.GameData.ARACHNIDA_POWER, ravlog.RavGameData.ARACHNIDA_POWER
NEW = {"Smoking Mirror": "Smoking Mirror", "Maca": "Maca", "Ring/FireResist": "Ring of Fire Resistance",
       "Cloak/Arachnida": "Cloak of Arachnida"}


def load_tests(loader, tests, pattern):  # (only this file's: not the classes', inherited, again)
    suite = unittest.TestSuite(loader.loadTestsFromTestCase(c) for c in (ItemTests, LogTests))
    for case in (SaveTests, SequelSaveTests):
        suite.addTests(case(name) for name in sorted(vars(case)) if name.startswith("test_"))
    return suite


class ItemTests(unittest.TestCase):
    def test_traders_ring(self):
        layout = json.loads((isles.ROOT.parents[1] / "areas/sl/merchants-isle.json").read_text())
        ring = layout["items"]["fire-ring"]
        self.assertEqual((ring["power"], ring["value"]), (88, 15000))
        sellers = [a["group"] for a in layout["actors"] if {"item": "fire-ring"} in a.get("shop", ())]
        self.assertEqual(sellers, ["Trader"])
        self.assertEqual(alagorn.AREA_ITEMS["Ring of Fire Resistance"],
                         areaitems.item_identity(layout, "fire-ring", ring))

    def test_named_and_told(self):
        """Each short name fits the game's 15 letters, has a note of its own that fits, and a story of Alagorn's."""
        numbers = {n: 4600 + i for i, n in enumerate(alagorn.AREA_ITEMS.values())}
        told = {i for script in (alagorn.SCRIPT, alagorn.OTHER_SCRIPT)
                for k in alagorn.kinds(script=script, area_items=numbers) for i, _ in k.items}
        notes = dict(widesheet.NAMED)
        for short, full in NEW.items():
            with self.subTest(item=short):
                self.assertLessEqual(len(short), 15)
                self.assertEqual(widesheet.FULL_NAMES.get(short, short), full)
                self.assertLess(len(widesheet.BLURBS[notes[short]]), 128)
                self.assertIn(full, told)

    @unittest.skipUnless(os.environ.get("DSUN_SL"), "needs the game's files")
    def test_a_shops_manual_with_new_items_off(self):
        """A copy without the mod's books (new items off) gets them for a layout's shop, the game's picture of the
        manual's number moved as ever; one that has them gets nothing more."""
        from dsloader import areaart, gff, icons, tome
        with open(os.path.join(os.environ["DSUN_SL"], "SEGOBJEX.GFF"), "rb") as f:
            chunks = gff.read_gff(f.read())
        made = areaart.books(chunks)
        for book in tome.BOOKS:
            icon, = struct.unpack_from("<H", made["OJFF", book.object], icons.OJFF_ICON)
            self.assertIn(("RDFF", book.object), made)
            self.assertIn(("BMP ", icon), made)
        self.assertEqual(areaart.books({**chunks, **made}), {})

    def test_the_sequels_own_drawings(self):
        """An icon of ours drawn for the sequel too is that drawing there, not a recolouring (2026-12-23: the manual's
        green cover came out gray)."""
        from dsloader import icons, ravitems
        for name in ("quickness-manual", "protection-cloak-2", "arachnida-cloak"):
            sl, wr = ((isles.ROOT / "items" / g / (name + ".chunk")).read_bytes() for g in ("sl", "wr"))
            self.assertEqual(ravitems.picture(icons.encode(icons.decode(sl)), None, None), wr)

    def test_a_layouts_cloak_of_protection(self):
        """The Cloak Seller's +2 is of the mod's Cloak of Protection type, so its plus counts, and keeps its own
        picture; the mod's +1 keeps its own. Alagorn knows both."""
        from dsloader import icons, npcitems
        self.assertEqual(areaitems.LOADER_TYPES["cloak of protection"], game.CLOAK_TYPE)
        self.assertEqual(icons.which(npcitems.CLOAK_ITEM), "Cloak of Protection +1")
        self.assertIsNone(icons.which(struct.pack("<h", -4625) + npcitems.CLOAK_ITEM[2:]))
        kind = next(k for k in alagorn.kinds(script=alagorn.OTHER_SCRIPT, area_items={"46/protection-cloak": 4625})
                    if k.first_reply == alagorn.CLOTHES[0])
        carried = str(alagorn._carried("Cloak of Protection", kind.pictures))
        self.assertIn("-4625", carried)
        self.assertIn(str(icons.PICTURES["Cloak of Protection +1"] - 0x10000), carried)

    def test_a_layouts_item_of_a_loader_type(self):
        """The Jaguar Helm is of the mod's bone helm type, and was painted over with the Bone Helm's icon (2026-12-23)."""
        from dsloader import bonescale, icons
        self.assertEqual(icons.which(bonescale.HELM), "Bone Helm")
        self.assertIsNone(icons.which(struct.pack("<h", -areaitems.OBJECT_FIRST - 34) + bonescale.HELM[2:]))

    def test_pictures(self):
        """One picture for each game, no larger than the game's own cloak's 21 by 16."""
        from dsloader import icons
        for name in ("smoking-mirror", "maca", "fire-ring", "arachnida-cloak", "protection-cloak-2"):
            self.assertIn(name, areaitems.ICONS)
            for folder in ("sl", "wr"):
                rows = icons.decode((isles.ROOT / "items" / folder / (name + ".chunk")).read_bytes())
                self.assertLessEqual((max(map(len, rows)), len(rows)), (21, 16))


@unittest.skipIf(disp.td.Uc is None, "unicorn not installed")
class SaveTests(disp.CloakTests):
    def saved(self, save, **worn):
        """CLOAK_SAVE's change to SI for save SAVE, every other register kept."""
        self.wear(**worn)
        frame = 0x500
        self.mu.mem_write(disp.SS * 16 + frame + 0x12, struct.pack("<H", save))
        self.mu.mem_write(disp.SS * 16 + 0x7FE, struct.pack("<H", 0xFFF0))
        regs = dict(ax=0x1111, bx=frame, cx=0x3333, dx=0x4444, di=disp.WEARER, bp=disp.BP, es=0x6666)
        for name, value in dict(cs=disp.TSR, ds=disp.GAME_DS, ss=disp.SS, esp=0x7FE, esi=5, eflags=2, **regs).items():
            self.mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        self.mu.emu_start(disp.TSR * 16 + self.sym["cloak_save"], disp.TSR * 16 + 0xFFF0)
        self.assertEqual({n: self.mu.reg_read(getattr(r, "UC_X86_REG_" + n.upper())) for n in regs}, regs)
        return self.mu.reg_read(r.UC_X86_REG_SI) - 5

    def test_that_save_alone(self):
        self.assertEqual([self.saved(s, power=SPIDER, effect=None) for s in range(1, 6)], [4, 0, 0, 0, 0])

    def test_only_worn(self):
        self.assertEqual(self.saved(1, power=SPIDER, slot=0xFF, effect=None), 0)
        self.assertEqual(self.saved(1, power=SPIDER, slot=13, effect=None), 0)  # (Free Action in another slot)

    def test_displacement_as_it_was(self):
        self.assertEqual([self.saved(s) for s in range(1, 6)], [2] * 5)


@unittest.skipIf(tr.Uc is None or not tr.shutil.which("nasm"), "needs unicorn and nasm")
class SequelSaveTests(disp.SequelCloakTests):
    def of(self, save, **worn):
        mu = self.wearing(**dict(dict(power=SPIDER_2, effect=0), **worn))
        mu.mem_write(tr.SS * 16 + 0x612, struct.pack("<H", save))
        return self.save(mu, 5)[0]

    def test_that_save_alone(self):
        self.assertEqual([self.of(s) for s in range(1, 6)], [4, 0, 0, 0, 0])
        self.assertEqual(self.of(1, slot=0xFF), 0)

    def test_the_poison_check(self):
        """RACE_POISON's SI, for the one whose record [BP-4] is, a human (no bonus of the race's)."""
        for save, slot, want in ((1, disp.BACK, 4), (2, disp.BACK, 0), (1, 0xFF, 0)):
            mu = self.wearing(power=SPIDER_2, slot=slot, effect=0)
            frame = tr.SS * 16 + 0x600
            mu.mem_write(frame + 0x0C, struct.pack("<H", save))
            mu.mem_write(frame - 8, struct.pack("<HHHH", 0x100, 0x7000, 0, tr.CREATURES)[:8])
            mu.mem_write(0x70100, bytes(0x48))
            mu.mem_write(0x70100 + 0x12, b"\x01")
            back = [0xF000 + n for n in (0x8E091 - 0x8E06A, 0x8E09A - 0x8E06A)]
            self.call_to(mu, "race_poison", [n - 0xF000 for n in back], esi=100)
            self.assertEqual(mu.reg_read(r.UC_X86_REG_SI) - 100, want, (save, slot))


class LogTests(unittest.TestCase):
    def test_named_in_the_lists(self):
        for cls, power, at in ((game.GameData, SPIDER, game.ITEM_SLOT), (ravlog.RavGameData, SPIDER_2, ravlog.RAV_ITEM_SLOT)):
            gd = cls.__new__(cls)
            item = bytearray(max(21, cls.DISPLACEMENT_WORD + 8))
            struct.pack_into("<H", item, cls.DISPLACEMENT_WORD, power)
            for slot, want in ((game.CLOAK_SLOT, [4, 0, 0, 0, 0]), (0xFF, [0] * 5)):
                item[at] = slot
                with mock.patch.object(game, "ITEM_SLOT", at), \
                        mock.patch.object(gd, "_worn", lambda c: [(0, bytes(item), b"")], create=True):
                    self.assertEqual([sum(n for n, _ in gd.arachnida(0, s)) for s in range(1, 6)], want, cls)


if __name__ == "__main__":
    unittest.main()
