"""insave.py SAVE PICTURE,PICTURE... [--rav]: the figures drawn with those pictures in a saved game (SAVE, a .SAV): their
script, the step they are on and the frame they show."""
import struct
import sys

data = open(sys.argv[1], "rb").read()
wanted = {int(n) for n in sys.argv[2].split(",")}
SIZE, FRAME, SCRIPT, PICTURE = (37, 0x12, 0x16, 0x19) if "--rav" in sys.argv else (32, 0x11, 0x15, 0x18)


def picture(at):
    return struct.unpack_from("<H", data, at + PICTURE)[0]


# (where the things begin: the place from which the most of them, a thing's size apart, have a wanted picture)
first = max(range(SIZE), key=lambda start: sum(picture(at) in wanted for at in range(start, len(data) - SIZE, SIZE)))
for at in range(first, len(data) - SIZE, SIZE):
    if picture(at) in wanted:
        script, step = struct.unpack_from("<hB", data, at + SCRIPT)
        print(f"{at:#x} flags {data[at]:02x} script {script} step {step} frame {data[at + FRAME]} picture {picture(at)}")
