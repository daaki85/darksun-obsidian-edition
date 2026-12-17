"""Bigby's Clenched Fist. Original pixels in the sequel's palette, one character per pixel."""
import struct

from . import sprites

INK = dict(zip(".123456789abcd", (None, 253, 238, 252, 237, 251, 236, 249, 235, 234, 245, 233, 232, 240)))

FRONT = """
.........8766543......
........654433221.....
......898887765432....
....9ba998987888653...
...9a9879bc942bcb653..
..89848b6dcb52dc9632..
.aca39dc89a742a864195.
bd921bb836753186421ca6
9962187624642185318a63
775218652575214319b842
553115431117bcbbcba631
.321111118cdcba987531.
..116653149a87544321..
....23221134432111....
......11111111........
"""

SIDE = """
.........89bcb........
.......89abdca2ab9....
....669ba98752cdc84...
..9739a9765651a962bc9.
.8759a87544651872cdc82
.64887543225417618a631
.42876418bc8214318752.
.125553adccba9311569b8
..125419a879bcb921bdc6
...11421642158bcb37963
.....11232111479986531
........1111123476521.
...........221123321..
.............11111....
......................
"""

BACK = """
........9cb...........
....aba9ddc52bcb......
...bdc739b942dca52ab8.
...aa8326863198532dc92
..78652687532776219a62
.a95414797534886217642
9db2138a87657885316531
9ca218998879987644531.
.8cb7189899987654431..
..6bcb2189887654321...
...48bc94677554321....
.....244333443221.....
.......765544321......
.......654433221......
........3322111.......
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
