"""Turns every figure that stands on the map away, to the side or to the front, to see its movements from there (people of a test
map all face the front). From playtest/:  python3 logs/files/2026-12-26-varied-idle-turn.py [--rav] away|east|toward
For people who stand as our own do (isles.motion). The game's own person or creature takes a wrong stance: look at ours alone."""
import os
import struct
import sys

sys.path.insert(0, os.getcwd())
import figfilm  # noqa: E402
from dsloader import idle, isles  # noqa: E402

MOST, SHOWN, RUNNING, CONTINUES = 0x140, 0x10, 0x01, 0x08  # (the map's things; a thing's flags)
sequel = '--rav' in sys.argv
kind = figfilm.RAV if sequel else figfilm.SL
game, data = figfilm.attach(kind)[:2]
slot = {'away': idle.AWAY, 'east': idle.EAST, 'toward': idle.TOWARD}[sys.argv[-1]]
step = struct.unpack_from('<36H', isles.motion('shaman', sequel))[slot]
turned = 0
for n in range(4, MOST):  # (after the party)
    at = data + kind.things + n * kind.size
    thing = game.read(at, kind.size)
    if thing[0] != 0xFF and thing[0] & SHOWN:
        game.write(at + kind.frame + 6, bytes([step]))
        game.write(at, bytes([thing[0] & ~CONTINUES | RUNNING]))
        turned += 1
print(turned, 'turned to step', step)
