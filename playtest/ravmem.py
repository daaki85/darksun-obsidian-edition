"""ravmem.py [hp=M:V] [psp=M:V] [status=M:V] [int=M:V] [slots=M:L:N] [wslots=M:L:N] [hit=M:0]: Wake of the Ravager's party
for a rest or spell test, setmem.py's twin (the running sequel, $WORK/rav.pid). With no argument it prints each
member: its creature (31h bytes at the far pointer DS:19C9h: hit points +0, PSP +2, the sheet's number +4, status
+14h (1 fine, 7 dead), CON +1Bh), the sheet's most hit points (+8), classes and levels, its priest slots left
(DS:4474h + 22h a member + the spell level, 1-7) and its wizard slots left (DS:4469h the same way), and the effects
on it (10 bytes each at (DS-96Fh):24Dh, their count DS:2100h: the owner's word, the effect's byte +6).
The arguments are test edits (never save after one), M the member 0-3:
  hp=M:V       the creature's hit points          psp=M:V      its PSP
  status=M:V   its status byte                    slots=M:L:N  its priest slots left of spell level L
  hit=M:V      1: hit this round, so no cast ("YOU WERE HIT"); 0 lets a member hit just now cast (the bytes at
               (the selector 308h):B2h, one a creature, read at 5A147h)
  wslots=M:L:N its wizard slots left of level L   int=M:V      its INT (+1Ch, what the game's rolls read)
Run from playtest/."""
import argparse, os, struct, sys
PT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import game, ravager
WORK = os.environ.get('PLAYTEST_WORK', '/tmp/playtest')
g = connect(argparse.Namespace(pid=int(open(os.path.join(WORK, 'rav.pid')).read()), host_base=None))
ds = game.find_data_segment(g) * 16
far = lambda at: (lambda off, seg: seg * 16 + off)(*struct.unpack('<HH', g.read(ds + at, 4)))
creatures, sheets = far(0x19C9), far(0x19C5)
PRIEST, WIZARD, STRIDE = 0x4474, 0x4469, 0x22
EFFECTS, EFFECT_COUNT = ds - 0x96F0 + 0x24D, ds + 0x2100


def effects():
    """[(the record's address, its owner's word, its effect byte)] for every effect the game holds."""
    n = struct.unpack('<H', g.read(EFFECT_COUNT, 2))[0]
    out = []
    for i in range(min(n, 200)):
        rec = g.read(EFFECTS + 10 * i, 10)
        out.append((EFFECTS + 10 * i, struct.unpack_from('<H', rec, 0)[0], rec[6]))
    return out


for arg in sys.argv[1:]:
    name, value = arg.split('=')
    v = [int(x, 0) for x in value.split(':')]
    cr = creatures + v[0] * 0x31
    if name == 'hp':
        g.write(cr, struct.pack('<H', v[1]))
    elif name == 'psp':
        g.write(cr + 2, struct.pack('<H', v[1]))
    elif name == 'int':  # (a test edit: the INT the game's rolls read, creature +1Ch)
        g.write(cr + 0x1C, bytes((v[1],)))
    elif name == 'status':
        g.write(cr + 0x14, bytes((v[1],)))
    elif name == 'hit':  # (0: not hurt this round, so M may cast)
        g.write(struct.unpack('<H', g.read(ds - 0x47E00 + 0x45E80 + 0x308, 2))[0] * 16 + 0xB2 + v[0], bytes((v[1],)))
    elif name in ('slots', 'wslots'):
        g.write(ds + (PRIEST if name == 'slots' else WIZARD) + STRIDE * v[0] + v[1], bytes((v[2],)))
    else:
        sys.exit('unknown edit ' + name)
all_effects = effects()
for m in range(4):
    cr = g.read(creatures + m * 0x31, 0x31)
    sheet = g.read(sheets + struct.unpack_from('<H', cr, 4)[0] * ravager.SHEET_SIZE, ravager.SHEET_SIZE)
    hp, psp = struct.unpack_from('<hh', cr, 0)
    print('#%d hp %d/%d psp %d status %d CON %d classes %s levels %s priest slots %s wizard slots %s effects %s' % (
        m, hp, struct.unpack_from('<H', sheet, 8)[0], psp, cr[0x14], cr[0x1B], list(sheet[0x1B:0x1E]),
        list(sheet[0x1E:0x21]), list(g.read(ds + PRIEST + STRIDE * m + 1, 7)),
        list(g.read(ds + WIZARD + STRIDE * m + 1, 10)), [e[2] for e in all_effects if e[1] == m]))
