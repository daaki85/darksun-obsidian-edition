# kalprobe.py HEX: a script probe for a test in Shattered Lands, ravprobe.py's twin: Kalzith's talk (GPL 218 from
# 1, the Loader's script, in obsidian-edition/dos/GPLDATA.GFF) replaced by the script commands HEX, then return and
# exit. After `sh loadsave.sh selling-junk-celgor` (the pens' defiler, Celgor with 138 at 5: from selling-junk-user, whose 138 at 0 has the Loader take him off the map at the load since 2026-12-20), the eye on him and his Look box's Talk run
# it, as one of the party's (the leader) talking: `1400c000381531`-style calls (14h: place, script) run another
# script's part, a region's USE or look included, with no walk there (2026-11-30: the slime book, GPL 56 from
# C0h, logs/2026-11-30-read-languages-writing.md). The game reads the talk afresh at each talk. Never save after:
# start.sh and loadsave.sh write the copy afresh.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'obsidian-edition'))
from dsloader import gff
import probecheck
COPY = os.path.join(HERE, '..', 'obsidian-edition', 'dos', 'GPLDATA.GFF')
TALK, BEGIN = 218, 0x19  # (kalzith.SCRIPT; every script's first byte)
code = bytes.fromhex(sys.argv[1]) + probecheck.END
bad = probecheck.problem(code)  # (a number a byte short eats the return: #1234)
if bad:
    sys.exit(bad)
data = bytearray(open(COPY, 'rb').read())
_, start, size = gff.index_places(bytes(data), 'GPL ')[TALK]
if data[start] != BEGIN or len(code) >= size - 2:
    sys.exit('Kalzith talk not found, or the probe is longer than it')
data[start + 1:start + 1 + len(code)] = code
open(COPY, 'wb').write(data); print('Kalzith talk replaced:', len(code), 'bytes')
