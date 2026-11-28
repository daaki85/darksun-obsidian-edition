# 2026-11-28-ravager-placements.py REGION X0 Y0 X1 Y1 (from the repository root): the stock ETAB placements of a sequel region in a map rectangle, with object, picture (OJFF +0Ch), flags
import sys,struct
sys.path.insert(0,'obsidian-edition')
from dsloader import gff
rg=int(sys.argv[1],16); x0,y0,x1,y1=map(int,sys.argv[2:6])
ob=gff.read_gff(open('/tmp/playtest/rav/OBJEX.GFF','rb').read())
pic={k[1]:struct.unpack_from('<H',v,0x0C)[0] for k,v in ob.items() if k[0]=='OJFF'}
r=gff.read_gff(open('/tmp/playtest/rav/RGN%03X.GFF'%rg,'rb').read())
v=[v for k,v in r.items() if k[0]=='ETAB'][0]
for i in range(0,len(v)-7,8):
  x,y,h,fl,o=struct.unpack_from('<HHBBh',v,i)
  if x0<=x<=x1 and y0<=y<=y1: print('obj',o,'pic',pic.get(o),'at',x,y,'h',h,'fl',hex(fl))
