# startat.py AREA [COL ROW]: start the party here, for a test: the party moved to any area and square of the running
# game, from any save, in Shattered Lands or Wake of the Ravager (--rav), DOSBox or Recompiled, with no talk to click
# and no script bytes to write by hand. AREA is a region's number (0x16, 22) or a word of an area layout's name or
# file (tunnel, far-sands, cliff, merchants: --list shows them, maps staged for the Grey Isles and Draj too); COL ROW
# the square (16 map pixels each), by default the layout's first arrival square. The game's own move does it (the
# script command 5Eh, as a door's script runs it), so the area loads whole: its map, its people and its scripts.
# Run again for the next area. Quick saves and autosaves are switched off first (settings.json): never save after,
# the story's flags are where the save left them.
#
#   sh loadsave.sh selling-junk-celgor; python3 startat.py tunnel          (the Collapsed Tunnel's way in)
#   python3 startat.py far-sands 29 33 --shot /tmp/playtest/camp.png        (by the salt traders, and a picture)
#   python3 startat.py 0x0B 62 37                                           (Teaquetzl's council hall, a stock area)
#   sh ravload.sh ravager-roost; python3 startat.py --rav 0x3C 39 24        (the sequel's mosaic museum)
#   python3 startat.py --rav 0x3F 63 14 --long 13=14000                     (the Volcano Core, its countdown started:
#                                                                            without it the volcano erupts in seconds)
#   python3 startat.py --rav 0x37 44 44 --run 259101b48f018f2c8f2c8f068f00  (no move: Solurnis, object 436 (1B4h), put
#                                                                            at square (44, 44) of the area the party is in)
#   python3 startat.py 7 78 37 --clear                                      (SL's wilderness, its wandering foes rolled
#                                                                            afresh: without it the last ones stay)
#
# How (logs/2026-12-21-start-here.md): start.sh, start_recomp.sh, start_dosboxx.sh, ravstart.sh and
# ravload_recomp.sh put 64 small scripts of the tool's own (GPL 4000-4063) in the Loader's script copy (--prepare)
# before the game opens it (the game reads a copy's index once). A jump writes the move and an exit (31h) in the
# next unused one, in place (a copy written afresh is empty for a moment, and the game reading it then said BAD GPL
# EXIT), and puts box triggers in memory on the eight squares round the leader that run it (13-byte records at the
# far pointer DS:42CCh, the sequel's DS:40C0h: +0 the place in the script, +2 the script, +4 column, +6 row, +8 width,
# +9 height, +0Ah the mover's kind, +0Bh the next record; taken from the free list, load + 3781h:32Dh, and put at the
# head of the box list, load + 377Eh:09h; the sequel's 3C13h and 3C10h). An arrow key walks the leader a square into
# one (a click on open ground if the key is missed) and the tool waits for the new area. A new script each jump: the
# game keeps scripts it has run and runs one again from memory. If the leader can't step, the triggers stay round it
# till the party leaves the area: anyone's step into one runs the jump.
import argparse, glob, json, os, struct, subprocess, sys, time
PT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
from paths import WORK
from dsloader import game, gff

MOD = os.path.join(PT, '..', 'obsidian-edition')
LAYOUTS = (os.path.join(MOD, 'areas'), os.path.join(MOD, 'grey-isles', 'areas'),
           os.path.join(MOD, 'draj', 'areas'))  # (built; staged, kept out)
OWN, ROOM = tuple(range(4000, 4064)), 1000  # (the tool's own scripts' numbers, far past the game's 217 and the Loader's,
# and their size: one after another, a new one each jump, because the game keeps scripts it has run and runs one again
# from memory, not the file: a jump to an area run before went to the old place, 2026-12-21)
MOVE, CALL, PARTY, ZERO = 0x5E, 0x14, 0x7FFE, bytes([0x8F, 0x00])  # (move; call a script; the party; a small number, 0)
EXIT = bytes([0x31])  # (as a door's script ends: a return, 15h, with no call under it says BAD GPL EXIT)


class Game:
    """Where one game keeps what the tool reads and writes: its script copy, the data segment less the load segment,
    the triggers' far pointer (DS), the trigger lists' heads (a segment from the load segment; the free list's head
    3 paragraphs on, at +32Dh), the region word (DS) and member 0's x, y (DS, 16 a square; the
    next member's STRIDE on)."""
    def __init__(self, name, copy, dgroup, triggers, heads, region, leader, stride):
        self.name, self.copy, self.dgroup, self.triggers = name, copy, dgroup, triggers
        self.heads, self.region, self.leader, self.stride = heads, region, leader, stride


SL = Game('Shattered Lands', 'GPLDATA.GFF', 0x4356, 0x42CC, 0x377E, 0x117C, 0x669D, 32)
RAV = Game('Wake of the Ravager', 'GPLDAT2.GFF', 0x47E0, 0x40C0, 0x3C10, 0x140C, 0x67C5, 0x25)
CAMERA, MAP_PTR = 0x1178, 0x556  # (SL's view's top-left, x and y words; the live walk grid's far pointer, as live.py's)
START, BEGIN = 1, 0x19  # (where a script's run starts: past its first byte, 19h)
SIDES = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1))  # (the squares round the leader: the
# arrow keys' Right, Left, Down, Up first)
BOX_HEAD, FREE_HEAD, NEXT, RECORD = 0x09, 0x30 + 0x32D, 0x0B, 13  # (free: 3 paragraphs on, +32Dh)


def number(v: int) -> bytes:
    """A script's 2-byte number (its first byte under 80h)."""
    assert 0 <= v < 0x8000, v
    return v.to_bytes(2, 'big')


def jump(region: int, col: int, row: int) -> bytes:
    """The move (5Eh: the party to REGION at square (COL, ROW)), then exit."""
    assert 0 <= region < 0x100 and 0 <= col < 128 and 0 <= row < 98, (region, col, row)
    return bytes([MOVE]) + number(PARTY) + number(region) + number(col) + number(row) + ZERO + EXIT


def set_long(place: int, value: int) -> bytes:
    """The scripts' long number PLACE made VALUE (16h), before the move."""
    assert 0 <= place < 0x80, place
    return bytes([0x16]) + number(value) + bytes([0x8A, place])


def leave_wilderness() -> bytes:
    """The call (14h) an SL wilderness map's own exits make first, script 99: the wandering foes cleared."""
    return bytes([CALL]) + number(1) + number(99)


def layouts():
    """[(name, area, arrivals, file, built, game)] for every area layout of the mod (built: the Loader makes it;
    game: sl, or the sequel's wotr)."""
    out = []
    for folder in LAYOUTS:
        for path in sorted(glob.glob(os.path.join(folder, '*', '*.json'))):
            d = json.load(open(path))
            if 'area' in d:
                out.append((d.get('name', ''), d['area'], d.get('arrivals') or [], path, folder == LAYOUTS[0],
                            d.get('game', 'sl')))
    return out


def target(area: str, col, row, sequel: bool):
    """(region, col, row, what) for AREA: a number (hex with 0x), or a word of the name or file of one of the game's
    layouts (SEQUEL: Wake of the Ravager's)."""
    try:
        region = int(area, 0)
        if col is None:
            sys.exit('a region number needs COL ROW')
        return region, col, row, f'area {region:#x}'
    except ValueError:
        pass
    want = area.lower().replace('-', ' ')
    found = [l for l in layouts() if (l[5] != 'sl') == sequel
             and (want in l[0].lower() or want in os.path.basename(l[3]).lower().replace('-', ' '))]
    built = [l for l in found if l[4]]
    if len(found) > 1 and len(built) == 1 and all(l[1] == built[0][1] for l in found):
        found = built  # the shipped layout wins over its staged copy (a next act's work on the same area)
    if len(found) != 1:
        sys.exit(f'{area}: {len(found)} layouts match (--list shows them)')
    name, region, arrivals, path, built, _ = found[0]
    if not built:
        print(f'note: {name} is staged ({os.path.relpath(path, MOD)}): the Loader builds it only for a test that puts it in')
    if col is None:
        if not arrivals:
            sys.exit(f'{name} has no arrival square: give COL ROW')
        col, row = arrivals[0]
    return region, col, row, f'{name} (area {region:#x})'


def add_script(gm: Game) -> bool:
    """The tool's own scripts (GPL OWN: 19h, exit and room for a jump) put in the Loader's script copy, as start.sh
    and ravstart.sh do once the copy is made: the game reads the copy's index once, at its start, so a script added
    later isn't found. False if they are there already, with all their room."""
    path = os.path.join(MOD, 'dos', gm.copy)
    if not os.path.exists(path):
        return False
    data = open(path, 'rb').read()
    chunks = gff.read_gff(data)
    blank = bytes([BEGIN]) + EXIT + bytes(ROOM - 2)
    if all(len(chunks.get(('GPL ', n), b'')) >= len(blank) for n in OWN):     # (an older copy's had room for 32 bytes)
        return False
    for n in OWN:
        chunks[('GPL ', n)] = blank
    gff.write_atomic(path, gff.write_gff(data, chunks))
    open(turn_file(gm), 'w').write(str(len(OWN) - 1))
    return True


def turn_file(gm: Game) -> str:
    return os.path.join(WORK, f'startat-{gm.copy}.turn')


def next_script(gm: Game) -> int:
    """The next of the tool's scripts (one the game has not run since its start, till they have all been used)."""
    try:
        last = int(open(turn_file(gm)).read())
    except (OSError, ValueError):
        last = 1
    n = OWN[(last + 1) % len(OWN)]
    open(turn_file(gm), 'w').write(str(OWN.index(n)))
    return n


def write_jump(gm: Game, script: int, code: bytes) -> None:
    """CODE in the tool's SCRIPT in the Loader's script copy, in place (the game reads scripts from the file as it
    runs, and a copy written afresh is empty for a moment: BAD GPL EXIT twice, 2026-12-21)."""
    path = os.path.join(MOD, 'dos', gm.copy)
    places = gff.index_places(open(path, 'rb').read(), 'GPL ')
    if script not in places:
        sys.exit(f'no GPL {script} in {path}: start the game again with the kit (start.sh, ravstart.sh...)')
    _, at, size = places[script]
    assert len(code) <= size - START, 'the jump is longer than the script'
    with open(path, 'r+b') as f:
        f.seek(at + START)
        f.write(code)


def attach(gm: Game):
    """(memory, DS address, load segment) of the running game: the sequel's DOSBox by $WORK/rav.pid, else the
    test's program by $WORK/dsun.pid (DOSBox, or Recompiled from start_recomp.sh / ravload_recomp.sh)."""
    from hostbase import connect as hb_connect
    pids = [os.path.join(WORK, 'rav.pid')] if gm is RAV else []
    for f in pids + [os.path.join(WORK, 'dsun.pid')]:
        if os.path.exists(f):
            pid = int(open(f).read().split()[0])
            if os.path.exists(f'/proc/{pid}'):
                g = hb_connect(pid)
                ds = game.find_data_segment(g)
                return g, pid, ds * 16, ds - gm.dgroup
    sys.exit('no running game ($WORK/dsun.pid, rav.pid)')


def word(g, at):
    return struct.unpack('<H', g.read(at, 2))[0]


def put_box(g, ds, load, gm: Game, script: int, col: int, row: int) -> int:
    """A box trigger on the square (COL, ROW) that runs SCRIPT: a record taken from the free list, put at the head of
    the box list. Returns the record's number. (Squares beside the leader, not under it: a step inside one box runs
    nothing, and anyone who walks into a box runs it, a passer-by too.)"""
    off, seg = struct.unpack('<HH', g.read(ds + gm.triggers, 4))
    records = seg * 16 + off
    free_at = (load + gm.heads) * 16 + FREE_HEAD
    head_at = (load + gm.heads) * 16 + BOX_HEAD
    n = word(g, free_at)
    if n == 0xFFFF:
        sys.exit('no free trigger record')
    g.write(free_at, struct.pack('<H', word(g, records + n * RECORD + NEXT)))
    g.write(records + n * RECORD, struct.pack('<hhhhBBBH', START, script, col, row, 1, 1, 0,
                                              word(g, head_at)))
    g.write(head_at, struct.pack('<H', n))
    return n


def take_boxes(g, ds, load, gm: Game) -> int:
    """The tool's boxes of an earlier jump that nobody stepped into, taken off the box list and back on the free list
    (they stay till the party leaves the area: a step from one into another runs nothing, and eight a try use up the
    free records). Returns how many."""
    off, seg = struct.unpack('<HH', g.read(ds + gm.triggers, 4))
    records = seg * 16 + off
    free_at = (load + gm.heads) * 16 + FREE_HEAD
    link = (load + gm.heads) * 16 + BOX_HEAD  # (where the number of the record looked at stands)
    taken = 0
    for _ in range(1000):
        n = word(g, link)
        if n == 0xFFFF:
            break
        at = records + n * RECORD
        if word(g, at + 2) not in OWN:
            link = at + NEXT
            continue
        g.write(link, g.read(at + NEXT, 2))
        g.write(at + NEXT, g.read(free_at, 2))
        g.write(free_at, struct.pack('<H', n))
        taken += 1
    return taken


def main():
    ap = argparse.ArgumentParser(description='Start the party in another area of the running game, for a test.')
    ap.add_argument('area', nargs='?')
    ap.add_argument('col', nargs='?', type=int)
    ap.add_argument('row', nargs='?', type=int)
    ap.add_argument('--rav', action='store_true', help='Wake of the Ravager')
    ap.add_argument('--list', action='store_true', help="the layouts' areas and arrival squares")
    ap.add_argument('--prepare', action='store_true', help="the tool's scripts put in the script copy (the start scripts')")
    ap.add_argument('--shot', metavar='PNG', help='a picture of the game window once there')
    ap.add_argument('--long', metavar='N=V', help="the scripts' long number N made V first (the sequel's volcano: 13=14000)")
    ap.add_argument('--clear', action='store_true', help="SL's wandering foes cleared first, as a map's own exit does")
    ap.add_argument('--run', metavar='HEX', help="these script commands run in place of the move (someone put on the map: "
                    "25h, object, count, column, row, side and all)")
    ap.add_argument('--no-step', action='store_true', help="the triggers put only: the step is the tester's")
    a = ap.parse_args()
    if a.list or not (a.area or a.prepare):
        for name, region, arrivals, path, built, kind in layouts():
            print(f"{kind:4} {region:#04x} {name:20} arrivals {arrivals}  {'' if built else '(staged) '}"
                  f"{os.path.relpath(path, MOD)}")
        return
    gm = RAV if a.rav else SL
    if a.prepare:
        print(f'GPL {OWN[0]}-{OWN[-1]} put in {gm.copy}' if add_script(gm) else f'GPL {OWN[0]}-{OWN[-1]} already in {gm.copy}')
        return
    region, col_to, row_to, what = target(a.area, a.col, a.row, a.rav)
    if a.clear and gm is not SL:
        sys.exit('--clear is for Shattered Lands (the sequel has no script 99 of wandering foes)')
    script = next_script(gm)
    write_jump(gm, script, (set_long(*map(int, a.long.split('='))) if a.long else b'')
               + (leave_wilderness() if a.clear else b'')
               + (bytes.fromhex(a.run) + EXIT if a.run else jump(region, col_to, row_to)))
    print(f'{gm.name}: GPL {script} moves the party to {what}, square ({col_to}, {row_to})')
    g, pid, ds, load = attach(gm)
    quiet_saves()
    # (only the leader's own step sets a box off, and the leader can be any member: the word at the free list's
    #  segment, +369h, logs/2026-12-23-test-from-here-first-step.md)
    gm.leader += gm.stride * min(word(g, (load + gm.heads + 3) * 16 + 0x369), 3)
    x, y = struct.unpack('<HH', g.read(ds + gm.leader, 4))
    before = word(g, ds + gm.region)
    col, row = x // 16, y // 16
    take_boxes(g, ds, load, gm)
    for dc, dr in SIDES:
        put_box(g, ds, load, gm, script, col + dc, row + dr)
    print(f'box triggers round the leader at ({col}, {row}) in area {before:#x}')
    if a.no_step:
        return
    moved = lambda: word(g, ds + gm.region) != before or struct.unpack('<HH', g.read(ds + gm.leader, 4)) != (x, y)
    win = window(pid)  # (the arrow keys walk the leader a square a press, the walk arrow up: in both games)
    for key in ('Right', 'Left', 'Down', 'Up'):
        subprocess.run(['xdotool', 'key', '--window', win, key])
        if wait(moved, 3):
            break
    else:
        if gm is not SL:
            sys.exit(f'the leader at ({col}, {row}) did not step: walk a square off yourself (the triggers are round it)')
        step_by_click(g, ds, col, row, moved)  # (DOSBox can miss a key till the window has had a click)
    here = lambda: struct.unpack('<HH', g.read(ds + gm.leader, 4))
    wait(lambda: word(g, ds + gm.region) == region and max(here()) < 0xFFF0, 30)  # (the area's load: 65535 till placed)
    time.sleep(2)
    now, (lx, ly) = word(g, ds + gm.region), here()
    if now != region:
        sys.exit(f'NOT MOVED: still area {now:#x}, leader ({lx}, {ly}) (a fight, a talk or the look pointer up?)')
    print(f'ARRIVED in area {now:#x}: leader at ({lx}, {ly}), square ({lx // 16}, {ly // 16})'
          + ('' if (lx // 16, ly // 16) == (col_to, row_to) else ' (the game put the party on the nearest open square)'))
    if a.shot:  # (the sequel shows the area's picture a moment first, and the hourglass stays a few seconds)
        time.sleep(5)
        subprocess.run(['import', '-window', window(pid), a.shot], check=True)
        print('picture:', a.shot)


def wait(test, seconds: float) -> bool:
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if test():
            return True
        time.sleep(0.25)
    return test()


def step_by_click(g, ds, col: int, row: int, moved) -> None:
    """SL's leader walked by a click on an open square (the live walk grid's 0: a click on a person is a talk; the
    party's others stand round the leader) beside it, or two squares off, whose way passes one beside, with
    click.py, which moves the game's own pointer; the next square tried while the leader hasn't moved in 3 s."""
    off, seg = struct.unpack('<HH', g.read(ds + MAP_PTR, 4))  # (128 x 98, a byte a square)
    grid = g.read(seg * 16 + off, 128 * 98)
    for dc, dr in SIDES + tuple((2 * c, 2 * r) for c, r in SIDES):
        c, r = col + dc, row + dr
        cx, cy = struct.unpack('<hh', g.read(ds + CAMERA, 4))
        sx, sy = c * 16 + 8 - cx, r * 16 + 8 - cy
        if not (0 <= c < 128 and 0 <= r < 98) or grid[r * 128 + c] or not (8 <= sx <= 312 and 28 <= sy <= 112):
            continue
        subprocess.run([sys.executable, os.path.join(PT, 'click.py'), str(sx), str(sy)], capture_output=True)
        if wait(moved, 3):
            return
    sys.exit(f'the leader at ({col}, {row}) did not step: walk a square off yourself (the triggers are round it)')


def quiet_saves():
    """No quick saves or autosaves from here (rule 8: a game moved by a test is never saved): the Loader's settings
    switched off; the dice log follows the file within a second."""
    sys.path.insert(0, MOD)
    from dsloader import launch
    s = launch.load_settings()
    if s.get('autosave') is not False or s.get('quick_save') is not False:
        s.update(autosave=False, quick_save=False)
        launch.save_settings(s)
        print('quick saves and autosaves switched off in settings.json')
        time.sleep(1.5)


def window(pid: int) -> str:
    """The game's X window (DOSBox's, or Recompiled's named one)."""
    out = subprocess.run(['xdotool', 'search', '--pid', str(pid), '--name', 'Recompiled'], capture_output=True,
                         text=True).stdout.split() or \
        subprocess.run(['xdotool', 'search', '--pid', str(pid)], capture_output=True, text=True).stdout.split()
    if not out:
        sys.exit(f'no window for {pid}')
    return out[-1]


if __name__ == '__main__':
    main()
