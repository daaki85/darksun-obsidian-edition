# volbytes.py [--sequel] [ROSTER.GFF ...]: the games' volume bytes. With no file, the running game's:
# Shattered Lands' music volume, sound effect volume (0-127) and music bar's top (DS:232Eh, 232Fh, 2330h)
# and its sound and music switches (the words at DS:11A8h, 11AAh); with --sequel Wake of the Ravager's
# (DS:26B4h-26B6h, the MESSAGE DELAY word at DS:26B7h, the switches' bytes at DS:1435h, 1436h; the
# DOSBox of $WORK/rav.pid). With files, each roster's PREF 100 as the game saved it (CHARSAVE.GFF: +2 the
# music, +3 the effects, +4 the bar's top), which is what a load takes and what the Loader's start sets
# (dsloader/sfxvolume.py). logs/2026-12-14-music-volume-notch.md.
import os
import struct
import sys

PT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PT)
sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
args = sys.argv[1:]
sequel = '--sequel' in args
files = [a for a in args if a != '--sequel']
on = lambda flag: 'on' if flag else 'off'
if files:
    from dsloader import gff
    for path in files:
        pref = gff.read_gff(open(path, 'rb').read()).get(('PREF', 100))
        if pref is None or len(pref) < 5:
            print(path, 'no PREF 100 long enough')
        else:
            print('%s: %s -> music %d, effects %d, bar\'s top %d' % (path, pref.hex(' '), pref[2], pref[3], pref[4]))
elif sequel:
    import argparse
    from dsloader.__main__ import connect
    from dsloader import game
    work = os.environ.get('PLAYTEST_WORK', '/tmp/playtest')
    g = connect(argparse.Namespace(pid=int(open(os.path.join(work, 'rav.pid')).read()), host_base=None))
    ds = game.find_data_segment(g)
    b = g.read(ds * 16 + 0x26B4, 5)
    sound, music = g.read(ds * 16 + 0x1435, 2)
    print('music byte %d, effects %d, top %d, message delay %d (sound %s, music %s)'
          % (b[0], b[1], b[2], struct.unpack('<H', b[3:5])[0], on(sound), on(music)))
else:
    exec(open(os.path.join(PT, 'live.py')).read())
    b = g.read(ds * 16 + 0x232E, 3)
    sound, music = struct.unpack('<HH', g.read(ds * 16 + 0x11A8, 4))
    print('music %d, effects %d, bar\'s top %d (sound %s, music %s)' % (b[0], b[1], b[2], on(sound), on(music)))
