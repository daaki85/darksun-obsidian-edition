"""pace.py NAME...: each filmed chapter's captions, how long they stay and the letters a second they ask for."""
import json,sys
src=open('/tmp/film/tools/compose.py').read(); exec(src[src.index('def timeline'):src.index('def zoomed')])
T=0
for n in sys.argv[1:]:
    m=json.load(open(f'/tmp/film/raw/{n}.json')); m.sort(key=lambda x:x[1]); segs,to=timeline(m); tot=to(segs[-1][1]); T+=tot; s=[(to(x[1]),x[2]) for x in m if x[0]=='say']
    print('##',n,round(tot,1))
    for i,(t,x) in enumerate(s):
        d=(s[i+1][0] if i+1<len(s) else tot)-t; f=' <<fast' if len(x)/d>14 else ' <<slow' if d>10 else ''
        print(f'{t:6.1f} {d:5.1f}s {len(x)/d:4.1f} {x[:70]}{f}')
print('total',round(T))
