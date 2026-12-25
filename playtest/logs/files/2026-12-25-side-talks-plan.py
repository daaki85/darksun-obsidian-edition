"""2026-12-25-side-talks-plan.py [LAYOUT ...]: the fewest walks that bring up every new line and new road of the side people's talks, for
2026-12-25-side-talks-play.py. Run in obsidian-edition/. $T: the tree under test, $OLD: the commit before the change, $OUT: the scenes' file.
A scene still wants the hour, the squares to land on and the calls in passing (`bark`) added (2026-12-25-side-talks.md)."""
import sys,json,os,collections,subprocess
sys.path.insert(0,os.getcwd())
from tests.test_talk_side_people import TALKS
from tests.test_talk_lists import talk_of,Party
from dsloader import areastory
import tests.test_talk_lists as T
AREA={'draj-market.json':46,'draj-villa.json':47,'draj-pyramid.json':48,'draj-pens.json':41,'merchants-isle.json':36,'tsalaxa-outpost.json':24,'tribe-village.json':16,'druids-isle.json':25,'giants-isle.json':37}
ONLY=sys.argv[1:]
LAY={}
import glob
for f in glob.glob('areas/sl/*.json'):
    for k,v in (json.load(open(f)).get('flags') or {}).items(): LAY.setdefault(k,v)
def base(file,name,group):
    d=json.loads(subprocess.check_output(['git','show',os.environ['OLD']+':obsidian-edition/areas/sl/'+file],cwd=os.environ['T']))
    if isinstance(group,int): return areastory.numbered(d['actors'][group].get('talk',[]))
    for a in d['actors']:
        s={**a.get('sheet',{}),**(a['at'][2].get('stats',{}) if isinstance(a['at'][-1],dict) else {})}
        if s.get('name')==name and group in (None,a.get('group')): return areastory.numbered(a.get('talk',[]))
def actor(file,name,group):
    if isinstance(group,int): return json.load(open('areas/sl/'+file))['actors'][group]
    for a in json.load(open('areas/sl/'+file))['actors']:
        s={**a.get('sheet',{}),**(a['at'][2].get('stats',{}) if isinstance(a['at'][-1],dict) else {})}
        if s.get('name')==name and group in (None,a.get('group')) and 'talk' in a: return a
def edges(talk): return {(l.get('text'),a['text'].strip(),(talk[a['next']-1] if isinstance(a['next'],int) else next(m for m in talk if m.get('id')==a['next'])).get('text') if 'next' in a else None) for l in talk for a in l.get('answers',[])}
scenes=[]; tot=0
for key,states in TALKS.items():
    if ONLY and not key[0].startswith(tuple(ONLY)): continue
    a=actor(*key); talk=areastory.numbered(talk_of(*key)); b=base(*key)
    P=[]
    for f,i,g in states:
        p=Party(f,i,g); s=p.greeting(talk); p.run(talk[s].get('actions'))
        q=collections.deque([((frozenset(p.flags),frozenset(p.items)),s,(),frozenset([('L',s)]))]); vis=set()
        while q:
            (fl,it),n,path,cov=q.popleft()
            if ((fl,it),n) in vis or len(path)>10: continue
            vis.add(((fl,it),n)); P.append(((f,i,g),path,cov))
            for r in Party(fl,it,g).replies(talk,n):
                q2=Party(fl,it,g); to=q2.answer(talk,n,r)
                if to is None: continue
                q2.run(talk[to].get('actions')); q.append(((frozenset(q2.flags),frozenset(q2.items)),to,path+(r,),cov|{('L',to),('E',n,r,to)}))
    oldl={l.get('text') for l in b}; olde=edges(b)
    want=set()
    for _,_,cov in P:
        for c in cov:
            if c[0]=='L' and talk[c[1]].get('text') not in oldl: want.add(c)
            if c[0]=='E' and (talk[c[1]].get('text'),c[2],talk[c[3]].get('text')) not in olde: want.add(c)
    n0=len(want); tot+=n0; k=0
    def walk(state,want):
        f,i,g=state; p=Party(f,i,g); n=p.greeting(talk); p.run(talk[n].get('actions')); at=(frozenset(p.flags),frozenset(p.items)),n
        path=(); got={('L',n)}&want
        while len(path)<14:
            q=collections.deque([(at,(),frozenset())]); vis={at}; hit=None
            while q and not hit:
                ((fl,it),n),pp,cov=q.popleft()
                if len(pp)>8: continue
                for r in Party(fl,it,g).replies(talk,n):
                    q2=Party(fl,it,g); to=q2.answer(talk,n,r)
                    if to is None: continue
                    q2.run(talk[to].get('actions')); nx=((frozenset(q2.flags),frozenset(q2.items)),to); c=cov|{('L',to),('E',n,r,to)}
                    if c&(want-got): hit=(nx,pp+(r,),c); break
                    if nx not in vis: vis.add(nx); q.append((nx,pp+(r,),c))
            if not hit: break
            at=hit[0]; path+=hit[1]; got|=hit[2]&want
        return path,got
    while want:
        best=max(((st,*walk(st,want)) for st in states),key=lambda x:len(x[2])/(len(x[1])+12))
        if not best[2]: break
        want-=best[2]; k+=1; (f,i,g),path=best[0],best[1]
        scenes.append(dict(key=list(key),who=key[1]+(f' {key[2]}' if key[2] else ''),name=f"{key[1].replace(' ','')}{str(key[2] or '')[:4].strip()}-{k}",flags=list(f),items=list(i),gone=list(g),path=list(path),at=a['at'][:2],area=AREA[key[0]]))
    print(key,'left',len(want),'new',n0,'scenes',k)
print(tot,len(scenes)); json.dump(scenes,open(os.environ['OUT'],'w'),indent=0)
print({f for s in scenes for f in s['flags'] if f not in LAY}, {str(i) for s in scenes for i in s['items']})
