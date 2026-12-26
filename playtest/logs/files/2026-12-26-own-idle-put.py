"""Creatures put on the map for a look, by the game's own script command (25h), two a run of startat.py. From playtest/:
  python3 logs/files/2026-12-26-own-idle-put.py [--rav] AREA OBJECT,COLUMN,ROW ...
AREA is the one the party stands in. The party goes to the square nearest (1, 1) of it that is open, so go back after."""
import struct
import subprocess
import sys

arguments = [word for word in sys.argv[1:] if word != '--rav']
sequel = ['--rav'] if '--rav' in sys.argv else []


def short(value):
    return bytes([0x8F, value])


def command(thing, column, row):
    return b'\x25\x91' + struct.pack('>H', thing) + b''.join(map(short, (1, column, row, 6, 0)))


commands = [command(*map(int, word.split(','))) for word in arguments[1:]]
for first in range(0, len(commands), 2):
    script = b''.join(commands[first:first + 2]).hex()
    done = subprocess.run(['timeout', '60', 'python3', 'startat.py', *sequel, arguments[0], '1', '1', '--run', script],
                          capture_output=True, text=True)
    print((done.stdout.strip() or done.stderr.strip() or 'no answer').splitlines()[-1])
