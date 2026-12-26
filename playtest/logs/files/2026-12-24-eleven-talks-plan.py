"""plan.py WHO DONE OUT: the fewest scenes that show the lines of WHO not yet in the folder DONE ($PLAYTEST_WORK, where play.py keeps
them), written to OUT. $T: the worktree under test."""
import sys,json,os,collections
T=os.environ['T']+'/obsidian-edition'; sys.path.insert(0,T); os.chdir(T)
from tests.test_talk_lists import TALKS,talk_of,Party
from dsloader import areastory
who,done,out=sys.argv[1:4]; key=next(k for k in TALKS if k[1]==who); talk=areastory.numbered(talk_of(*key))
seen=set(json.load(open(f"{done}/done-{who.replace(' ','')}.json"))['lines']); left=set(range(len(talk)))-seen
fast={'Old Watcher':dict(at=[1464,1032],area=22,sq=[95,69],hook=['startat.py',22,92,66,'--run','5e90b1cd00ff006300630000']),'Toma':dict(at=[784,880],area=1,sq=[45,59],offs=[[8,8],[0,8],[16,8],[4,2],[-8,6]]),
 'Shaman':dict(at=[1328,720],area=16),'Kivssan':dict(at=[704,400],area=16,hour=23,sq=[44,28]),'Dirssa':dict(at=[1024,656],area=16),'Daughter':dict(at=[512,656],area=36),'Captain':dict(at=[656,976],area=24),'Giant Chief':dict(at=[1040,528],area=37),
 'Izel':dict(at=[1664,432],area=46,hour=10),'Kurzak':dict(at=[704,720],area=41),'Kalkin':dict(at=[1856,272],area=47)}[who]
num={'cure':4602,'toma-tally':4601,'kalkin-necklace':4635}
extra={'Kivssan':['Night','Met the Druid'],'Kurzak':['Kurzak spared'],'Daughter':['Pens freed']}.get(who,[])
scenes=[]
def paths():
    for f,i,go in TALKS[key]:
        if go and who!='Old Watcher': continue
        f=tuple({*f,*extra}); p=Party(f,i,go); start=p.greeting(talk); p.run(talk[start].get('actions'))
        q=collections.deque([((frozenset(p.flags),frozenset(p.items)),start,(),(start,))]); vis=set()
        while q:
            (fl,it),n,path,ls=q.popleft()
            if ((fl,it),n) in vis: continue
            vis.add(((fl,it),n)); yield len(path),(f,i,go),path,ls
            pp=Party(fl,it,go)
            for r in pp.replies(talk,n):
                q2=Party(fl,it,go); to=q2.answer(talk,n,r)
                if to is not None: q2.run(talk[to].get('actions')); q.append(((frozenset(q2.flags),frozenset(q2.items)),to,path+(r,),ls+(to,)))
P=[x for x in paths() if x[0]<=14]
while left:
    best=max(P,key=lambda x:(len(left&set(x[3]))/(x[0]+6)),default=None)
    if not best or not left&set(best[3]): break
    left-=set(best[3]); (f,i,go),path=best[1],best[2]
    scenes.append(dict(who=who,name=f"{who.replace(' ','').lower()}-x{len(scenes)+1}",flags=sorted(f),items=list(i),give={str(x):num.get(x,x) for x in i},gone=list(go),path=list(path),**fast))
print(who,'scenes',len(scenes),'unreached',[n+1 for n in left]); json.dump(scenes,open(out,'w'))
