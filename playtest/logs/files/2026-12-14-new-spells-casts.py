# 2026-12-14-new-spells-casts.py MEMBER [B1,B2,...]: a member's priest casts left by spell level in the running sequel
# (DS:446Ah + 22h a member + 0Bh, 7 bytes), read, or set (2026-12-14: 1 5,5,4,3,2,2,1 for Terrannus, made an air cleric
# of level 12 with ravlevel.py: the 6th-level page needs a cast there). A test edit: never save after.
import argparse, os, struct, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import game
g = connect(argparse.Namespace(pid=int(open(os.path.join(os.environ.get('PLAYTEST_WORK', '/tmp/playtest'), 'rav.pid')).read()), host_base=None))
ds = game.find_data_segment(g); m = int(sys.argv[1]); at = ds * 16 + 0x446A + 0x22 * m + 0x0B
if len(sys.argv) > 2:
    g.write(at, bytes(int(x) for x in sys.argv[2].split(',')))
print('member', m, 'priest casts', list(g.read(at, 7)))
