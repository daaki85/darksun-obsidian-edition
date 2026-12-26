# ovr.py OLDHEX NEWHEX: every copy of OLDHEX in the running Wake's guest memory (up to 16 MB) made NEWHEX
import sys,os,struct,argparse
PT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'); sys.path.insert(0,PT+'/../obsidian-edition')
from dsloader.__main__ import connect
g=connect(argparse.Namespace(pid=int(open(os.path.join(os.environ.get('PLAYTEST_WORK','/tmp/playtest'),'rav.pid')).read()),host_base=None))
a,b=(bytes.fromhex(x) for x in sys.argv[1:3]); assert len(a)==len(b)
at=0; n=0
while at<0x1000000:
    try: d=g.read(at,0x110000 if at+0x110000<=0x1000000 else 0x1000000-at)
    except Exception as e: print('stop',hex(at),e); break
    i=-1
    while (i:=d.find(a,i+1))>=0: g.write(at+i,b); n+=1; print(hex(at+i),g.read(at+i,len(b)).hex())
    at+=0x100000
print(n)
