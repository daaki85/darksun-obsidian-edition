# slmsgwatch.py: Shattered Lands' message box timed: polls its countdown, DS:4938h (10,000 passes of the box's
# event loop, set as it opens, 0 as it closes; ADDR another DS word), and prints each start and end with how long it
# lasted, for SECS (default 600). Run it in the background, then bring the box up (2026-11-29: about 0.05 s).
import os,sys,time,struct
sys.argv=[sys.argv[0]]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'live.py')).read())
addr=ds*16+int(os.environ.get('ADDR','4938'),16)
prev=None;t0=None
end=time.time()+float(os.environ.get('SECS','600'))
while time.time()<end:
    v=struct.unpack('<H',g.read(addr,2))[0]
    on=v!=0
    if on!=prev:
        now=time.time()
        print(f"{now:.3f} {'UP' if on else 'DOWN'} v={v}"+(f" lasted {now-t0:.3f}s" if (not on and t0) else ''),flush=True)
        t0=now if on else None
        prev=on
    time.sleep(0.003)
