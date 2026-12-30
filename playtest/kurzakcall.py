# kurzakcall.py SECONDS: Kurzak's call to the arena, printed at each change (every quarter second): the game's clock,
# the call's number (136), the seconds since the script last noted the time (its big number 4), the flags 20 (the alarm),
# 495, 496, 511 and 797 (Legcrusher seen dead), a fight on, the leader's square, Kurzak's and Legcrusher's.
import os, struct, sys, time
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'live.py')).read())
from dsloader import game, quests
last, end = None, time.time() + float(sys.argv[1])
while time.time() < end:
    try:
        numbers, longs = game.numbers_pointer(gd), game.longs_pointer(gd)
        call = struct.unpack('<h', g.read(numbers + 272, 2))[0]
        noted = struct.unpack('<i', g.read(longs + 16, 4))[0]
        who = {}
        for t, c in dict(gd.combatants()).items():
            n = gd.creature_name(c)
            if n in ('Kurzak', 'Legcrusher'):
                x, y = struct.unpack('<HH', g.read(ds * 16 + 0x669D + t * 32, 4))
                who[n] = (x >> 4, y >> 4)
        now = gd.game_time()
        x, y = gd.party_position()
        key = (call, noted, [n for n in (20, 495, 496, 511, 797) if gd.flag(n)], int(gd.fight_on()), tuple(sorted(who)))
        if key != last or '-v' in sys.argv:
            print(time.strftime('%H:%M:%S'), 'clock', now, 'call', call, 'since', now - noted, 'flags', key[2],
                  'fight', key[3], 'leader', (x >> 4, y >> 4), who, flush=True)
            last = key
    except (OSError, struct.error) as e:
        print('?', e, flush=True)
    time.sleep(0.25)
