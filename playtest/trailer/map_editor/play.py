"""play.py: steps in the running game at 1920x1080 (six screen pixels to a map unit).
  walk COL ROW | click COL ROW [button] | at | pick X Y"""
import os, sys, struct, subprocess, time
HERE = '/home/user/darksun-obsidian-edition/playtest'; sys.path.insert(0, HERE); argv = sys.argv[:]
__file__ = HERE+'/live.py'; sys.argv = ['live.py']; exec(open(HERE+'/live.py').read()); sys.argv = argv
def pos(): return gd.party_position()
PID = int(open('/tmp/playtest/dsun.pid').read().split()[0])
BASE = int(next(l for l in open(f'/proc/{PID}/maps') if 'cmake/dsun' in l).split('-')[0], 16)
MEM = open(f'/proc/{PID}/mem', 'rb', 0)
SYM = {l.split()[2]: int(l.split()[0], 16) for l in subprocess.run(['nm', '/home/user/darksun-recompiled/build/cmake/dsun'], capture_output=True, text=True).stdout.splitlines() if 'world_' in l and len(l.split())==3}
def cam():
    out = []
    for n in ('world_left', 'world_top'): MEM.seek(BASE+SYM[n]); out.append(struct.unpack('<i', MEM.read(4))[0])
    return out
def mouse(x, y, button=1):
    """glide there and click"""
    x0, y0 = map(int, [l.split('=')[1] for l in subprocess.run(['xdotool','getmouselocation','--shell'],capture_output=True,text=True).stdout.split('\n')[:2]])
    x, y = x+5, y+28; cmd = ['xdotool']
    for i in range(1, 19):
        u = i/18; u = u*u*(3-2*u); cmd += ['mousemove', str(int(x0+(x-x0)*u)), str(int(y0+(y-y0)*u)), 'sleep', '0.016']
    cmd += ['sleep','0.12'] + (['mousedown',str(button),'sleep','0.15','mouseup',str(button)] if button else []); subprocess.run(cmd)
def spot(col, row):
    cx, cy = cam(); return int((col*16+8-cx)*3), int((row*16+8-cy)*3)
def walk(col, row, wait=14):
    for t in range(5):
        x, y = spot(col, row)
        mouse(min(1800, max(120, x)), min(1000, max(120, y))); time.sleep(.7); end = time.time()+wait
        while time.time() < end:
            a = pos(); time.sleep(.45)
            if pos() == a: break
        px, py = pos(); print('at', px/16, py/16, 'camera', cam(), flush=True)
        if abs(px-col*16-8) < 26 and abs(py-row*16-8) < 26: return
if __name__ == '__main__':
    a = sys.argv[2:]; f = sys.argv[1]
    if f == 'walk': walk(float(a[0]), float(a[1]))
    if f == 'click': mouse(*spot(float(a[0]), float(a[1])), *(map(int, a[2:])))
    if f == 'pick': mouse(*map(int, a))
    if f == 'at': px, py = pos(); print(px/16, py/16, cam(), struct.unpack('<hh', g.read(ds*16+CAMERA, 4)))
