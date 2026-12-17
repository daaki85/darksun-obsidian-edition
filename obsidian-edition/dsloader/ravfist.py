"""Bigby's Clenched Fist. Original pixels in the sequel's palette, one character per pixel."""
import struct

from . import sprites

INK = dict(zip(".123456789abcd", (None, 253, 238, 252, 237, 251, 236, 249, 235, 234, 245, 233, 232, 240)))

FRONT = """
........78988765......
.......8ba9988765.....
......9cbba9988765....
....89bbab998898765...
...9bb998aa878987654..
..9ca8789ba769ab7654..
.8ba7798aba769cb86554.
9cb869cb9876599865785.
ab864aba64643565468a75
7864357643543243369974
565324543243223589a863
454213432122579ab98642
.32211221148ab9865431.
..111112223576432211..
......1111111111......
"""

SIDE = """
............89a8......
.........89abbb8788...
......89abbaa9889ba7..
....9bcba9998879ca764.
..8bcbba9887778aa7587.
.8aba99877657898759b86
.79887665545776548aa65
.676568997543443367546
..5548acba864323245798
...4389a99ba85211249a6
....2456579ab975413764
.....123456789ab863542
.......11223456886321.
..........1112233211..
.............11111....
"""

BACK = """
......8998.899........
..8989bcc89cba8788....
.9bca8aba79aa879ba6...
.8aa76898768866998654.
.687659a87887658755775
.575569a87997769744864
.46558b978a97688634753
.35469a879a87687534642
..448aa89aa7688642353.
..469ba9aa8788753232..
...589aa99887765321...
....57899887665421....
.....4678876554321....
......34565544321.....
.......122333321......
"""

# The Sword shares frame 3 between the side swing and the south wind-up.
# Move the hand within the frame so its shadow stays under the foot point.
POSES = (
    (FRONT, 0, 0), (BACK, 0, 0), (SIDE, 0, 0), (SIDE, 0, 0),
    (FRONT, 0, 1), (FRONT, 0, 0), (BACK, 0, 0), (BACK, 0, -1),
    (BACK, 0, -1), (SIDE, 1, 0), (SIDE, 0, 0),
)

# A dithered edge lets the paving show through the ground shadow.
SHADOW = (
    "...5.433222222334.5...",
    ".5.4432211111122344.5.",
    ".....5.44444444.5.....",
)

# The OJFF and every SCMD command use the same foot point, including the north strike.
ANCHOR = (13, 20)


def figure(script: bytes):
    """Keep the Sword's frame order, timing and flips, with the fist on its own square."""
    frames = []
    for i, (pose, dx, dy) in enumerate(POSES):
        rows = [[None] * (2 * ANCHOR[0]) for _ in range(ANCHOR[1])]
        for y, line in enumerate(SHADOW, 17):
            rows[y][2:24] = [INK[c] for c in line]
        for y, line in enumerate(pose.split(), 1 + dy):
            for x, c in enumerate(line, 2 + dx):
                if c != ".":
                    rows[y][x] = INK[c]
        # White cores and blue rays in opposite corners, outside the fingers.
        for x, y in ((1, 2 + i % 2), (24, 17 - i % 2)):
            rows[y][x] = 240
            rows[y - 1][x] = rows[y][x - 1] = 28
            rows[y + 1][x] = rows[y][x + 1] = 129
        if i == 10:
            rows = [row[::-1] for row in rows]
        frames.append(rows)
    commands = bytearray(script)
    # SCMD starts with 36 action offsets followed by eight-byte commands.
    for at in range(72, len(script), 8):
        frame, = struct.unpack_from("<H", script, at)
        if frame >= len(frames):
            return None
        commands[at + 5:at + 7] = bytes(ANCHOR)
    return sprites.encode_frames(frames), bytes(commands)
