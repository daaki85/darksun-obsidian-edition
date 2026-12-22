# helpervars.py [--sl] NAME...: the words at the named labels of the running helper's segment (DSCLOG2's, in the sequel
# at $WORK/rav.pid; with --sl DSCLOG's, in the newest DOSBox), from the committed source's nasm map (tests/test_dsclog_room's
# build_map), the segment the INT F5h vector's (DSCLOG2) or the header's signature (DSCLOG): counters such as ghost_draws,
# spec_hits, spec_damages, for a look in play without nasm -l by hand. Read only. Run from playtest/.
import argparse, os, struct, subprocess, sys
PT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition')); sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition', 'tests'))
from dsloader.__main__ import connect  # noqa: E402
from dsloader import dicelog  # noqa: E402
from test_dsclog_room import build_map  # noqa: E402
a = argparse.ArgumentParser(); a.add_argument('--sl', action='store_true'); a.add_argument('names', nargs='+'); a = a.parse_args()
WORK = os.environ.get('PLAYTEST_WORK', '/tmp/playtest')
if a.sl:
    pid = int(subprocess.run(['pgrep', '-n', '-x', 'dosbox'], capture_output=True, text=True).stdout.split()[0])
else:
    pid = int(open(os.path.join(WORK, 'rav.pid')).read())
g = connect(argparse.Namespace(pid=pid, host_base=None))
labels = build_map('dsclog.asm' if a.sl else 'dsclog2.asm')[0]['image']
if a.sl:
    import re
    low = g.read(0, 0x110000)
    base = next(m.start() - labels['sig'] for m in re.finditer(re.escape(dicelog.HDR_SIG), low)
                if (m.start() - labels['sig']) % 16 == 0)  # (the segment's start, a paragraph)
else:
    base = struct.unpack('<H', g.read(0xF5 * 4 + 2, 2))[0] * 16
for n in a.names:
    print(n, struct.unpack('<H', g.read(base + labels[n], 2))[0] if n in labels else '(no such label)')
