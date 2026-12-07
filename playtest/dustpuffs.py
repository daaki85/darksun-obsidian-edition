"""dustpuffs.py [SECONDS] [--sl] [--pid PID]: DUST's live puffs in the running game, each quarter second for SECONDS (5):
the BIOS tick, how many puffs are live and their ages in ticks (a puff lives DUST_LIFE, 18). All 24 live with none older
than about 9 is the ring cut short (before 2026-12-07's PUFF_RAISE: solid pale dashes behind a fast walk). The sequel's
DSCLOG2 (the program's $WORK/dsun.pid when it is there, else $WORK/rav.pid), --sl DSCLOG; FAR_PUFFS from the committed
source's nasm map, the far block's segment from helpervars.py. Read only."""
import argparse, os, struct, subprocess, sys, time
PT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PT); sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition'))
sys.path.insert(0, os.path.join(PT, '..', 'obsidian-edition', 'tests'))
from test_dsclog_room import build_map  # noqa: E402
from hostbase import connect  # noqa: E402
a = argparse.ArgumentParser(); a.add_argument('seconds', nargs='?', type=float, default=5.0)
a.add_argument('--sl', action='store_true'); a.add_argument('--pid', type=int); a = a.parse_args()
WORK = os.environ.get('PLAYTEST_WORK', '/tmp/playtest')
pidf = next(f for f in (os.path.join(WORK, 'dsun.pid'), os.path.join(WORK, 'rav.pid')) if os.path.exists(f))
pid = a.pid or int(open(pidf).read().split()[0])
_, equs = build_map('dsclog.asm' if a.sl else 'dsclog2.asm')
puffs, size = equs['PUFFS'], equs['PUFF_SIZE']
far = int(subprocess.run([sys.executable, 'helpervars.py'] + (['--sl'] if a.sl else []) + ['far_seg'], cwd=PT,
                         capture_output=True, text=True).stdout.split()[-1])
g = connect(pid)
end = time.time() + a.seconds
while time.time() < end:
    now = struct.unpack('<H', g.read(0x46C, 2))[0]
    raw = g.read(far * 16 + equs['FAR_PUFFS'], puffs * size)
    ages = sorted((now - struct.unpack_from('<H', raw, i * size + 4)[0]) & 0xFFFF
                  for i in range(puffs) if raw[i * size + 10])
    print(now, len(ages), ages)
    time.sleep(0.25)
