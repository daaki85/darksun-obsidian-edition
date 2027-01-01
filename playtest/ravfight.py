# ravfight.py [state|begin|end|wait N|until N|cast X Y LEVELS|attack|fight [S]|tabfight [S]|shoot [S]]: Wake of the Ravager's fight by
# its memory. state: whose turn (DS:426Dh: 0-3 the party), the camera (DS:1408h) and each map object's
# place (the records 25h bytes apart from DS:67BBh, map x +3, y +5; on screen x - camera x, y -
# camera y, in game pixels; 0-3 the party; a figure's body about 12 right and 18 down of it). begin: a fight started, the crossed swords on the
# nearest thing on screen (before a fight nobody is on the foes' side yet). end: the member whose turn it is ends it (Q, the manual's key). wait N: until a party member's turn, at most N s.
# cast X Y LEVELS [OBJECT]: USE, LEVEL pressed LEVELS times, the spell's icon at X,Y, then aimed at the nearest
# object that isn't the party's (or at OBJECT, 0-3 a party member: a spell on oneself) and pressed. attack: the member whose turn it is attacks the nearest foe (side
# FOE_SIDE, standing) with the Walk pointer, the plain arrow (the manual: in a fight it walks to the foe and
# attacks; the sword and bow pointers start fights, they show a barred sword in one); fight [SECONDS]: that
# on every party turn until no foe stands or the party is down; tabfight [SECONDS]: the same with the mod's
# Tab (the nearest enemy) and Return (attack) instead, which reaches foes indoors; shoot [SECONDS]: a
# missile at a foe not beside the member (one in the bow's place: ravsetitem.py). Prints what it did. Run from playtest/.
import sys, os, time, struct, argparse, subprocess
PT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import game
WORK = os.environ.get('PLAYTEST_WORK', '/tmp/playtest'); os.environ.setdefault('DISPLAY', ':55')
pid = int(open(os.path.join(WORK, 'rav.pid')).read())
g = connect(argparse.Namespace(pid=pid, host_base=None)); ds = game.find_data_segment(g)
w = lambda off: struct.unpack('<H', g.read(ds*16 + off, 2))[0]
def turn(): return w(0x426D)
def objects():
    cx, cy = struct.unpack('<HH', g.read(ds*16 + 0x1408, 4)); out = []
    for i in range(64):
        r = g.read(ds*16 + 0x67BB + 0x25*i, 0x25)
        if r[:4] == b'\xff\xff\xff\xff' and r[4:8] == b'\xff\xff\xff\xff': continue
        x, y = struct.unpack_from('<HH', r, 3)
        if x < 0x8000 and y < 0x8000: out.append((i, x - cx, y - cy))
    return out
FOE_SIDE = 7  # (the opening's Draxans: the town's people are side 1)
def click(x, y, how='left'):
    subprocess.run(['python3', os.path.join(PT, 'ravclick.py'), str(x), str(y), how], capture_output=True)
def key(k):
    win = subprocess.run(['xdotool', 'search', '--pid', str(pid)], capture_output=True, text=True).stdout.split()[-1]
    subprocess.run(['xdotool', 'key', '--window', win, k])
def figure(i):
    for j, x, y in objects():
        if j == i: return x + 12, y + 18   # (the place is its square's corner: the body is about 12 right and 18 down)
cmd = sys.argv[1] if len(sys.argv) > 1 else 'state'
if cmd == 'state':
    print('turn', turn(), 'objects', objects())
elif cmd == 'end':
    t = turn(); print('ending turn of', t)
    if t < 4: key('q'); time.sleep(1.5); key('e'); time.sleep(3)   # (Q: its END menu, the manual's key; E: END TURN)
elif cmd == 'until':        # until member N's turn, ending the others' (at most 3 minutes)
    want = int(sys.argv[2]); end = time.time() + 180
    while time.time() < end and turn() != want:
        if turn() < 4: print('ending turn of', turn()); key('q'); time.sleep(1.5); key('e'); time.sleep(3)
        else: time.sleep(1)
    print('turn', turn())
elif cmd in ('attack', 'fight', 'tabfight', 'shoot', 'begin'):
    # the manual's way: in a fight the Walk pointer (the plain arrow) on a foe walks to it and attacks
    def foes():
        load = ds - 0x47E0
        sel = struct.unpack('<H', g.read((load + 0x45E8)*16 + 0x388, 2))[0]
        comb = g.read(sel*16 + 0xC33, 3*64); off, seg = struct.unpack('<HH', g.read(ds*16 + 0x19C9, 4))
        out = []
        for i, x, y in objects():
            if i < 4 or i >= 64 or comb[i*3] != 2: continue
            r = g.read(seg*16 + off + struct.unpack_from('<H', comb, i*3 + 1)[0]*0x31, 0x31)
            if r[0x15] == FOE_SIDE and struct.unpack_from('<h', r, 0)[0] > 0 and r[0x14] in (0, 1): out.append((i, x, y))
        return out
    def party_up():
        off, seg = struct.unpack('<HH', g.read(ds*16 + 0x19C9, 4))
        return any(struct.unpack('<h', g.read(seg*16 + off + m*0x31, 2))[0] > 0 for m in range(4))
    def strike():
        me = turn(); mx, my = figure(me)
        near = sorted((abs(x - mx) + abs(y - my), i, x, y) for i, x, y in foes() if 0 <= x < 300 and 0 <= y < 180)
        if not near: key('q'); time.sleep(1.5); key('e'); time.sleep(3); print('no foe on screen: turn of', me, 'ended'); return
        d, i, fx, fy = near[0]; click(fx + 10, fy + 22); time.sleep(5)
        print('attack by', me, 'on', i, 'distance', d, flush=True)
        if turn() == me: key('q'); time.sleep(1.5); key('e'); time.sleep(3)   # (its moves left: the turn ended)
    def tab_strike():  # (the mod's Tab, the nearest enemy, and Return, attack: no walk to aim, so foes indoors too)
        me = turn(); key('Tab'); time.sleep(1); key('Return'); time.sleep(6)
        print('Tab + Return by', me, flush=True)
        if turn() == me: key('q'); time.sleep(1.5); key('e'); time.sleep(3)   # (its moves left: the turn ended)
    def shoot():  # (the sword pointer on the nearest foe not beside the archer and not under the log's panel)
        me = turn(); mx, my = figure(me)
        for _ in range(6):
            if w(0x1440) == 4: break
            click(20, 150, 'right'); time.sleep(0.6)
        far = sorted((abs(x + 12 - mx) + abs(y + 18 - my), x, y) for i, x, y in foes() if 0 <= x < 300 and 10 <= y < 180
                     and max(abs(x + 12 - mx), abs(y + 18 - my)) > 40 and not (x > 120 and y > 120))
        if far: click(far[0][1] + 19, far[0][2] + 9); time.sleep(4)
        print('shot by', me, 'at', far[:1], flush=True)
        if turn() == me: key('q'); time.sleep(1); key('e'); time.sleep(1)
    if cmd == 'begin':  # (a fight started: the sword pointer, DS:1440h 4, on the nearest foe on screen)
        for _ in range(6):
            if w(0x1440) == 4: break
            click(160, 170, 'right'); time.sleep(0.6)
        mx, my = figure(0)
        for d, i, x, y in sorted((abs(x - mx) + abs(y - my), i, x, y) for i, x, y in objects() if i > 3 and 0 <= x < 300 and 10 <= y < 120)[:6]:
            for dx, dy in ((19, 9), (12, 18), (24, 4)):
                click(x + dx, y + dy); time.sleep(2)
                if foes(): break
            print('clicked thing', i, x, y, 'foes', len(foes()))
            if foes(): break
        print('pointer', w(0x1440), 'turn', turn(), 'foes', foes())
    elif cmd == 'attack':
        strike()
    elif cmd == 'shoot':  # shoot [SECONDS]: on every party turn
        end = time.time() + (int(sys.argv[2]) if len(sys.argv) > 2 else 60)
        while time.time() < end and foes() and party_up():
            if turn() < 4: shoot()
            else: time.sleep(0.5)
    elif cmd == 'tabfight':  # tabfight [SECONDS]: Tab + Return on every party turn, as fight
        end = time.time() + (int(sys.argv[2]) if len(sys.argv) > 2 else 600)
        while time.time() < end and foes() and party_up():
            if turn() < 4: tab_strike()
            else: time.sleep(1)
        print('foes standing', len(foes()), 'party up', party_up())
    else:                    # fight [SECONDS]: until no foe stands, the party is down, or SECONDS (default 600)
        end = time.time() + (int(sys.argv[2]) if len(sys.argv) > 2 else 600)
        while time.time() < end and foes() and party_up():
            if turn() < 4: strike()
            else: time.sleep(1)
        print('foes standing', len(foes()), 'party up', party_up())
elif cmd == 'wait':
    end = time.time() + int(sys.argv[2])
    while time.time() < end and turn() >= 4: time.sleep(1)
    print('turn', turn())
elif cmd == 'cast':
    x, y, levels = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    me = turn(); mx, my = figure(me)
    aim = int(sys.argv[5]) if len(sys.argv) > 5 else None   # (cast X Y LEVELS OBJECT: at that object, 0-3 a member)
    foes = sorted((abs(x2 - mx) + abs(y2 - my), i, x2, y2) for i, x2, y2 in objects()
                  if (i == aim if aim is not None else i > 3) and 0 <= x2 < 320 and 0 <= y2 < 200)
    if not foes: sys.exit('no foe on screen')
    d, i, fx, fy = foes[0]
    click(22, 17); time.sleep(2)
    for _ in range(levels): click(197, 171); time.sleep(1.5)
    click(x, y); time.sleep(2); click(fx + 12, fy + 18, "none"); time.sleep(1)
    subprocess.run(['xdotool', 'mousedown', '1']); time.sleep(0.3); subprocess.run(['xdotool', 'mouseup', '1'])
    print('cast by', me, 'at object', i, 'screen', (fx + 12, fy + 18))
