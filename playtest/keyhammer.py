# keyhammer.py PIDFILE N: X and Z pressed with no pause between, 20 keys N times, in either game ($WORK/dsun.pid,
# $WORK/rav.pid), and whether the map's main loop still runs (the helper's count of its passes). The stock keyboard
# interrupt stops for good at 1000-2000 cycles ("keys_once"): slow DOSBox with Ctrl+F11, one step a press.
import sys, os, argparse, subprocess, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import freeze
pid = int(open(sys.argv[1]).read()); n = int(sys.argv[2])
g = connect(argparse.Namespace(pid=pid, host_base=None)); hdr = freeze.find_header(g.read(0, 0x110000))
W = subprocess.run(['xdotool', 'search', '--all', '--pid', str(pid)], capture_output=True, text=True).stdout.split()[-1]
watch = lambda seconds: freeze._watch(g.read, hdr, seconds)
print('before', watch(.5))
for i in range(n):
    subprocess.run(['xdotool', 'key', '--delay', '0', '--window', W] + ['x', 'z'] * 10)
    if i % 10 == 9 and not watch(.5)['main']:
        time.sleep(1.5)
        if not watch(1)['main']:
            print('STOPPED after', (i + 1) * 20, 'keys')
            break
else:
    print('goes on after', n * 20, 'keys', watch(.5))
