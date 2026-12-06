# ravsound.py N...: have DSCLOG2 play sound N from the sequel's map main loop (its header's SOUND_REQ, +1822, as
# playsound.py does DSCLOG's): one of the sequel's own (0-139: PLAY_SOUND plays no other) or one of the mod's by Shattered Lands' number (140 the
# hiding's, 141 the purse's: DSCLOG2's PLAY_SOUND plays them as the sequel's BVOC 239, 240). With several, 3 s between
# them; with PT_AUDIO set (ravstart.sh's), the recording's size printed before and after each, for soundmatch.py.
# Prints "played" once DSCLOG2 took it, and its MOD_SOUNDS count (+1886). Run from playtest/ with the sequel running.
import argparse, os, struct, sys, time
PT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
from dsloader.__main__ import connect  # noqa: E402
a = argparse.ArgumentParser(); a.add_argument('numbers', nargs='+', type=int); a = a.parse_args()
WORK = os.environ.get('PLAYTEST_WORK', '/tmp/playtest')
g = connect(argparse.Namespace(pid=int(open(os.path.join(WORK, 'rav.pid')).read()), host_base=None))
hdr = struct.unpack('<H', g.read(0xF5 * 4 + 2, 2))[0] * 16  # (DSCLOG2's segment, its header at 0)
audio = os.environ.get('PT_AUDIO')
word = lambda at: struct.unpack('<H', g.read(hdr + at, 2))[0]
for k, n in enumerate(a.numbers):
    if k:
        time.sleep(3)
    before = os.path.getsize(audio) if audio else None
    g.write(hdr + 1822, struct.pack('<H', n))
    for _ in range(40):
        time.sleep(0.1)
        if word(1822) == 0xFFFF:
            break
    time.sleep(2)
    print(n, 'played' if word(1822) == 0xFFFF else 'not taken', 'mod_sounds', word(1886),
          '' if audio is None else 'audio %d %d' % (before, os.path.getsize(audio)))
