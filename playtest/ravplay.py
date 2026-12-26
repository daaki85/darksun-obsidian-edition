# ravplay.py SECONDS STAGE OUT [TAG]: a late fight of the running sequel played to its end, for how hard it is
# (RESEARCH-RAVAGER.md, "How hard is a late fight?"): its talk pressed on, ravstage.py's party of STAGE full as round 1
# starts, then Computer Control. `ravdice.py` must write $WORK/d.txt. One line of result goes to OUT: won, LOST or time, the
# rounds, each member's hit points and status, and how often each of the enemies' strongest spells did damage.
# PLAYER=1: the two fighters (members 2 and 3) are played as a person would, Tab and Return at the foe RAV_FIRST
# (ravdice.py) names. POTIONS=N: a member under 40% drinks a potion of Heal instead of acting, N in all (written in memory:
# full hit points for the turn). GATES=1: the last battle without the other gates' six elementals, as after killing them
# there first (the walkthrough's way). In the last battle the fight is counted from the Lord Warrior's own wards on.
import argparse, os, re, struct, subprocess, sys, time
PT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import game, ravager
STRONGEST = ('Chain Lightning', 'Prismatic Spray', 'Incendiary Cloud', 'Meteor Swarm', 'Blade Barrier', 'Firestorm')
COMPUTER = 0x20                       # creature +18h
DOWN = (3, 4, 5, 6, 7)                # creature +14h: out of the fight
seconds, stage, results = float(sys.argv[1]), sys.argv[2], sys.argv[3]
tag = sys.argv[4] if len(sys.argv) > 4 else stage
work = os.environ.get('PLAYTEST_WORK', '/tmp/playtest'); log = os.path.join(work, 'd.txt')
pid = int(open(os.path.join(work, 'rav.pid')).read())
g = connect(argparse.Namespace(pid=pid, host_base=None)); ds = game.find_data_segment(g)
elementals = (b'Grt Fire Elem', b'Grtr Water Elem', b'Grt Earth Elem') if os.environ.get('GATES') else ()
window = subprocess.run(['xdotool', 'search', '--pid', str(pid)], capture_output=True, text=True).stdout.split()[-1]
fighters = (2, 3) if os.environ.get('PLAYER') else ()
potions = int(os.environ.get('POTIONS') or 0); drunk = 0


def far(offset):
    low, high = struct.unpack('<HH', g.read(ds * 16 + offset, 4))
    return high * 16 + low


def key(name): subprocess.run(['xdotool', 'key', '--window', window, name])
def turn(): return struct.unpack('<H', g.read(ds * 16 + 0x426D, 2))[0]
def end_turn(): key('q'); time.sleep(0.7); key('e'); time.sleep(0.7)
def most(member): return struct.unpack('<h', g.read(far(0x19C5) + member * ravager.SHEET_SIZE + 8, 2))[0]


def party():
    """Each member's hit points and status, and Computer Control off for those a person plays now."""
    creatures, members = far(0x19C9), []
    for m in range(4):
        c = g.read(creatures + m * 0x31, 0x31); hp = struct.unpack_from('<h', c)[0]
        by_hand = m in fighters or m in thirsty
        if bool(c[0x18] & COMPUTER) == by_hand:
            g.write(creatures + m * 0x31 + 0x18, bytes([c[0x18] ^ COMPUTER]))
        members.append((hp, c[0x14]))
    return members


def out(names):
    """The creatures of these names killed in memory: no hit points and Dead."""
    creatures = far(0x19C9)
    for n in range(4, 60):
        c = g.read(creatures + n * 0x31, 0x31)
        if c[0x21:].split(b'\0')[0] in names and struct.unpack_from('<h', c)[0] > 0:
            g.write(creatures + n * 0x31, b'\0\0'); g.write(creatures + n * 0x31 + 0x14, b'\x07')


def strike(member):
    for _ in range(3):
        key('Tab'); time.sleep(0.5); key('Return')
        for _ in range(8):
            time.sleep(0.4)
            if turn() != member: return
    end_turn()


def drink(member):
    global potions, drunk
    g.write(far(0x19C9) + member * 0x31, struct.pack('<h', most(member)))
    potions -= 1; drunk += 1; end_turn()


start = time.time(); began = None; quiet = start; before = None; how = 'time'; thirsty = set(); seen = ''
at = 0
if stage == 'end': at = max(open(log, 'rb').read().find(b'to Lord Warrior'), 0)
while time.time() < start + seconds:
    if not os.path.exists('/proc/%d' % pid): how = 'GAME GONE'; break
    members, now = party(), turn()
    thirsty = {m for m, (hp, st) in enumerate(members) if potions and began and st in (0, 1) and 0 < hp < 0.4 * most(m)}
    if (members, now) != before: quiet, before = time.time(), (members, now)
    with open(log, encoding='utf-8', errors='replace') as f: f.seek(at); seen = f.read()
    if 'Round 1:' in seen and not began:
        began = time.time()
        subprocess.run([sys.executable, os.path.join(PT, 'ravstage.py'), stage, 'hp'], stdout=subprocess.DEVNULL)
    if elementals and began and time.time() - began < 40: out(elementals)
    if began and 'Fight over' in seen: how = 'won'; break
    if began and time.time() - began > 5 and all(hp <= 1 or st in DOWN for hp, st in members): how = 'LOST'; break
    idle = time.time() - quiet
    if began and now in thirsty and idle > 0.9: drink(now); quiet = time.time(); continue
    if began and now in fighters and members[now][0] > 0 and idle > 0.9: strike(now); quiet = time.time(); continue
    if idle > (9 if began else 4):
        if began and now < 4: end_turn()   # (a member who can't act, or an END MOVE menu left up; E alone opens EFFECTS)
        else: key('space')
        quiet = time.time()
    time.sleep(0.5)
time.sleep(2)
with open(log, encoding='utf-8', errors='replace') as f: f.seek(at); seen = f.read()
spells = {s: seen.count(s + ' damage') for s in STRONGEST if s + ' damage' in seen}
rounds = max([int(n) for n in re.findall(r'^Round (\d+)', seen, re.M)] or [0])
line = '%s %s: %d rounds, %d potions, party %s, %d seconds, strongest %s %s' % (
    tag, how, rounds, drunk, party(), time.time() - start, spells or 'none', ' | '.join(re.findall(r'^Fight over.*$', seen, re.M)))
with open(results, 'a') as f: f.write(line + '\n')
print(line)
