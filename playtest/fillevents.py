# fillevents.py [fill N OWNER... | list OWNER] [--sequel]: the game's list of timed effects filled for a test (memory only, never save after).
# fill N OWNER...: real timed effects (effect 15, Detect Invisible; the sequel's 25) given to the combatants named, in
# turn, each with its end in the event queue (the first list: a far pointer at DS:2FBEh, its count DS:2FC6h; the
# sequel's 2A63h, 2A6Bh), until the queue holds N events (its most is 100). The first added ends 2 hours from now, each
# next one a minute later. list OWNER: that combatant's effects with the seconds each has left ("no end" one with none in the queue), then the
# queue's count and its soonest three. --sequel: Wake of the Ravager ($WORK/rav.pid).
# (logs/2026-12-23-three-original-faults.md)
import argparse, os, struct, sys
PT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import game
SEQUEL = '--sequel' in sys.argv
args = [a for a in sys.argv[1:] if a != '--sequel']
WORK = os.environ.get('PLAYTEST_WORK', '/tmp/playtest')
g = connect(argparse.Namespace(pid=int(open(os.path.join(WORK, 'rav.pid' if SEQUEL else 'dsun.pid')).read()), host_base=None))
ds = game.find_data_segment(g) * 16
if SEQUEL:
    effects, count_at, queue_at, events_at, clock, scale_at, EFFECT = ds - 0x96F0 + 0x24D, 0x2100, 0x2A63, 0x2A6B, 0x9C0C, 0x9C0A, 25
else:
    effects = ds - game.DGROUP * 16 + game.EFFECTS_SEG * 16 + game.EFFECTS_OFF
    count_at, queue_at, events_at, clock, scale_at, EFFECT = (game.EFFECT_COUNT, game.EVENT_QUEUE, game.EVENT_COUNT,
                                                              game.GAME_TIME_PTR, game.GAME_TIME_SCALE, 15)
word = lambda at: struct.unpack('<H', g.read(ds + at, 2))[0]
far = lambda at: (lambda off, seg: seg * 16 + off)(*struct.unpack('<HH', g.read(ds + at, 4)))
now = struct.unpack('<i', g.read(far(clock), 4))[0] // g.read(ds + scale_at, 1)[0]
queue = far(queue_at)
recs = [g.read(effects + i * 10, 10) for i in range(word(count_at))]
events = [g.read(queue + i * 17, 17) for i in range(word(events_at))]
if args[0] == 'fill':
    owners, i = [int(a) for a in args[2:]], 0
    while len(events) < int(args[1]):
        owner = owners[i % len(owners)]
        used = {r[7] for r in recs if struct.unpack_from('<h', r)[0] == owner}
        handle = next(h for h in range(100, 256) if h not in used)
        events.append(struct.pack('<iBhB', now + 7200 + 60 * i, game.EVENT_EFFECT_ENDS, owner, handle) + bytes(9))
        recs.append(struct.pack('<hhhBBBB', owner, owner, 13, EFFECT, handle, 0, 0))
        i += 1
    events.sort(key=lambda e: struct.unpack_from('<i', e)[0])
    recs.sort(key=lambda r: struct.unpack_from('<h', r)[0])
    g.write(effects, b''.join(recs)); g.write(ds + count_at, struct.pack('<H', len(recs)))
    g.write(queue, b''.join(events)); g.write(ds + events_at, struct.pack('<H', len(events)))
    print('filled:', len(events), 'events,', len(recs), 'effects')
else:
    ends = {struct.unpack_from('<hB', e, 5): struct.unpack_from('<i', e)[0] - now for e in events if e[4] == game.EVENT_EFFECT_ENDS}
    mine = [r for r in recs if struct.unpack_from('<h', r)[0] == int(args[1])]
    for r in mine:
        print('effect', r[6], 'spell', struct.unpack_from('<h', r, 4)[0], 'ends in', ends.get((int(args[1]), r[7]), 'no end'))
    print('events', len(events), 'effects', len(recs), 'soonest', [(struct.unpack_from('<i', e)[0] - now,) + struct.unpack_from('<BhB', e, 4) for e in events[:3]])
