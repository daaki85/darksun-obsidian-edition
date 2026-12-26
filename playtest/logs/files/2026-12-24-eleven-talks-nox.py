# (the party's experience to 1, so that no level-up window covers a talk; memory only)
import os,sys,struct
P=os.environ['T']+'/playtest'; sys.path.insert(0,P); __file__=P+'/live.py'; exec(open(__file__).read())
from dsloader import aging as A
for i in range(4):
    try: g.write(A.sheet_address(gd,i),struct.pack('<I',1))
    except Exception as e: print(i,e)
