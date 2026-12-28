# 2026-12-28-mislead-save.py FOLDER [SPELL...]: a copy of ravager-after-ambush in FOLDER with other values in the save's own
# chunks, so a play from it may save (no memory edit): Gerakis (member 3) a 28th-level Shinobi knowing Mislead and the wizard
# spells SPELL (Improved Haste 74 and Mordenkainen's Sword 88 unless given), 5 slots of levels 1 to 7; all four 600 hit points
# and a base AC of -12. Load it with `ravload.sh ../../../../../FOLDER` from playtest/ (as many ../ as reach the root).
import os, struct, sys
PT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
from dsloader import gff, icons, ravager
CREATURES, SHEETS, KNOWN, SLOTS = (('SAVE', n) for n in (5, 6, 20, 23))
MEMBER, SHINOBI, LEVEL, KIT = 3, 17, 28, 3
folder, spells = sys.argv[1], [int(a) for a in sys.argv[2:]] or [74, 88]
os.makedirs(folder, exist_ok=True)
save = {n: open(os.path.join(PT, 'saves', 'ravager-after-ambush', n), 'rb').read()
        for n in ('SAVE01.SAV', 'CHARSAVE.GFF', 'DARKSAVE.GFF')}
data = save['SAVE01.SAV']
data = icons.with_chunks(data, ravager.resized_chunks(gff.read_gff(data), ravager.SHEET_SIZE))
chunks = gff.read_gff(data)
creatures, sheets, known, slots = (bytearray(chunks[k]) for k in (CREATURES, SHEETS, KNOWN, SLOTS))
at = MEMBER * ravager.SHEET_SIZE
struct.pack_into('<I', sheets, at, 5625000)
sheets[at + 0x12] = 5
for field, value in ((0x1B, SHINOBI), (0x1E, LEVEL), (0x39, LEVEL)):   # (class, level, best level)
    sheets[at + field:at + field + 3] = bytes((value, 0, 0))
sheets[at + 0x3D] = KIT
sheets[at + 0x36] |= 0x80                # (Mislead known)
known[MEMBER * 15:MEMBER * 15 + 15] = bytes(15)
for spell in spells:
    known[MEMBER * 15 + spell // 8] |= 1 << spell % 8
for level in range(1, 8):
    slots[MEMBER * 34 + 11 + level] = 5
for m in range(4):
    struct.pack_into('<hh', sheets, m * ravager.SHEET_SIZE + 8, 600, 600)
    struct.pack_into('b', sheets, m * ravager.SHEET_SIZE + 0x21, -12)
    struct.pack_into('<h', creatures, m * 49, 600)
    struct.pack_into('b', creatures, m * 49 + 0x12, -12)
save['SAVE01.SAV'] = icons.with_chunks(data, {CREATURES: bytes(creatures), SHEETS: bytes(sheets), KNOWN: bytes(known),
                                              SLOTS: bytes(slots)})
for name, content in save.items():
    with open(os.path.join(folder, name), 'wb') as f:
        f.write(content)
