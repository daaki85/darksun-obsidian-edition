# memtour.py ROUNDS [--rav] [--out FILE] AREA[:COL:ROW]...: a leak check: the party taken round the areas ROUNDS times with
# startat.py, the game's memory read after each arrival, then a table by area, a column a round. In Shattered Lands an
# AREA may be a layout's name (tunnel); a number needs its square. Works in DOSBox and Recompiled, both games.
#
#   sh loadsave.sh pens-after-arena; python3 memtour.py 3 cliff tunnel druid 2:23:94 11:69:7
#   sh ravload.sh ravager-roost; python3 memtour.py 5 --rav 51:113:94 52:70:73 54:34:7 59:111:11 62:91:80
#
# Spare is DOS's memory after the game and the heap's free blocks (heapcheck.py): one that falls every round is a leak.
# Up to 3 KB up and down is usual (what the area before left loaded). A fight or a talk on arrival stops the tour's next
# jumps (the area is named as it happens): leave that area out. Not the sequel's 63 (the volcano erupts and the game ends),
# nor 1, 50, 56, 58, 66 and 67 (a scene, a fight or a talk on arrival). Start the sequel's from ravager-roost:
# in ravager-after-ambush's street no jump steps. A test's jumps are never saved.
import argparse, os, struct, subprocess, sys, time
PT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PT)
from startat import FREE_HEAD, NEXT, RAV, RECORD, SL, attach, window, word  # (puts obsidian-edition on the path)
from dsloader import heapcheck

SLOTS, DRAW = {SL: 0x1F84, RAV: 0x265D}, {SL: 0x1F72, RAV: 0x264E}  # (DS words: picture slots used, the draw list's length)


def free_triggers(g, ds: int, load: int, gm) -> int:
    """The trigger records on the free list."""
    off, seg = struct.unpack('<HH', g.read(ds + gm.triggers, 4))
    n, seen = word(g, (load + gm.heads) * 16 + FREE_HEAD), 0
    while n != 0xFFFF and seen < 200:
        seen += 1
        n = word(g, seg * 16 + off + n * RECORD + NEXT)
    return seen


def sample(gm) -> dict:
    g, _, ds, load = attach(gm)
    m = heapcheck.sample(g.read, load, heapcheck.RAV_HEAP_VARS if gm is RAV else heapcheck.HEAP_VARS)
    if m is None:
        sys.exit("the game's heap can't be read")
    return {'spare': m.dos_free + m.free, 'heap': m.heap, 'pictures': word(g, ds + SLOTS[gm]),
            'draw list': word(g, ds + DRAW[gm]), 'free triggers': free_triggers(g, ds, load, gm)}


def walk(gm) -> None:
    """The leader a few squares on, by the arrow keys."""
    win = window(attach(gm)[1])
    for key in ('Right', 'Right', 'Down', 'Left', 'Left', 'Left'):
        subprocess.run(['xdotool', 'key', '--window', win, key])
        time.sleep(1.2)


def jump(area: str, rav: bool) -> str:
    """startat.py's last line for AREA[:COL:ROW]."""
    run = subprocess.run([sys.executable, os.path.join(PT, 'startat.py'), *area.split(':')] + (['--rav'] if rav else []),
                         capture_output=True, text=True)
    return ([line for line in (run.stdout + run.stderr).splitlines() if line.strip()] or ['nothing said'])[-1]


def main():
    ap = argparse.ArgumentParser(description='The game\'s memory over several rounds of the areas.')
    ap.add_argument('rounds', type=int)
    ap.add_argument('areas', nargs='+', metavar='AREA[:COL:ROW]')
    ap.add_argument('--rav', action='store_true', help='Wake of the Ravager')
    ap.add_argument('--out', metavar='FILE', help='each sample written there too, as it is taken')
    a = ap.parse_args()
    gm = RAV if a.rav else SL
    seen = {area: [] for area in a.areas}
    for n in range(1, a.rounds + 1):
        for area in a.areas:
            said = jump(area, a.rav)
            for _ in range(2):
                if said.startswith('ARRIVED'):
                    break
                walk(gm)  # (the sequel's first step in an area can run no trigger, nor can the next: 2026-12-22)
                said = jump(area, a.rav)
            if said.startswith('ARRIVED'):
                seen[area].append(sample(gm))
                said = str(seen[area][-1])
            print(f'round {n}, {area}: {said}', flush=True)
            if a.out:
                with open(a.out, 'a') as f:
                    print(f'round {n}, {area}: {said}', file=f)
    for what in ('spare', 'heap', 'pictures', 'draw list', 'free triggers'):
        print(f'\n{what}')
        for area, samples in seen.items():
            print(f'  {area:16}', *(f'{s[what]:8}' for s in samples))


if __name__ == '__main__':
    main()
