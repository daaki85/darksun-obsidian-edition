"""soundsides.py WAV LOG: is each sound on Dark Sun Recompiled heard from its side of the picture?
WAV: the program's --wav, its music silenced (RESEARCH-PICTURES.md, Sounds). LOG: its log, started with DS_SOUND_STATS=1.
Prints, for each place once, how much louder the right ear should be (dB) and is. A game's sound cuts the last one off
some 50 ms after it is asked for, so a line can show the sound before it: compare it with the line above."""
import math
import re
import sys

import numpy as np

R=49716
a=np.fromfile(sys.argv[1],dtype='<i2')[22:];a=a[:len(a)//2*2].reshape(-1,2).astype(float)
txt=open(sys.argv[2],errors='replace').read()
ev=[tuple(int(v) for v in m.groups()) for m in re.finditer(r"\[sound\] (\d+) at (-?\d+),(-?\d+) ring=(\d) t=(\d+), the picture's middle (-?\d+),(-?\d+), (\d+) wide",txt)]
n=R//100;k=len(a)//n;b=a[:k*n].reshape(k,n,2);e=np.sqrt((b**2).mean(1));loud=e.max(1)>20
def want(x,y,cx,cy,w):
    if x<0:return 0
    s=max(-1,min(1,(x-cx)/(w/2)));t=(s*.85+1)*math.pi/4;return 20*math.log10(math.sin(t)/math.cos(t))
W=np.array([want(v[1],v[2],*v[5:8]) for v in ev]);t=np.array([v[4]/1e6 for v in ev])
db=20*np.log10((e[:,1]+1)/(e[:,0]+1))
best=min((np.median(np.abs(db[i]-W)[loud[i]])+10*(~loud[i]).mean(),o) for o in np.arange(-8,8,.01) for i in [np.clip(((t+o)*100).astype(int)+4,0,k-1)])
i=np.clip(((t+best[1])*100).astype(int)+4,0,k-1)
print('fit (median dB off)',best,'sounds',len(ev),'steps with a difference',float((np.abs(db)>.5).mean()))
seen=set()
for v,w,j in zip(ev,W,i):
    key=(v[1],v[5])
    if key in seen:continue
    seen.add(key);print(v[:4],'middle',v[5:8],'wants %.1f'%w,'has %.1f'%db[j],'level %.0f'%e[j].max())
