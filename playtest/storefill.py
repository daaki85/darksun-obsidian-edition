# storefill.py [rav] [LEFT | --table N]: how full the game's picture store is, and with LEFT, filled at once but for LEFT bytes of what the
# original game gives it, as a fight with a hundred spells fills it: one slot of the picture table (cachelist.py) more, a free one
# of no use to anything, placed so that the next picture goes there. In the original game and in the mod before 2026-12-27, the
# next pictures past the end can't be read back and every figure leaves the map; the mod's own store is 1 MB more
# (gamepatch's picture_store). Wake of the Ravager empties its store then and goes on. "rav" for Wake of the Ravager ($WORK/rav.pid). Never save after it: load again.
# --table N: the table itself filled till N of its 300 slots are free, with made-up pictures of 2,800 bytes (what a spell's take)
# out of memory: the next pictures past 300 must take slots nobody uses (DSCLOG's PIC_REUSE; slotcount.py counts them).
import argparse, os, struct, sys
PT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
from dsloader import game
from dsloader.__main__ import connect
rav = 'rav' in sys.argv[1:]
free = int(sys.argv[sys.argv.index('--table') + 1]) if '--table' in sys.argv else None
left = [int(a) for a in sys.argv[1:] if a.isdigit()] if free is None else []
work = os.environ.get('PLAYTEST_WORK', '/tmp/playtest')
g = connect(argparse.Namespace(pid=int(open(os.path.join(work, 'rav.pid' if rav else 'dsun.pid')).read().split()[0]), host_base=None))
ds = game.find_data_segment(g)
# (the table's segment and offset from the load segment, the count's place in DS, the store's own size)
TABLE, COUNT, SIZE = (0x42A2 * 16 + 0xCA8, 0x265D, 0x123360) if rav else (0x3E60 * 16, 0x1F84, 0xB5000)
table = (ds - (0x47E0 if rav else game.DGROUP)) * 16 + TABLE


def slots():
    n, = struct.unpack('<H', g.read(ds * 16 + COUNT, 2))
    return [struct.unpack_from('<HIi', g.read(table + k * 16, 16)) for k in range(n)]


all_ = slots()
end = max(place + length for _, length, place in all_)
print(f'slots {len(all_)}, store used to {end} of the original {SIZE}')
if left:
    place = SIZE - left[0] - 16
    assert place > end and len(all_) < 300, 'no room for the slot'
    g.write(table + len(all_) * 16, struct.pack('<HIiHHBB', 0xFFFE, 16, place, 0, 0, 0, 0))
    g.write(ds * 16 + COUNT, struct.pack('<H', len(all_) + 1))
    print(f'filled: {left[0]} bytes left of the original size')
if free is not None:
    for k in range(len(all_), 300 - free):
        g.write(table + k * 16, struct.pack('<HIiHHBB', 0xE000 + k, 2800, end, 0, 0, 0, 0))
        end += 2800
    g.write(ds * 16 + COUNT, struct.pack('<H', max(len(all_), 300 - free)))
    print(f'table filled: {free} of 300 slots free, store used to {end}')
