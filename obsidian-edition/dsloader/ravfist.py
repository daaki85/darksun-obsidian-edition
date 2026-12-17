"""Bigby's Clenched Fist. Original pixels in the sequel's palette, one character per pixel."""
import struct

from . import sprites

INK = dict(zip(".123456789abcd", (None, 253, 238, 252, 237, 251, 236, 249, 235, 234, 245, 233, 232, 240)))

FRONT = """
......................
..........99886.......
........99988765......
......9baaa999876.....
....9ba99bc967bc96....
...9a879bdcb42dcb64...
..bca49dcab953ba8539..
.dc934cc84875298632cb.
.ab724a963685276429b7.
.8872387524531126bc94.
..652156217bcddcba85..
...324422bdcba98753...
.....554269986542.....
........233432........
......................
"""

SIDE = """
......................
..........9bcb........
........9abdc94bb9....
......9bba9842cdc82...
....a8ba998752ba63cb..
...978a9876871983cdc8.
..875998676452672ab74.
..6789863bcb931237862.
...57975bdccba8424bcb.
....45629a99bcb93cdc8.
......32486469bcb9a74.
........3453258aaa73..
...........32245764...
..............233.....
......................
"""

BACK = """
......................
.........bcb..........
.....bb9ddca4bca......
....cdc49bb62dcb4aba..
...9bb836a952aa73cdc8.
...896379a97498639b84.
..b97269aa9879a827973.
.dc8289ba999aa986685..
.9cb28aa9abaa998766...
..8cc28aabaa998875....
...7bcb3899988764.....
.....59967987653......
.......98887653.......
........76543.........
......................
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
    "...5.443433334344.5...",
    "5.443332222222233344.5",
    "..5.54434333343445.5..",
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
