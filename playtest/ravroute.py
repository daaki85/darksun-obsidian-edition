# ravroute.py TX TY [PID]: walk Wake of the Ravager's leader to world position TX, TY over any distance: a path found
# from the leader's feet on the game's live walk grid (the far pointer DS:0538h, 128 squares a row, one byte a 16-pixel square: 0 open
# ground, 96 a figure; the region's GMAP as the game has it now), walked in clicks a few squares ahead (RAV_STEP, default
# 6; the pointer must be the walk arrow; with the whole party shown, press 6 first so the leader is the one on the map). Prints each leg; exits 0 on arrival, 1 when stuck. Run from playtest/.
import sys, os, time, struct, argparse, subprocess
from collections import deque
PT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import game
WORK = os.environ.get('PLAYTEST_WORK', '/tmp/playtest'); os.environ.setdefault('DISPLAY', ':55')
a = sys.argv[1:]
tx, ty = int(a[0]), int(a[1])
pid = int(a[2]) if len(a) > 2 else int(open(os.path.join(WORK, 'rav.pid')).read())
g = connect(argparse.Namespace(pid=pid, host_base=None)); ds = game.find_data_segment(g)
def grid():
    off, seg = struct.unpack('<HH', g.read(ds * 16 + 0x538, 4))
    return g.read(seg * 16 + off, 128 * 98)
def leader():
    cx, cy = struct.unpack('<HH', g.read(ds * 16 + 0x1408, 4))
    for i in range(4):
        x, y = struct.unpack_from('<HH', g.read(ds * 16 + 0x67BB + 0x25 * i, 0x25), 0xA)   # (the feet: the top-left square can be a wall)
        if 0 <= x - cx < 330 and 0 <= y - cy < 210:
            return x, y
gm = grid(); W = 128
DOORS = os.environ.get('RAV_DOORS', '1') == '1'   # (squares 1-31 and 128, wall edges and doors, taken as passable; RAV_DOORS=0 not)
free = lambda c, r: 0 <= c < W and 0 <= r < 98 and (gm[r * W + c] in (0, 96) or (DOORS and (0 < gm[r * W + c] < 32 or gm[r * W + c] == 128)))
def bfs(start, goal):
    prev = {start: None}; q = deque([start])
    while q:
        cur = q.popleft()
        if cur == goal: break
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (cur[0] + d[0], cur[1] + d[1])
            if n not in prev and free(*n): prev[n] = cur; q.append(n)
    if goal not in prev: return None
    out = [goal]
    while prev[out[-1]] is not None: out.append(prev[out[-1]])
    return out[::-1]
def cam(): return struct.unpack('<hh', g.read(ds * 16 + 0x1408, 4))
def click(x, y):
    subprocess.run(['python3', os.path.join(PT, 'ravclick.py'), str(x), str(y), 'left', str(pid)], capture_output=True)
STEP = int(os.environ.get('RAV_STEP', '6'))   # (squares along the path a click goes ahead)
last = None; same = 0
for hop in range(80):
    at = leader()
    if at is None:   # (the view off the party: H brings it back)
        subprocess.run(['xdotool', 'key', '--window', subprocess.run(['xdotool', 'search', '--pid', str(pid)], capture_output=True, text=True).stdout.split()[-1], 'h']); time.sleep(1); continue
    if abs(at[0] - tx) <= 24 and abs(at[1] - ty) <= 24: print('ARRIVED', at); sys.exit(0)
    path = bfs((at[0] >> 4, at[1] >> 4), (tx >> 4, ty >> 4))
    if not path: print('NO ROUTE from', at, 'square', gm[(ty >> 4) * W + (tx >> 4)]); sys.exit(1)
    cx, cy = cam()
    n = min(len(path) - 1, max(1, STEP - (same * 2)))
    while n > 1:   # (a click on screen, clear of the edges that scroll and of the top-left icon)
        sx, sy = path[n][0] * 16 + 8 - cx, path[n][1] * 16 + 8 - cy
        if 20 <= sx <= 300 and 20 <= sy <= 185: break
        n -= 1
    sq = path[n]; sx, sy = sq[0] * 16 + 8 - cx, sq[1] * 16 + 8 - cy
    if n == len(path) - 1: sx, sy = tx - cx, ty - cy
    click(sx, sy); time.sleep(1.0)
    for _ in range(20):
        a = leader(); time.sleep(0.4)
        if leader() == a: break
    now = leader()
    same = same + 1 if now == at else 0
    print(f'hop {hop}: click {sx},{sy} (square {sq}, {len(path) - 1} left) -> {now}', flush=True)
    if same > 3: print('STUCK', now); sys.exit(1)
    gm = grid()
print('NOT THERE', leader()); sys.exit(1)
