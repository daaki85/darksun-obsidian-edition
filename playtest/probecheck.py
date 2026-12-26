# probecheck.py: the check kalprobe.py and ravprobe.py make before they write a probe (issue #1234, 2026-12-21).
# A probe's commands are followed by return and exit (15h 31h). A command a byte short reads those two bytes as
# its own last number: a 5Eh move written `5e7ffe 0100 ...` instead of `5e7ffe 0001 ...` moved the party to
# region 256 and swallowed the return, and the game stopped at the Talk. So the probe is read the way the game
# reads it (dsloader.gpl, the same reader for both games' scripts), and it is refused unless the return and
# exit are still two commands of their own at its end.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'obsidian-edition'))
from dsloader import gpl

END = bytes([0x15, 0x31])  # (return, exit)


def problem(code: bytes):
    """None when CODE (the probe with END after it) reads as whole commands ending in return and exit,
    else what is wrong, in words."""
    try:
        ops = gpl.decode(code, b'')
    except Exception as e:  # (a command that runs past the end of the probe)
        return 'the probe does not read as whole commands (%s): check every number is two bytes' % e
    ends = [(op.code, op.at) for op in ops[-2:]]
    if ends != [(END[0], len(code) - 2), (END[1], len(code) - 1)]:
        return ('a command ate the probe\'s return and exit: a number is a byte short (each is two bytes: '
                'the Cliff near Toma is 5e7ffe0001002f00398f00, not 5e7ffe01002f00398f00)')
    return None
