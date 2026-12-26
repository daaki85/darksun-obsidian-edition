# closescreen.py [rav]: press Escape while a screen, window or menu is up, and never on the bare map, where it opens the
# game menu (since 2026-12-25). Read from the game's own word (quicksave.SCREEN_IS: 1 the map, 2 something over it), so a
# script can call it whether or not its last key opened anything. A talk is one too, but
# no talk takes Escape in either game (not in its key table, 7DDB0h): click a reply or press its number.
# rav: Wake of the Ravager ($WORK/rav.pid). Prints what it did; exit 1 if something is still up after four presses.
import os, sys, struct, subprocess, time, argparse
PT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, PT)
if sys.argv[1:] == ['rav']:
    from paths import REPO, WORK
    sys.path.insert(0, os.path.join(REPO, 'obsidian-edition'))
    from dsloader.__main__ import connect
    from dsloader import game, ravlog, quicksave
    pid = int(open(os.path.join(WORK, 'rav.pid')).read().split()[0])
    g = connect(argparse.Namespace(pid=pid, host_base=None)); ds = game.find_data_segment(g)
    SCREEN = ravlog.RAV_TARGETING[quicksave]['SCREEN_IS']
else:
    exec(open(os.path.join(PT, 'live.py')).read())
    from dsloader import quicksave
    pid, SCREEN = _pid(), quicksave.SCREEN_IS
os.environ.setdefault('DISPLAY', os.environ.get('PT_DISPLAY', ':55'))


def up():
    return struct.unpack('<H', g.read(ds * 16 + SCREEN, 2))[0] == quicksave.WINDOW_UP


presses = 0
while up() and presses < 4:
    windows = subprocess.run(['xdotool', 'search', '--pid', str(pid)], capture_output=True, text=True).stdout.split()
    subprocess.run(['xdotool', 'key', '--window', windows[-1], 'Escape'], check=True)
    presses += 1
    time.sleep(1.5)
print(f'Escape pressed {presses} times' if presses else 'nothing up: no Escape', '(something is still up)' if up() else '')
sys.exit(up())
