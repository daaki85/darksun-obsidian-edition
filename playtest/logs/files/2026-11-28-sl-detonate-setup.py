# 2026-11-28-sl-detonate-setup.py: Seneca (member 3, fountain-user) made a psionicist 10 a few XP short of
# 11th, Detonate (power 0) not known, for a level up's PICK A PSIONIC POWER. A test edit: never save after.
import os, sys, struct
PT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
__file__ = os.path.join(PT, 'live.py'); exec(open(__file__).read())
from dsloader import game, aging
m = 3
rec = gd.creature(m); index = struct.unpack_from('<H', rec, 4)[0]
at = game.far_pointer(g, ds, game.SHEETS_PTR) + index * game.SHEET_SIZE
g.write(at + game.SHEET_CLASSES, bytes([game.PSIONICIST, 0, 0]))
g.write(at + game.SHEET_LEVELS, bytes([10, 0, 0]))
g.write(at + game.SHEET_XP, struct.pack('<I', 599990))
seg, = struct.unpack('<H', g.read((gd.load_seg + 0x4137) * 16 + 0x2F0, 2))
known = bytearray(g.read(seg * 16 + 0x77 + m * 0x22, 34))
known[0] = 0
g.write(seg * 16 + 0x77 + m * 0x22, bytes(known))
print('sheet', list(g.read(at + game.SHEET_CLASSES, 3)), list(g.read(at + game.SHEET_LEVELS, 3)),
      struct.unpack('<I', g.read(at, 4))[0], 'powers', [p for p, x in enumerate(known) if x >> 3])
