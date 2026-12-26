# ravstage.py STAGE [hp]: the party of `ravager-roost` in the running sequel ($WORK/rav.pid) at a later stage of the story:
# pyramid (Raenika's garden), volcano, crypt or end (the Lord Warrior). Levels from the XP the walkthrough's party has there,
# hit points, THAC0, a fighter's attacks, spell slots and the plus of the weapons and armor, with Computer Control on for all
# four. `hp` leaves the gear alone: the hit points and slots full again as a fight starts. The XP itself is set low, or the
# first big kill opens a level-up window in the middle of the fight. Memory only: never save after it.
import os, struct, sys, argparse
PT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import game, ravager, tables
#                     XP each, the weapons' plus, the armor's
STAGES = {'pyramid': (370000, 2, 1), 'volcano': (2200000, 3, 2), 'crypt': (2750000, 3, 3), 'end': (3080000, 4, 3)}
CLASSES = {2: 'cleric', 7: 'druid', 9: 'fighter', 10: 'gladiator', 11: 'preserver', 12: 'psionicist', 17: 'thief'}
FIGHTERS, PRIESTS, PRESERVER = (9, 10), (2, 7), 11
HP_AT_7, HP_AFTER_9 = (48, 64, 75, 165), (2, 2, 4, 6)   # each member's: at the save's level, and a level past 9th
xp, plus, armor = STAGES[sys.argv[1]]
work = os.environ.get('PLAYTEST_WORK', '/tmp/playtest')
g = connect(argparse.Namespace(pid=int(open(os.path.join(work, 'rav.pid')).read()), host_base=None))
ds = game.find_data_segment(g)


def far(offset):
    low, high = struct.unpack('<HH', g.read(ds * 16 + offset, 4))
    return high * 16 + low


def thac0(cls, level):
    if cls in FIGHTERS: return 21 - level
    if cls in PRIESTS: return tables.priest_thac0(level)
    return 20 - (level - 1) // (3 if cls == PRESERVER else 2)


creatures, sheets, items = far(0x19C9), far(0x19C5), far(0x19C1)
for m in range(4):
    sheet, creature = sheets + m * ravager.SHEET_SIZE, creatures + m * 0x31
    classes = g.read(sheet + 0x1B, 3); count = sum(1 for c in classes if c)
    levels = [sum(need <= xp // count for need in tables.RAV_XP[CLASSES[c]]) if c else 0 for c in classes]
    mean = sum(levels) / count
    hp = round(HP_AT_7[m] * min(mean, 9) / 7 + max(mean - 9, 0) * HP_AFTER_9[m])
    best = max(min(thac0(c, l) for c, l in zip(classes, levels) if c), 1)
    g.write(sheet, struct.pack('<I', 1000)); g.write(sheet + 8, struct.pack('<h', hp))
    g.write(sheet + 0x1E, bytes(levels)); g.write(sheet + 0x39, bytes(levels))
    g.write(creature, struct.pack('<h', hp)); g.write(creature + 0x16, struct.pack('<b', best))
    g.write(creature + 0x14, b'\x01')   # (Terrannus lies dead in the save)
    if max([l for c, l in zip(classes, levels) if c in FIGHTERS] or [0]) >= 13: g.write(sheet + 0x24, bytes([4]))
    for c, level in zip(classes, levels):
        if c in PRIESTS or c == PRESERVER:
            slots = ds * 16 + 0x446A + m * 0x22 + (0 if c == PRESERVER else 0x0B)
            for n in range(1, 10 if c == PRESERVER else 8):
                g.write(slots + n - 1, bytes([tables.rav_slots(c, level, n) or 0]))
    g.write(creature + 0x18, bytes([g.read(creature + 0x18, 1)[0] | 0x20]))
    print('member %d: levels %s, %d hit points, THAC0 %d' % (m, levels, hp, best))
if sys.argv[2:] != ['hp']:
    for n in range(15):   # (the party's gear in that save: armor by its slot, or Ar'Anda's bracers, item 3)
        at = items + n * 0x17; item = g.read(at, 0x17)
        g.write(at + 0x16, bytes([armor if item[0x13] in (0, 6, 9) or n == 3 else max(plus, item[0x16])]))
