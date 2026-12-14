# 2026-12-14-new-spells-ivt.py: the first 60h bytes of the running sequel's memory (the interrupt table), as a spell
# record read through a null pointer gives them: the record's 20h bytes, the name at +20h, the short name at +40h.
import argparse, os, struct, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'obsidian-edition'))
from dsloader.__main__ import connect
g = connect(argparse.Namespace(pid=int(open(os.path.join(os.environ.get('PLAYTEST_WORK', '/tmp/playtest'), 'rav.pid')).read()), host_base=None))
b = g.read(0, 0x60)
for a in range(0, 0x60, 16):
    row = b[a:a + 16]
    print('%04X  %s  %s' % (a, ' '.join('%02X' % x for x in row), ''.join(chr(x) if 32 <= x < 127 else '.' for x in row)))
print('record +0..1Fh:', b[:0x20].hex())
print('name +20h (32):', bytes(b[0x20:0x40]))
print('short +40h (9):', bytes(b[0x40:0x49]))
