# gameclock.py [HOUR | +HOUR]: the game's clock moved to HOUR (0-23) of its present day, in memory, and the
# header's KIT_OUTDOORS byte the Loader writes from it a tick later (daynight.py: 10h night, 20h a map
# open to the sun, 40h dark, the low bits the members under the sky); with no HOUR, only the time and the
# byte. A memory edit: never save after. For the day and night rules in a test fight
# (logs/2026-12-06-day-night-rules.md). +HOUR goes forward only: the area editor's "Test from here" takes a
# clock that goes back for a loaded save, and sets its own hour again.
import os, sys, struct, time
FORWARD = len(sys.argv) > 1 and sys.argv[1].startswith('+')
HOUR = int(sys.argv.pop(1)) if len(sys.argv) > 1 else None
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'live.py')).read())
from dsloader import freeze, game, nighttint, stealth
t = gd.game_time()
if HOUR is not None:
    scale = g.read(ds * 16 + game.GAME_TIME_SCALE, 1)[0]
    day = (t + game.CLOCK_START) // nighttint.DAY
    want = day * nighttint.DAY + HOUR * 3600 - game.CLOCK_START
    if want < (t if FORWARD else 0):  # (an hour before 08:00 on day 1: the next day's, the clock never below 0)
        want += nighttint.DAY
    g.write(game.far_pointer(g, ds, game.GAME_TIME_PTR), struct.pack('<i', want * scale))
    time.sleep(2.5)  # (the Loader writes the byte once a second)
print('time', t, '->', gd.game_time(), 'night' if stealth.night(gd) else 'day')
hdr = freeze.find_header(g.read(0, 0x110000))
print('KIT_OUTDOORS', hex(g.read(hdr + 350, 1)[0]) if hdr is not None else '? (no helper header)')
