# nightprobe.py [HOUR | R,G,B | off]: the map's colours for an hour, written into DSCLOG's (or DSCLOG2's) night pass by hand.
# (NIGHT_PASS: NIGHT_ON and the game's clock.) With HOUR (0-23.75), the map's colours for that hour written (nighttint.night_table from DSCLOG's DAC)
# and the view drawn again, whatever the area (a test's: the Loader writes it again when the hour, the
# palette or the area under the sky changes); "off" puts the colours back. Memory only: no save after.
import os, sys, struct; HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from paths import REPO
sys.path.insert(0, os.path.join(REPO, 'obsidian-edition'))
from dsloader import nighttint, rings
from dsloader.process import find_dosbox_processes
from hostbase import connect
pidf = os.path.join(os.environ.get('PLAYTEST_WORK', '/tmp/playtest'), 'rav.pid')
pid = int(open(pidf).read().split()[0]) if os.path.exists(pidf) and os.path.exists('/proc/%s' % open(pidf).read().split()[0]) \
    else max(p for p, _ in find_dosbox_processes())
g = connect(pid)
mem = g.read(0, 0x110000)
# Shattered Lands' DSCLOG (NIGHT_ON's offset at +1901) or the sequel's DSCLOG2 (+2138), whichever is loaded
hdr, night_word = next((i, w) for i in range(0, len(mem), 16) for sig, w in ((b'DSCLOGvf', 1901), (b'DSCLOGR1', 2138))
                       if mem[i:i + 8] == sig)
tail, off = struct.unpack('<H', g.read(hdr + 1834, 2))[0], struct.unpack('<H', g.read(hdr + night_word, 2))[0]
at = tail * 16 + off
if g.read(at - len(nighttint.MARK), len(nighttint.MARK)) != nighttint.MARK:
    sys.exit('no NIGHT mark before +1901\'s offset: this helper has no night pass')
print('night_on %d (tail %04X:%04X)' % (g.read(at, 1)[0], tail, off))
if len(sys.argv) > 1:
    if sys.argv[1] == 'off':
        g.write(at, b'\x00')
    else:
        arg = sys.argv[1]  # an hour, or a light of its own: R,G,B (each a part of the colour kept)
        rgb = tuple(float(v) for v in arg.split(',')) if ',' in arg else nighttint.light(int(float(arg) * 3600))
        far = struct.unpack('<H', g.read(hdr + rings.TSR_FAR_SEG, 2))[0] * 16
        dac = g.read(far + struct.unpack('<H', g.read(hdr + rings.TSR_DAC, 2))[0], 768)
        g.write(at, b'\x00')
        g.write(at + 1, nighttint.night_table(bytes(dac), rgb, frozenset(range(32)) if night_word == 2138 else nighttint.CYCLED))
        g.write(at, b'\x01')
        print('light', rgb)
    g.write(hdr + (1922 if night_word == 2138 else 242), struct.pack('<H', 1))  # (VIEW_REDRAW: DSCLOG2's +1922)
