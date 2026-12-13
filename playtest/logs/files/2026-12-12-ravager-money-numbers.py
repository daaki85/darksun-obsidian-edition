"""The sequel's money and live numbers (2E8h:343h/347h/34Bh/357h), region, clock and creation flag, read only.
Run from playtest/ with the sequel running ($PLAYTEST_WORK/rav.pid)."""
import sys, os, argparse, struct, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "obsidian-edition"))
from dsloader.__main__ import connect
from dsloader import game, ravlog
g = connect(argparse.Namespace(pid=int(open(os.path.join(os.environ.get("PLAYTEST_WORK", "/tmp/playtest"), "rav.pid")).read()), host_base=None))
log = ravlog.RavDiceLog(g); log.attach(); gd = log.game
seg = (gd.load_seg + game.MONEY_SEG) * 16
for off in (0x343, 0x347, 0x34B, 0x357):
    raw = g.read(seg + off, 4); print(hex(off), raw.hex())
off, sg = struct.unpack('<HH', g.read(seg + 0x347, 4)); nums = sg*16+off
print('numbers', [struct.unpack('<H', g.read(nums+2*i,2))[0] for i in range(0,200) if struct.unpack('<H', g.read(nums+2*i,2))[0]][:30])
ravlog.restore_layout()
ravlog.apply_layout()
print('region', hex(struct.unpack('<H', g.read(gd.ds*16 + game.REGION, 2))[0]), 'clock', gd.game_time(), 'creating', gd.creating())
ravlog.restore_layout()
