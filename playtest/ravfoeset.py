# ravfoeset.py [INDEX [race=N] [con=N]]: Wake of the Ravager's foes for a test (memory only, never save after):
# lists each foe standing (creature side +15h 7, HP +0 above 0; the creatures 31h bytes at the far pointer DS:19C9h)
# with its sheet (creature +4; the Loader's 48h sheets at DS:19C5h), the sheet's race (+12h) and the creature's CON
# (+1Bh); with an INDEX writes its sheet's race (creatures of one kind share a sheet, so all of them change) and its
# CON. Then DSCLOG2's race_save_count and con_save_count (RACE_SAVE, RACE_POISON, CON_SAVE) and its rules_hi
# (1024: CON as in AD&D). Made for the dwarves' and halflings' saves (2026-12-15,
# logs/2026-12-15-dwarf-halfling-saves.md): the Tyr ambush's Draxans made dwarves. The table holds 64 creatures (the save's
# chunk 9): what follows it are the map's things, and a write there leaves a save with no party and no walls.
import argparse, os, struct, sys
PT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PT); sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
from buildcheck_syms import rav_helper  # noqa: E402
from dsloader.__main__ import connect  # noqa: E402
from dsloader import game  # noqa: E402
from paths import WORK  # noqa: E402

MOST = 64
g = connect(argparse.Namespace(pid=int(open(os.path.join(WORK, 'rav.pid')).read()), host_base=None))
ds = game.find_data_segment(g)


def far(at):
    off, seg = struct.unpack('<HH', g.read(ds * 16 + at, 4))
    return seg * 16 + off


creatures, sheets = far(0x19C9), far(0x19C5)
args = sys.argv[1:]
if args:
    cr = creatures + int(args[0]) * 0x31
    sheet = struct.unpack('<H', g.read(cr + 4, 2))[0]
    for arg in args[1:]:
        key, value = arg.split('=')
        if key == 'race':
            g.write(sheets + sheet * 0x48 + 0x12, bytes((int(value),)))
        elif key == 'con':
            g.write(cr + 0x1B, bytes((int(value),)))
for i in range(MOST):
    cr = creatures + i * 0x31
    hp = struct.unpack('<h', g.read(cr, 2))[0]
    if g.read(cr + 0x15, 1)[0] == 7 and hp > 0:
        sheet = struct.unpack('<H', g.read(cr + 4, 2))[0]
        print(i, 'HP', hp, 'sheet', sheet, 'race', g.read(sheets + sheet * 0x48 + 0x12, 1)[0], 'CON', g.read(cr + 0x1B, 1)[0])
base, image = rav_helper(g)
word = lambda name: struct.unpack('<H', g.read(base + image[name], 2))[0]  # noqa: E731
print('race_save_count', word('race_save_count'), 'con_save_count', word('con_save_count'),
      'rules_hi', hex(word('rules_hi')))
