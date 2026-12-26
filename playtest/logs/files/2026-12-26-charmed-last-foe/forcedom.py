# forcedom.py POWER: (in a play's playtest/) the judge's every power is POWER (0-33), its scores 25, the members' saves can't be made
import sys,os,struct
args=sys.argv[1:]; sys.argv=sys.argv[:1]
exec(open(os.path.join(os.getcwd(),'live.py')).read())
data=open(os.path.join(WORK,'inst','DSUN.EXE'),'rb').read()
header=struct.unpack_from('<H',data,8)[0]*16
seg=struct.unpack_from('<H',data,0x46770+0x2f0)[0]; row=data[header+16*seg+28:][:90]
mem=g.read(0,0xA0000); at=mem.find(row[:30])
if at<0: at=mem.find(row[:20])
print('table at',hex(at))
n=int(args[0]); old=g.read(at+40,10); g.write(at+40,bytes([n]*4+[255]*6)); print(list(old),'->',list(g.read(at+40,10)))
cr=game.far_pointer(g,ds,game.CREATURES_PTR); sh=game.far_pointer(g,ds,game.SHEETS_PTR)
for m in range(4):
    g.write(sh+m*game.SHEET_SIZE+game.SHEET_SAVES,bytes([30]*5))
for c in range(4,40):
    if gd.creature_name(c)=='Meorty':
        g.write(cr+c*game.CREATURE_SIZE+0x24,bytes([25])); g.write(cr+c*game.CREATURE_SIZE+0x26,bytes([25])); print('judge',c)
