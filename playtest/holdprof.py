# holdprof.py PID SECONDS: the dice log run here in place of start.sh's (kill that one first, by its pid), each time it
# holds the game still for its item writes (the item gate) timed, with its reads then by where they came from and any
# file opened meanwhile; for a pause the game shows after T, S or another item move (logs/2026-12-07-loot-sell-pause.md).
import os, sys, time, argparse, traceback
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'obsidian-edition'))
from dsloader import ravlog, itemgate, launch
from dsloader.__main__ import connect
pid = int(sys.argv[1]); secs = float(sys.argv[2])
guest = connect(argparse.Namespace(pid=pid, host_base=None))
log = ravlog.make(guest)
log.use_settings(launch.load_settings(), picked_known=True)
log.answer_stats_in_background()
print(log.attach(), flush=True)
state = {'t': None, 'reads': 0}
orig_p, orig_r = itemgate._pause, itemgate._resume
def p(proc):
    state['t'] = time.perf_counter(); state['reads'] = 0
    state['where'] = ''.join(traceback.format_stack(limit=8)[-6:-1])
    return orig_p(proc)
def r(proc):
    if state['t'] is not None:
        for k, v in sites.most_common(12): print('   %5d %s' % (v, k))
        sites.clear()
        print('HELD %.1f ms, %d reads, from\n%s' % ((time.perf_counter() - state['t']) * 1e3, state['reads'], state['where']), flush=True)
    state['t'] = None
    return orig_r(proc)
itemgate._pause, itemgate._resume = p, r
orig_read = guest.proc.read
import collections, os
sites = collections.Counter()
def cr(a, n):
    if state['t'] is not None:
        state['reads'] += 1
        fr = [f for f in traceback.extract_stack(limit=12)[:-1] if os.path.basename(f.filename) not in ('guestmem.py', 'process.py', 'holdprof.py')]
        sites[' < '.join('%s:%d' % (os.path.basename(f.filename), f.lineno) for f in fr[-3:][::-1])] += 1
    return orig_read(a, n)
guest.proc.read = cr
def hook(ev, args):
    if state['t'] is not None and ev in ('open', 'os.listdir', 'os.scandir', 'subprocess.Popen'):
        print('  WHILE HELD', ev, args[0] if args else '', flush=True)
sys.addaudithook(hook)
end = time.monotonic() + secs
while time.monotonic() < end:
    for line in log.lines(): print('LINE', line, flush=True)
    time.sleep(0.02)
log.detach()
