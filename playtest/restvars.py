# restvars.py [--rav]: the rest pass's bytes in the running helper, after a rest (DSCLOG's, or with --rav DSCLOG2's in
# the running sequel, $WORK/rav.pid): rp_level (each member's casting level in the pass: a priest's level, a ranger's
# level less its start), rp_best (the best cleric or druid level, the free cures' test), and the last cast's level,
# slots left and spell. Read only. Run from playtest/.
import argparse, os, re, struct, subprocess, sys
PT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition')); sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition', 'tests'))
from dsloader.__main__ import connect
from dsloader import dicelog
from test_dsclog_room import build_map
rav = '--rav' in sys.argv
WORK = os.environ.get('PLAYTEST_WORK', '/tmp/playtest')
pid = int(open(os.path.join(WORK, 'rav.pid')).read()) if rav else int(subprocess.run(['pgrep', '-n', '-x', 'dosbox'], capture_output=True, text=True).stdout.split()[0])
g = connect(argparse.Namespace(pid=pid, host_base=None))
labels = build_map('dsclog2.asm' if rav else 'dsclog.asm')[0]['image']
if rav:   # (the sequel's helper: the INT F5h vector's segment)
    base = struct.unpack('<H', g.read(0xF5 * 4 + 2, 2))[0] * 16
else:     # (Shattered Lands': found by its header's signature in low memory)
    low = g.read(0, 0x110000)
    base = next(m.start() - labels['sig'] for m in re.finditer(re.escape(dicelog.HDR_SIG), low) if (m.start() - labels['sig']) % 16 == 0)
rd = lambda name, n=1: g.read(base + labels[name], n)
print('rp_level', list(rd('rp_level', 4)), 'rp_best', rd('rp_best')[0], 'rp_cast_level', rd('rp_cast_level')[0],
      'rp_slot', rd('rp_slot')[0], 'rp_spell', struct.unpack('<H', rd('rp_spell', 2))[0])
