# regionmap.py [--rav] [--grid] [--walls] REGION|all OUT: a picture of a whole region straight from the
# game's files, with no game running (mapshot.py needs the party there): the ground, the walls and every
# object the region file places, one map unit a pixel (2048 x 1568, 128 x 98 squares of 16).
# REGION is the region's number in hex as its file name has it (02, 1A; Ravager 001, 03A); with "all",
# OUT is a folder and every region goes in it as RGNxx.png. The game folder is $DS_GAME, else
# $PLAYTEST_WORK/inst (--rav: $PLAYTEST_WORK/rav). --grid draws the squares every 8 with their numbers
# (column, row, as route.py and ravjump.py take them); --walls tints the squares the region's grid
# (GMAP) blocks: red walls (192 and up), yellow things (64-95), blue edges and doorways (1-31).
# Objects are drawn as the region file places them before its scripts run: what a story step adds,
# moves or removes (a fight's foes, a door the script opens) can differ in the game, and an animated
# colour shows its first look.
# The shared renderer is John Glassmyer's MIT-licensed dsun_music region-tool port.
import argparse, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'obsidian-edition'))
from dsloader import regionmap  # noqa: E402
from dsloader.regionmap import Files, render, COLS, ROWS, SQ, W, H, WALL_BITS  # noqa: E402


def decode_frame(chunk, at):
    """Keep the play kit's NumPy interface without requiring NumPy to edit maps."""
    import numpy as np
    frame = regionmap.decode_frame(chunk, at)
    frame.pix = np.asarray(frame.pix)
    frame.mask = np.asarray(frame.mask, dtype=bool)
    return frame


def region_files(game, rav):
    objects = 'OBJEX.GFF' if rav else 'SEGOBJEX.GFF'
    names = {n.upper(): n for n in os.listdir(game)}
    need = [objects, 'GPLDATA.GFF']
    missing = [n for n in need if n not in names]
    if missing:
        sys.exit(f'{game}: no {", ".join(missing)} (--rav for Wake of the Ravager?)')
    regions = sorted(n for n in names if n.startswith('RGN') and n.endswith('.GFF'))
    return names, [os.path.join(game, names[n]) for n in need], regions


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('region')
    ap.add_argument('out')
    ap.add_argument('--rav', action='store_true')
    ap.add_argument('--grid', action='store_true')
    ap.add_argument('--walls', action='store_true')
    a = ap.parse_args()
    work = os.environ.get('PLAYTEST_WORK', '/tmp/playtest')
    game = os.environ.get('DS_GAME') or os.path.join(work, 'rav' if a.rav else 'inst')
    names, others, regions = region_files(game, a.rav)
    if a.region.lower() == 'all':
        os.makedirs(a.out, exist_ok=True)
        todo = [(n, os.path.join(a.out, n[:-4] + '.png')) for n in regions]
    else:
        n = f'RGN{a.region.upper()}.GFF'
        if n not in names:
            sys.exit(f'{game}: no {n} (regions: {" ".join(r[3:-4] for r in regions)})')
        todo = [(n, a.out)]
    for n, out in todo:
        try:
            img = render(Files([os.path.join(game, names[n])] + others), a.walls, a.grid)
        except KeyError as e:
            print(f'{n}: skipped, {e.args[0]}')
            continue
        img.save(out)
        print(n, '->', out, flush=True)


if __name__ == '__main__':
    main()
