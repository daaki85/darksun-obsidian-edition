# selltime.py: on a shop's screen (openshop.sh), S pressed and TAKE IT clicked, timing the Loader's answers to each
# (SB_OFFER, then SB_TAKE to SB_DONE), on DOSBox or the recompiled program (logs/2026-12-07-loot-sell-pause.md).
import os, re, struct, time, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); __file__ = os.path.join(HERE, 'live.py'); exec(open(__file__).read())
from dsloader import sell, dicelog
low = g.read(0, game.CONVENTIONAL_AND_UPPER)
hdr = next(m.start() for m in re.finditer(re.escape(dicelog.HDR_SIG), low) if m.start() % 16 == 0)
box = sell.box_at(gd, hdr)
W = subprocess.check_output(['xdotool', 'search'] + os.environ.get('WINQ', '--class dosbox').split()).split()[0].decode()
def w(o): return struct.unpack('<H', g.read(box + o, 2))[0]
seq0 = struct.unpack('<H', g.read(hdr + sell.TSR_SELL_SEQ, 2))[0]
t0 = time.monotonic()
subprocess.run(['xdotool', 'key', '--window', W, 's'])
t1 = time.monotonic()
while w(sell.SB_OFFER) == seq0 and time.monotonic() - t0 < 5:
    time.sleep(0.002)
print('S -> offer %.3f s (from key sent: %.3f)' % (time.monotonic() - t0, time.monotonic() - t1), g.read(box + sell.SB_TEXT, 24))
time.sleep(1.0)
subprocess.run(['python3', 'click.py', '120', '92', 'none'], capture_output=True)
time.sleep(0.3)
subprocess.run(['xdotool', 'mousedown', '1']); time.sleep(0.1)
t2 = time.monotonic(); subprocess.run(['xdotool', 'mouseup', '1'])
seq = w(sell.SB_OFFER)
while w(sell.SB_TAKE) != seq and time.monotonic() - t2 < 5: time.sleep(0.002)
t3 = time.monotonic()
while w(sell.SB_DONE) != seq and time.monotonic() - t2 < 5: time.sleep(0.002)
t4 = time.monotonic()
print('click -> SB_TAKE %.3f s, SB_TAKE -> SB_DONE %.3f s' % (t3 - t2, t4 - t3))
