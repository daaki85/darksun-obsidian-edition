# sellsound.py: on a shop's screen (openshop.sh), S and TAKE IT as selltime.py, then the purse's sound followed:
# SOUND_REQ (+1822) asked and played (FFFFh again) while the shop's screen is still up (DS:11B2h 1), or not
# (logs/2026-12-07-sell-sound.md). PT_RAV=1: Wake of the Ravager (DSCLOG2's header; give BOX_OFF=1914, its SAVE_OFF,
# and SCREEN=0x143D, its SHOP_SCREEN byte), the dice log (ravdice.py) running.
import os, re, struct, time, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); __file__ = os.path.join(HERE, 'live.py'); exec(open(__file__).read())
from dsloader import sell, dicelog
low = g.read(0, game.CONVENTIONAL_AND_UPPER)
from dsloader import ravlog
sig = ravlog.HDR_SIG if os.environ.get('PT_RAV') else dicelog.HDR_SIG
hdr = next(m.start() for m in re.finditer(re.escape(sig), low) if m.start() % 16 == 0)
box = sell.box_at(gd, hdr, *([int(os.environ['BOX_OFF'], 0)] if os.environ.get('BOX_OFF') else []))
screen = ds * 16 + int(os.environ.get('SCREEN', '0x11B2'), 0)
W = subprocess.check_output(['xdotool', 'search'] + os.environ.get('WINQ', '--class dosbox').split()).split()[0].decode()
def w(o): return struct.unpack('<H', g.read(o, 2))[0]
seq0 = w(hdr + sell.TSR_SELL_SEQ)
subprocess.run(['xdotool', 'key', '--window', W, 's'])
t0 = time.monotonic()
while w(box + sell.SB_OFFER) == seq0 and time.monotonic() - t0 < 5: time.sleep(0.002)
print('offer', g.read(box + sell.SB_TEXT, 32))
time.sleep(1.0)
subprocess.run(['python3', 'ravclick.py' if os.environ.get('PT_RAV') else 'click.py', '120', '92', 'none'], capture_output=True)
time.sleep(0.3)
subprocess.run(['xdotool', 'mousedown', '1']); time.sleep(0.1)
t2 = time.monotonic(); subprocess.run(['xdotool', 'mouseup', '1'])
seq = w(box + sell.SB_OFFER)
asked = played = None
while time.monotonic() - t2 < 4:
    t = time.monotonic() - t2
    r = w(hdr + dicelog.TSR_SOUND_REQ)
    if asked is None and r != 0xFFFF: asked = (t, r)
    if asked is not None and played is None and r == 0xFFFF: played = (t, g.read(screen, 1)[0])
    time.sleep(0.001)
print('SB_DONE', w(box + sell.SB_DONE) == seq, 'sound asked', asked, 'played (s, screen byte)', played,
      'still asked' if w(hdr + dicelog.TSR_SOUND_REQ) != 0xFFFF else '')
