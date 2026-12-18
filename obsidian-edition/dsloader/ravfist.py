"""Bigby's Clenched Fist. Original pixels in the sequel's palette, one character per pixel."""
import struct

from . import sprites

INK = dict(zip(".123456789abcd", (None, 253, 238, 252, 237, 251, 236, 249, 235, 234, 245, 233, 232, 240)))

FRONT = """
......................
.............9bb......
.........9bc8ddca.....
.....9bc6ddc3aba6.....
....9dca3bb938a85.ab..
..bc8ab829a8389748dc9.
.9dc37982897278637ba86
.8a9358727862665279864
.687236521442123248764
..5641221134567889874.
...45667788999998753..
....356778889987653...
......457778876542....
........65443321......
......................
"""

SIDE = """
...........bc9........
.........9accdb.......
........9cb97bc899....
.......8aba74ab98cb...
......69aa9825ba8cd9..
......58998111129ba7..
.....6789972589a964...
....5678a982123347ab9.
...6667899823899abcd8.
..874567789412345564..
.786445678735899abc9..
.5863345676236678875..
..4522345664212232....
.....1234543589ab9....
.......2332124556.....
"""

BACK = """
......................
........9bc9..........
....9bcaadcba9bca.....
...9cdc998a979cbc89b8.
...8ab978898778987ba96
.8a5798769a98788879985
.9935aa878ab8799876874
.87249ba879a9889876863
..6389ba98899888877763
...358aa9889988777664.
....3689988898877653..
......5778888776643...
........5677766543....
.........45444332.....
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
    ".......5.5..5.5.......",
    "....5.5443333445.5....",
    "..5.44333222233344.5..",
    "...5.544333333445.5...",
    "......5.455554.5......",
)

# The OJFF and every SCMD command use the same foot point, including the north strike.
ANCHOR = (13, 20)


def figure(script: bytes):
    """Keep the Sword's frame order, timing and flips, with the fist on its own square."""
    frames = []
    for i, (pose, dx, dy) in enumerate(POSES):
        rows = [[None] * (2 * ANCHOR[0]) for _ in range(ANCHOR[1])]
        for y, line in enumerate(SHADOW, len(rows) - len(SHADOW)):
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
