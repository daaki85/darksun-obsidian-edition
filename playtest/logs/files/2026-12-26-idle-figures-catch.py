"""Grabs the 1920x1080 window on $DISPLAY as a standing figure shows a wanted drawing, once each. From playtest/:
  python3 logs/files/2026-12-26-idle-figures-catch.py [--rav] OUT SECONDS PICTURE:FRAME,FRAME ...
writes OUT-PICTURE-FRAME.png. The window's picture must begin at (5, 28). Nobody moves while a talk is open."""
import os
import struct
import subprocess
import sys
import time

sys.path.insert(0, os.getcwd())
import figfilm  # noqa: E402

GLIDE = .42  # (seconds a drawing must have been shown: by then it no longer slides into place)
words = [word for word in sys.argv[1:] if word != '--rav']
sequel = '--rav' in sys.argv
kind, picture = (figfilm.RAV, 0x19) if sequel else (figfilm.SL, 0x18)
out, seconds = words[0], float(words[1])
wanted = {(int(number), int(frame)) for word in words[2:] for number, frames in [word.split(':')] for frame in frames.split(',')}
game, data = figfilm.attach(kind)[:2]
things = (data if data > 0xFFFF else data * 16) + kind.things


def shown():
    """The pictures and frames on the map now."""
    raw = game.read(things, 320 * kind.size)
    records = (raw[at:at + kind.size] for at in range(0, len(raw), kind.size))
    return {(struct.unpack_from('<H', one, picture)[0], one[kind.frame]) for one in records if one[0] != 0xFF and one[0] & 0x10}


since, end = {}, time.time() + seconds
while wanted and time.time() < end:
    now = shown()
    since = {one: since.get(one, time.time()) for one in wanted & now}
    for one in [one for one, start in since.items() if time.time() - start >= GLIDE]:
        name = '%s-%d-%d.png' % (out, *one)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'x11grab', '-video_size', '1920x1080',
                        '-i', os.environ['DISPLAY'] + '+5,28', '-frames:v', '1', name], check=True)
        if one in shown():
            wanted.discard(one)
            print(name, flush=True)
    time.sleep(.03)
print('not seen:', sorted(wanted) or 'none')
