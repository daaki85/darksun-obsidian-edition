# musicwatch.py [SECONDS]: Shattered Lands' music state, one line each time it changes (polled every 10 ms;
# default one line): the driver's volume (load + 3931h:2AEh, what the driver plays at), the game menu's MUSIC
# volume (DS:232Eh), the music switch (DS:11AAh, 1 on: the menu's note and F4), the walking-music latch
# (DS:0D9Ah: the branch the scripts' REQUEST 16 last asked for; the fight's end asks for branch 1 only when
# it isn't 1), the branch last asked of the driver (load + 3931h:2C8h) and whether a fight is on. The driver
# needs a music device (DS:1162h, 1 with one: not the switch). Found 2026-12-15
# (logs/2026-12-15-preserver-quirks.md): run it in the background across a fight to see the volume and branch.
import sys, os, struct, time
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'live.py')).read())
drv = (ds - 0x4356 + 0x3931) * 16  # the music driver's data (the game's load segment + 3931h)
b = lambda a: g.read(a, 1)[0]
w = lambda a: struct.unpack('<H', g.read(a, 2))[0]
end, last, t0 = time.time() + float(sys.argv[1] if sys.argv[1:] else 0), None, time.time()
while True:
    s = (b(drv + 0x2AE), b(ds * 16 + 0x232E), w(ds * 16 + 0x11AA), b(ds * 16 + 0xD9A), b(drv + 0x2C8),
         int(gd.fight_on()), w(ds * 16 + 0x1162))
    if s != last:
        print(f"{time.time() - t0:7.2f} volume {s[0]} (menu {s[1]}) switch {s[2]} latch {s[3]} branch {s[4]} "
              f"fight {s[5]} device {s[6]}", flush=True)
        last = s
    if time.time() >= end:
        break
    time.sleep(0.01)
