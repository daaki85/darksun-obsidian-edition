"""CHARACTERS.md's class weapons ("What each class may use", and the clerics' by sphere) against the game's own
item types with the Loader's class rules (restrict.usable). Needs Shattered Lands' files (DSUN_SL)."""

import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)

from dsloader import game, gff, itemtables, restrict, specialize

GPLDATA = os.path.join(os.environ.get("DSUN_SL", ""), "GPLDATA.GFF")
# A weapon type only magic weapons have (Dragonsbane, Dag's Dagger, Balk's Staff...): not a plain weapon
MAGIC_ONLY = {41, 47, 50, 69, 80, 84, 85, 94, 97, 98}
MATERIALS = {restrict.WOOD: "wood", restrict.BONE: "bone", restrict.STONE: "stone", restrict.OBSIDIAN: "obsidian",
             restrict.METAL: "metal", restrict.LEATHER: "leather"}
CLASSES = {"Fighter": 9, "Gladiator": 10, "Preserver": 11, "Psionicist": 12, "Ranger": 13, "Thief": 17, "Druid": 5}
SPHERES = {"Air": 1, "Earth": 2, "Fire": 3, "Water": 4}
# the sheet's class flags (+12h) by class
FLAGS = {1: 0x1, 2: 0x2, 3: 0x4, 4: 0x8, 5: 0x10, 9: 0x20, 10: 0x40, 11: 0x80, 12: 0x100, 13: 0x200, 17: 0x400}
ELF = 2


def rows(header):
    with open(os.path.join(HERE, "CHARACTERS.md"), encoding="utf-8") as f:
        lines = f.read().splitlines()
    out = {}
    for line in lines[lines.index(header) + 2:]:
        if not line.startswith("|"):
            break
        cells = [c.strip() for c in line.strip("|").split("|")]
        out[cells[0]] = cells
    return out


def words(text):
    """"daggers, bone and obsidian short swords" as {(material or None, kind)}: a clause's kinds each
    take the materials before them, a clause after one with materials its own."""
    kinds = sorted(specialize.KINDS, key=len, reverse=True)
    found = set()
    for clause in text.split(";"):
        materials, last = [], None
        for token in re.findall("|".join(["any material", *MATERIALS.values(), *kinds]), clause):
            if token in MATERIALS.values():
                materials = [token] if last == "kind" else materials + [token]
                last = "material"
            elif token != "any material":
                found |= {(m, token) for m in materials or [None]}
                last = "kind"
    return found


@unittest.skipUnless(os.path.isfile(GPLDATA), "needs Shattered Lands' files (DSUN_SL)")
class ClassWeapons(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(GPLDATA, "rb") as f:
            own = gff.read_gff(f.read())["IT1R", 1]
        cls.types = itemtables.types_chunk(own[:game.GAME_TYPES * game.ITEM_TYPE_SIZE])

    def plain(self, number=None):
        """{(material, kind)} of the plain weapons class NUMBER may use (None: of them all)."""
        sheet = bytearray(game.SHEET_SIZE)
        if number:
            sheet[game.SHEET_RACE], sheet[game.SHEET_CLASSES] = ELF, number
            sheet[game.SHEET_FLAGS:game.SHEET_FLAGS + 2] = FLAGS[number].to_bytes(2, "little")
        out = set()
        for item, kind in specialize.KIND_OF_TYPE.items():
            record = self.types[item * game.ITEM_TYPE_SIZE:(item + 1) * game.ITEM_TYPE_SIZE]
            if item not in MAGIC_ONLY and (not number or restrict.usable(bytes(sheet), item, record)):
                out.add((MATERIALS[restrict.material(record)], specialize.KINDS[kind]))
        return out

    def named(self, text):
        """The weapons TEXT names, a kind without a material every one of that kind."""
        every = self.plain()
        found = words(text)
        self.assertTrue(found, text)
        return {(m, k) for m, k in every if (m, k) in found or (None, k) in found}

    def test_classes(self):
        table = rows("| Class | Armour and helms | Shields | Weapons |")
        for name, number in CLASSES.items():
            cell = next(c for title, c in table.items() if title.startswith(name))[3].split("; with another class")[0]
            if cell.startswith("every one"):
                but = cell.partition(" but ")[2]
                said = self.plain() - (self.named(but) if but else set())
            else:
                said = self.named(cell)
            self.assertEqual(sorted(said), sorted(self.plain(number)), name)

    def test_spheres(self):
        for name, cells in rows("| Sphere | May wield | Plain weapons |").items():
            self.assertEqual(sorted(self.named(cells[2])), sorted(self.plain(SPHERES[name])), name)


if __name__ == "__main__":
    unittest.main()
