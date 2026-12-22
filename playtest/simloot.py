# simloot.py THING: T on map thing THING (a body: bodyitems.py lists them) without its window, as DSCLOG's LOOT_KEY
# counts it (LOOT_THING, LOOT_MODE 0, LOOT_SEQ + 1), for the dice log to loot it: a test where clicking is awkward.
import os, re, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__)); __file__ = os.path.join(HERE, 'live.py'); exec(open(__file__).read())
from dsloader import dicelog, loot
low = g.read(0, game.CONVENTIONAL_AND_UPPER)
hdr = next(m.start() for m in re.finditer(re.escape(dicelog.HDR_SIG), low) if m.start() % 16 == 0)
seq, thing, mode = struct.unpack('<HHH', g.read(hdr + loot.TSR_LOOT_SEQ, 6))
print('before', seq, hex(thing), mode)
g.write(hdr + loot.TSR_LOOT_THING, struct.pack('<HH', int(sys.argv[1]), 0))
g.write(hdr + loot.TSR_LOOT_SEQ, struct.pack('<H', (seq + 1) & 0xFFFF))
