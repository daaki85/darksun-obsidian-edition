import sys, argparse
sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__file__), '../../../../obsidian-edition'))
from dsloader.__main__ import connect
from dsloader import gpl
pid=int(open('/tmp/playtest/rav.pid').read())
g=connect(argparse.Namespace(pid=pid, host_base=None))
sc,ft=gpl.load_scripts(open('/tmp/playtest/rav/GPLDATA.GFF','rb').read())
g20=sc[('GPL ',20)]; g8=sc[('GPL ',8)]
mem=g.read(0, 0x1000000)
needle=g20[1377:1377+40]
i=mem.find(needle); found=[]
while i!=-1: found.append(i); i=mem.find(needle,i+1)
print('found at',[hex(x) for x in found])
if len(sys.argv)>1:
    code=(g8[0x3D3:0x3EC] if sys.argv[1]=='go' else bytes.fromhex(sys.argv[1]))+bytes([0x15,0x31])
    for a in found: g.write(a, code)
    print('patched')
