# bodywatch.py: polls the map's things for bodies (objects 1101, the thri-kreen's 2666, a golem's rubble 4231, a braxat's 5796) every 0.3 s and appends
# each change to $WORK/bodywatch.log with the dice log's line count and whether a fight is on, and the changed
# records' 32 bytes (run it in the background; it reads the DOSBox it started on, so restart it after a restart).
import os, struct, time; HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'live.py')).read())
prev = None
out = open(os.path.join(WORK, 'bodywatch.log'), 'a')
while True:
    try:
        raw = g.read(ds*16 + 0x6694, 520*32)
    except Exception as e:
        out.write(f'ERR {e}\n'); out.flush(); time.sleep(2); continue
    cur = {}
    for t in range(520):
        rec = raw[t*32:t*32+32]
        obj = struct.unpack_from('<h', rec, 0x1A)[0]
        if abs(obj) in (1101, 2666, 4231, 5796):
            cur[t] = (obj, rec.hex())
    if cur != prev:
        n = sum(1 for _ in open(os.path.join(WORK, 'dice.txt'), errors='replace'))
        out.write(f'{time.strftime("%H:%M:%S")} dice {n} fight {gd.fight_on()} bodies {[(t,o) for t,(o,_) in sorted(cur.items())]}\n')
        for t,(o,h) in sorted(cur.items()):
            if prev is None or t not in prev or prev[t][1] != h: out.write(f'   {t} {h}\n')
        out.flush(); prev = cur
    time.sleep(0.3)
