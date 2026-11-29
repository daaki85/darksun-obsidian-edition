# ravmulticlass.py [RACE...]: Wake of the Ravager's creation screen asked, race by race, which classes and
# multiclass combinations it lets a character take (the screen open, as ravcreation.sh gets it, the dice log
# not needed). For each race (default 2-8: the portrait at 40,60 steps race and sex) it clicks each class
# on (x 255; cleric y 13 to thief 69, 8 apart), then each later class, then each later one again, reads the
# sheet being made (far DS:1429h: race +12h, classes +1Bh..+1Dh, 1-8 as the list) after each click, and
# clicks off what it put on. Prints each race's single classes, pairs and triples, as Shattered Lands'
# table-of-combinations names them (classoutfits' role names), and compares them with Shattered Lands'
# table in its program (DSUN.EXE 3E310h: a race's 8 rows of 9 bytes, a row a first class, byte 0 the
# second classes allowed, byte N the third classes allowed with N; a bit a class, cleric 80h to thief 1).
import sys, os, time, struct, argparse, subprocess
PT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import game
WORK = os.environ.get('PLAYTEST_WORK', '/tmp/playtest'); os.environ.setdefault('DISPLAY', ':55')
NAMES = {1: "Cleric", 2: "Druid", 3: "Fighter", 4: "Gladiator", 5: "Preserver", 6: "Psionicist", 7: "Ranger", 8: "Thief"}
RACES = {1: "human", 2: "dwarf", 3: "elf", 4: "half-elf", 5: "half-giant", 6: "halfling", 7: "mul", 8: "thri-kreen"}
g = connect(argparse.Namespace(pid=int(open(os.path.join(WORK, 'rav.pid')).read()), host_base=None))
ds = game.find_data_segment(g)


def pointer():
    return struct.unpack('<HH', g.read(ds * 16 + 0xA109, 4))


def click(x, y):
    for _ in range(15):
        px, py = pointer()
        if abs(px - x) <= 1 and abs(py - y) <= 1: break
        subprocess.run(['xdotool', 'mousemove_relative', '--', str(int((x - px) * 0.9)), str(int((y - py) * 1.4))]); time.sleep(0.2)
    subprocess.run(['xdotool', 'mousedown', '1']); time.sleep(0.3); subprocess.run(['xdotool', 'mouseup', '1']); time.sleep(0.9)


def sheet():
    off, seg = struct.unpack('<HH', g.read(ds * 16 + 0x1429, 4))
    s = g.read(seg * 16 + off, 0x42)
    return s[0x12], tuple(sorted(c for c in s[0x1B:0x1E] if c))


def cls(c):
    click(255, 13 + 8 * (c - 1))


def sl_combos(race):
    exe = open(os.path.join(WORK, 'inst', 'DSUN.EXE'), 'rb').read()
    t = exe[0x3E310 + (race - 1) * 72: 0x3E310 + race * 72]
    grid = exe[0x3E300 + (race - 1) * 2]
    bit = lambda c: 0x80 >> (c - 1)
    out = {(c,) for c in NAMES if grid & bit(c)}
    for a in NAMES:
        row = t[(a - 1) * 9:(a - 1) * 9 + 9]
        for b in NAMES:
            if b > a and row[0] & bit(b):
                out.add((a, b))
                for c in NAMES:
                    if c > b and row[b] & bit(c): out.add((a, b, c))
    return out


def ask(race):
    while sheet()[0] != race:
        click(40, 60)
    for c in sheet()[1]:
        cls(c)
    got = set()
    for a in NAMES:
        cls(a)
        if sheet()[1] != (a,):
            if a in sheet()[1]: cls(a)
            continue
        got.add((a,))
        for b in NAMES:
            if b <= a: continue
            cls(b)
            if sheet()[1] == (a, b):
                got.add((a, b))
                for c in NAMES:
                    if c <= b: continue
                    cls(c)
                    if sheet()[1] == (a, b, c):
                        got.add((a, b, c)); cls(c)
                cls(b)
            elif b in sheet()[1]:
                cls(b)
        cls(a)
        if sheet()[1]:  # (put back a first class the game kept)
            for c in sheet()[1]: cls(c)
    return got


name = lambda combo: '/'.join(NAMES[c] for c in combo)
races = [int(r) for r in sys.argv[1:]] or list(range(2, 9))
bad = 0
for race in races:
    got, want = ask(race), sl_combos(race)
    print(f"{RACES[race]}: {len(got)} ({', '.join(name(c) for c in sorted(got, key=lambda c: (len(c), c)))})", flush=True)
    if got != want:
        bad += 1
        print(f"  not in the sequel: {', '.join(name(c) for c in sorted(want - got)) or '-'}; "
              f"only in the sequel: {', '.join(name(c) for c in sorted(got - want)) or '-'}", flush=True)
    else:
        print("  the same as Shattered Lands'", flush=True)
sys.exit(1 if bad else 0)
