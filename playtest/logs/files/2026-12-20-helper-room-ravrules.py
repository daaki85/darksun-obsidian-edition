# The running sequel's DSCLOG2 rules word (header +170): read, or bits OR'ed in (memory only, a test).
import argparse, os, struct, sys
PT = '/home/user/darksun-obsidian-edition/playtest'
sys.path.insert(0, PT); sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
from buildcheck_syms import rav_helper
from dsloader.__main__ import connect
g = connect(argparse.Namespace(pid=int(open('/tmp/playtest/rav.pid').read()), host_base=None))
base, sym = rav_helper(g)
at = base + sym['hdr'] + 170
w = struct.unpack('<H', g.read(at, 2))[0]
print('rules %#06x' % w)
if sys.argv[1:]:
    w |= int(sys.argv[1], 0); g.write(at, struct.pack('<H', w)); print('now %#06x' % w)
