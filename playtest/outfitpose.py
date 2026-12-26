# outfitpose.py OBJECT=FIGURE:OUTFIT:POSE[,...] -- COMMAND [ARGUMENT ...]: runs the Loader's dresser with party members held in one
# picture of a class outfit, to look at a single walking or fighting frame in the running game. OBJECT is the party's object whose
# member shows it (300-312: prototypes and outfitlive.py name them), FIGURE the object it is drawn from, OUTFIT as in
# classoutfits.py ("Fighter/Thief"), POSE W0-W14 (walking) or F0-F13 (fighting). COMMAND is what attaches to the game:
# "dicelog --pid N" (Shattered Lands, started with PT_NO_LOADER=1) or a script of this folder ("ravdice.py 60": the sequel).
# PT_CODE=FOLDER: the pictures built by another checkout's obsidian-edition/ (the build before a change), the rest by this one.
# Memory and the Loader's copy only: never save after; the next start writes the copy afresh. (logs/2026-12-22-outfit-pixels.md)
import json, os, runpy, subprocess, sys
PT = os.path.dirname(os.path.abspath(__file__)); CODE = os.path.join(PT, '..', 'obsidian-edition')
WORK = os.environ.get('PLAYTEST_WORK', '/tmp/playtest')
SL, WOTR = os.environ.get('DS_GAME', os.path.join(WORK, 'inst')), os.environ.get('RAV', os.path.join(WORK, 'rav'))

# (run with the pictures' own checkout as its folder; prints one frame's rows)
BUILD = '''
import json, os, sys
sys.path.insert(0, os.getcwd())
from dsloader import art, gff, ravdress, spritegear, sprites, spriteskin
sl, wotr, wake, figure, role, pose = sys.argv[1:]
combat, frame = pose[0] == 'F', int(pose[1:])
if pose == 'W0':  # (standing toward the viewer has a frame of its own at the end; an earlier checkout's is the first)
    from importlib import util
    if util.find_spec('dsloader.partyweapons'):
        from dsloader.partyweapons import STANDING as frame
if int(wake):
    src = ravdress.Sources.from_files(sl, wotr); pics, colours = src.pics, src.colours
else:
    read = lambda name: gff.read_gff(open(os.path.join(sl, name), 'rb').read())
    spritegear.set_palette(list(art.palette_colours(read('GPLDATA.GFF')[('PAL ', art.PORTRAIT_PALETTE)])))
    pics, colours = sprites.Pictures(read('SEGOBJEX.GFF')), spriteskin.shattered
bank = pics.build(int(figure), combat, {}, (), role=role, only=frame, colours=colours)
print(json.dumps(art.decode_frame(bank, 0)[2]))
'''


def frame(wake, figure, role, pose):
    code = os.environ.get('PT_CODE', CODE)
    out = subprocess.run([sys.executable, '-c', BUILD, SL, WOTR, str(int(wake)), figure, role, pose], cwd=code,
                         stdout=subprocess.PIPE, check=True)
    return json.loads(out.stdout)


def main(args):
    split = args.index('--')
    command = args[split + 1:]
    wake = command[0] != 'dicelog'
    held = {}
    for item in ' '.join(args[:split]).split(','):
        obj, what = item.split('=')
        held[int(obj)] = frame(wake, *what.split(':'))
    sys.path.insert(0, CODE)
    os.chdir(CODE)
    from dsloader import sprites
    build = sprites.Pictures.build

    def posed(self, obj, combat, *a, **k):
        bank = build(self, obj, combat, *a, **k)
        if obj not in held:
            return bank
        out = sprites.encode_frames([held[obj]] * int.from_bytes(bank[4:6], 'little'))
        if len(out) > self.room(obj, combat):
            print('object %d: %d bytes, room for %d: left as it is' % (obj, len(out), self.room(obj, combat)), flush=True)
            return bank
        return out

    sprites.Pictures.build = posed
    print('held:', ' '.join(args[:split]), 'built by', os.environ.get('PT_CODE', 'this checkout'), flush=True)
    if wake:
        sys.argv = [os.path.join(PT, command[0])] + command[1:]
        runpy.run_path(sys.argv[0], run_name='__main__')
    else:
        sys.argv = ['dsloader'] + command
        runpy.run_module('dsloader', run_name='__main__')


if __name__ == '__main__':
    main(sys.argv[1:])
