# killname.py NAME: everyone made on this map whose name holds NAME dies (memory only)
import os,sys,struct
name=sys.argv[1]; sys.argv=sys.argv[:1]
P=os.environ['T']+'/playtest'; sys.path.insert(0,P); __file__=P+'/live.py'; exec(open(__file__).read())
from dsloader import aging
for i in range(game.PARTY_SIZE,40):
    rec=gd.creature(i)
    if len(rec)>=game.CREATURE_SIZE and rec[game.CREATURE_NAME] and struct.unpack_from('<h',rec,0)[0]>0:
        print(i,gd.creature_name(i))
        if name in gd.creature_name(i): aging.kill(gd,i); print('killed')
