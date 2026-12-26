"""draj-race-class-play.py SCENES.json: the side talks' player (2026-12-25-side-talks-play.py) with a race and a class for the leader
("race Elf", "class Thief" among a scene's flags): plays scenes and checks every screen against the layout. $T: the worktree under test, $PLAYTEST_WORK, $SHOTS: a folder for pictures; the two helpers
and use.png (the USE screen at 320x200) beside it. Memory edits only: never save after it (2026-12-25-side-talks.md)."""
import sys,os,json,re,subprocess,time,copy
HERE=os.path.dirname(os.path.abspath(__file__)); T=os.environ['T']; W=os.environ['PLAYTEST_WORK']; SH=os.environ['SHOTS']; LOG=W+'/dice.txt'; PT=T+'/playtest'
sys.path.insert(0,T+'/obsidian-edition'); os.chdir(T+'/obsidian-edition')
from tests.test_talk_lists import TALKS,talk_of,Party
from dsloader import areastory
LAY={}
import glob
for f in glob.glob('areas/sl/*.json'):
    d=json.load(open(f)); 
    if 'flags' in d and d['flags']:
        for k,v in d['flags'].items():
            if isinstance(v,dict): LAY.setdefault(k,(v['number'],v['bit']))
            else: LAY.setdefault(k,(v,None))
for n in range(4): LAY[f'letter {n+1}']=(239,n)
LAY['fact 218']=('f218',None); LAY['fact 551']=('f551',None)
DRAJ={k for f in glob.glob('areas/sl/draj-*.json') for k in (json.load(open(f)).get('flags') or {})}
KEY={k[1]:k for k in TALKS}
OUT=open(W+'/play.log','a')
def say(*a):
    s=' '.join(map(str,a)); print(s,flush=True); OUT.write(s+'\n'); OUT.flush()
def run(*a,t=60,sh=False):
    try: return subprocess.run(([ 'sh'] if sh else [sys.executable])+list(map(str,a)),cwd=PT,capture_output=True,text=True,timeout=t).stdout
    except subprocess.TimeoutExpired: return 'TIMEOUT'
def lines(): return open(LOG,errors='replace').read().split('\n')
def click(x,y): run('click.py',x,y,t=9)
def shot(n): 
    run('click.py',10,104,'none',t=9); run('shot.sh',f'{SH}/{n}.png',sh=True,t=12)
def menu():
    rows=[]
    for l in reversed(lines()):
        if re.match(r'^(Blur|Look|Message|\w+ ends?) ?',l) and not rows: continue
        m=re.match(r'^ +\d+\. ?(.*)$',l)
        if m: rows.insert(0,m.group(1).strip())
        elif rows: return rows
        elif l.strip(): return []
    return rows
def setflags(flags,known,extra):
    flags=[f for f in flags if not f.startswith(('race ','class ','check ','skill '))]
    words={}
    for n,b in {LAY[k] for k in known if k in LAY}:
        words.setdefault(n,0)
    for f in flags:
        n,b=LAY[f]; words[n]=words.get(n,0)|(1 if b is None else 1<<b)
    for n in (218,551): words.pop(f'f{n}',None)
    run('gameflags.py',*[f'{n}={int(f"fact {n}" in flags)}' for n in (218,551)])
    words.update({int(k):v for k,v in extra.items()})
    run('gameflags.py',*[f'n{n}={v-65536 if v>32767 else v}' for n,v in words.items()])
def pack(items):
    txt=run('dropcell.py',0); mine={}
    for m in re.finditer(r'RDFF (-?\d+) cell (\d+)',txt): mine.setdefault(int(m[1]),[]).append(m[2])
    have=[c for r,cs in mine.items() if r>=4600 and r<4700 or 30058<=r<=30063 or r==1601 for c in cs]
    for _ in range(3):
        if have: run('dropcell.py',0,*have)
        have=[m[2] for m in re.finditer(r'RDFF (-?\d+) cell (\d+)',run('dropcell.py',0)) if 4600<=int(m[1])<4700 or 30058<=int(m[1])<=30063 or int(m[1])==1601]
        if not have: break
    else: say('  STILL IN THE PACK',have)
    txt=run('dropcell.py',0); full=[c for c in re.findall(r'cell (\d+)',txt) if 14<=int(c)<=25]
    if len(full)>8: run('dropcell.py',0,*full[8:])
    for i in items: say('  give',run('giveobj.py',0,i).strip()[-80:])
RACES={'Human':1,'Dwarf':2,'Elf':3,'Half-elf':4,'Half-giant':5,'Halfling':6,'Mul':7,'Thri-kreen':8}
def person(flags,cha):
    from dsloader import game
    race=next((game_race(f[5:]) for f in flags if f.startswith('race ')),game_race('Human'))
    cls=[f[6:] for f in flags if f.startswith('class ')]; mask=0
    for c in cls:
        n=next(i for i,l in game.CREATION_CLASS_NAMES.items() if l==c); mask|=(2 if n==1 else 1<<(n+2))
    run('sheetedit.py',0,f'flags={mask or 64}'); 
    run('sheetbyte.py',0,0x18,race); say('  ',run('sheetscore.py',0,f'cha={cha}')[-130:].strip())
def game_race(name):
    from dsloader import game
    return next(i for i,l in game.RACE_NAMES.items() if l.casefold()==name.casefold())
def flagsof(talk):
    s=set()
    def w(o):
        if isinstance(o,dict):
            for k,v in o.items():
                if k in('if','unless'):
                    for t in v if isinstance(v,list) else [v]:
                        if isinstance(t,str): s.add(t)
                if k in('set','clear') and isinstance(v,str): s.add(v)
                w(v)
        elif isinstance(o,list): [w(x) for x in o]
    w(talk); return s
def lips(pic):
    from PIL import Image
    p=Image.open(pic).convert('RGB').resize((320,200),0)
    for y in range(5,150):
        r=0
        for x in range(320):
            a,g,b=p.getpixel((x,y)); r=r+1 if a>190 and g>90 and b<110 else 0
            if r==60: return x-55,y+56
def use(pic):
    from PIL import Image,ImageChops,ImageStat
    a=Image.open(pic).convert('RGB').resize((320,200),0).crop((40,8,140,30)); b=Image.open(HERE+'/use.png').crop((40,8,140,30))
    return sum(ImageStat.Stat(ImageChops.difference(a,b)).mean)<20
def use(pic): return False
def esc():
    run('closescreen.py',t=20); time.sleep(.5); return
def esc_():
    W2=subprocess.run('xdotool search --class dosbox | head -1',shell=True,capture_output=True,text=True).stdout.strip(); subprocess.run(['xdotool','key','--window',W2,'Escape'],timeout=8); time.sleep(1.5)
def shut(): esc()
norm=lambda s: re.sub(r'\W+','',s).lower()
def reach(sc,n0):
    bark=[norm(b) for b in sc.get('bark',[])]; talking=lambda: any(l.startswith('[') and not any(b in norm(l) for b in bark) for l in lines()[n0:])
    x,y=sc['at']; col,row=sc.get('sq',((x+48)//16,(y+48)//16))
    for _ in range(3):
        shut(); o=run('startat.py',sc['area'],col,row,*sc.get('opt',[]),t=60)
        if 'ARRIVED' in o: break
        if talking(): return True
        time.sleep(1)
    else: say('  NOT ARRIVED',o[-200:]); 
    time.sleep(2.5)
    if talking(): return True
    if sc.get('killname'):
        run(HERE+'/2026-12-24-eleven-talks-killname.py',sc['killname']); time.sleep(2)
    if bark: [ (click(152,98),time.sleep(.8)) for _ in range(2) ]
    if sc.get('hook'): run(*sc['hook'])
    for off in sc.get('offs',[(8,-10),(0,-14),(8,4),(14,-4),(-6,-8),(4,8),(4,-22)]):
        run('pointer.py','walk',60,150); run('pointer.py','look',60,150)
        m=re.search(r'camera \((-?\d+), (-?\d+)\)',run('state.py')); cx,cy=int(m[1]),int(m[2])
        click(x+off[0]-cx,y+off[1]-cy); time.sleep(1); pic=W+'/look.png'; run('shot.sh',pic,sh=True)
        if talking(): return True
        l=lips(pic)
        if not l: esc()
        if l:
            click(*l); time.sleep(1.5)
            if talking(): return True
            click(20,157); click(*l); time.sleep(1.5)
            if talking(): return True
            if lips(pic): click(l[0]+46,l[1])   # shut the box
    run('shot.sh',SH+'/miss-'+sc['name']+'.png',sh=True); return False
def text_since(n): return ' '.join(l.strip() for l in lines()[n:] if l.strip())
def key2(talk,i,r): return (r,str(sorted({str(a.get('next')) for a in talk[i]['answers'] if a['text'].strip()==r})))
norm_=lambda s: re.sub(r'\W+','',s).lower()
def reload_():
    say('  (the save loaded again)'); subprocess.run('timeout 150 sh loadsave.sh pens-after-arena; python3 gameflags.py 138=1 264=0',shell=True,cwd=PT,capture_output=True)
def play(sc,done):
    if 'fight_on 0' not in run("state.py"): reload_()
    key=tuple(sc['key']) if 'key' in sc else KEY[sc['who']]
    talk=areastory.numbered(next(a['talk'] for a in json.load(open('areas/sl/'+key[0]))['actors'] if sc['find'] in json.dumps(a.get('talk',''))) if 'find' in sc else talk_of(*key)); known=(flagsof(talk)|DRAJ|set(json.load(open('areas/sl/'+key[0])).get('flags') or {}))-{'Pens key'}
    for k,v in (json.load(open('areas/sl/'+key[0])).get('flags') or {}).items():
        LAY[k]=(v['number'],v['bit']) if isinstance(v,dict) else (v,None)
    say('##',sc['name'],sc['who'],sc.get('flags',[]),sc.get('items',[]))
    setflags(sc.get('flags',[]),known|set(sc.get('clear',[]))|{'Shaman called','Daughter called','Captain called','Chief called'},sc.get('words',{})); pack([sc['give'][i] for i in sc.get('give',{})])
    if 'hour' in sc: run('gameclock.py',sc['hour'])
    run('breakitem.py','money=9000'); shut(); rows=menu()
    for _ in range(4):
        if not rows: break
        click(30,157+8*min(len(rows)-1,4)); time.sleep(1.2); rows=menu()
    click(20,157); run('pointer.py','walk',60,150); run(HERE+'/2026-12-24-eleven-talks-nox.py')
    person(sc.get('flags',[]),sc.get('cha',10))
    H=Party.holds
    if sc.get('cleric'):
        say(run('sheetedit.py',0,'flags|=2')[-120:],run('sheetscore.py',0,'wis=20')[-160:])
        Party.holds=lambda self,t: t.get('class')=='Cleric' if isinstance(t,dict) and 'class' in t else (True if isinstance(t,dict) and 'check' in t else H(self,t))
    if sc['area'] in (16,22,24,36,25,37,41,46,47,48) and 'stay' not in sc:   # (a fresh visit: the map's people are rolled again)
        for _ in range(3):
            if 'ARRIVED' in run('startat.py',1,45,59,t=60): break
        time.sleep(2); setflags(sc.get('flags',[]),known|set(sc.get('clear',[]))|{'Shaman called','Daughter called','Captain called','Chief called'},sc.get('words',{}))
        if 'hour' in sc: run('gameclock.py',sc['hour'])
    n=len(lines())-1
    if not reach(sc,n): say('  MISS'); return False
    p=Party(sc.get('flags',[]),set(sc.get('items',[])),sc.get('gone',[])); i=p.greeting(talk); k=0; last=[]
    while True:
        line=talk[i]; time.sleep(.5)
        if 'text' not in line:
            time.sleep(2); shot(f"{sc['name']}-{k+1:02}-shop"); done['lines'].add(i); say('   shop opened, see the picture'); esc(); break
        got=text_since(n); ok=norm(line['text']) in norm(got)
        for _ in range(5):
            if ok: break
            click(152,98); time.sleep(1); got=text_since(n); ok=norm(line['text']) in norm(got)
        k+=1
        if ok: done['lines'].add(i)
        else:
            say('  BAD',i+1,line['text'][:90],'|| GOT',got[-300:]); shot(f"{sc['name']}-{k:02}-bad"); break
        shot(f"{sc['name']}-{k:02}")
        say('  ',k,'OK ' if ok else 'BAD', i+1, line['text'][:90], '' if ok else '|| GOT '+got[-260:])
        p.run(line.get('actions')); want=p.replies(talk,i)
        if 'answers' not in line:
            n=len(lines())-1; [ (click(152,98),time.sleep(.8)) for _ in range(3) ]; rest=text_since(n)
            for m in [a['message'] for a in line.get('actions',[]) if 'message' in a]:
                say('     ', 'OK ' if norm(m) in norm(got+rest) else 'BAD','narration',m[:80])
            shot(f"{sc['name']}-{k:02}-after"); break
        have=menu()
        for _ in range(8):
            if have==want: break
            time.sleep(.5); have=menu()
        if have!=want: say('     BAD MENU have',have,'want',want)
        left=[r for r in want if key2(talk,i,r) not in done['replies'] and not r.endswith('Goodbye.')]
        left.sort(key=lambda r:(any(x in r for x in sc.get('late',[])), r in ("Let's talk about something else.",)))
        if 'path' in sc: left=[sc['path'][k-1]] if k<=len(sc['path']) else []
        elif not left:   # a reply that leads on to somewhere with something left
            def fresh(r,depth,pp,at):
                q=copy.deepcopy(pp); a=next(a for a in talk[at]['answers'] if a['text'].strip()==r and q.shows(a)); to=q.answer(talk,at,r)
                if to is None: return False
                q.run(talk[to].get('actions')); rs=q.replies(talk,to)
                if to not in done['lines'] or any(key2(talk,to,x) not in done['replies'] and not x.endswith('Goodbye.') for x in rs): return True
                return depth>0 and any(fresh(x,depth-1,q,to) for x in rs)
            left=[r for r in want if fresh(r,2,p,i)]
        if k>=sc.get('max',30): left=[]
        pickr=(left or [r for r in want if r.endswith('Goodbye.')])[0]; done['replies'].add(key2(talk,i,pickr))
        rows=have if pickr in have else want; row=rows.index(pickr); n=len(lines())-1
        if row>4: [ (click(312,188),time.sleep(.35)) for _ in range(row-4) ]; row_s=4 if len(rows)-1==row or True else row
        first=int(run('-c',"import sys;sys.argv=['x'];import os;__file__=os.getcwd()+'/x';exec(open('live.py').read());print(struct.unpack('<H',g.read(ds*16+0x1F0B,2))[0])").strip() or 0) if len(rows)>5 else 0
        click(30,157+8*(row-first)); to=p.answer(talk,i,pickr); say('      >',pickr,f'(row {row+1} of {len(rows)})')
        for _ in range(12):
            time.sleep(.3)
            if len(lines())>n+3: break
        time.sleep(.5)
        if to is None: break
        i=to
    run('pointer.py','walk',60,150)
    return True
if __name__=='__main__':
    D={}
    for sc in json.load(open(sys.argv[1])):
        if sys.argv[2:] and sc['name'] not in sys.argv[2:]: continue
        f=W+f"/done-{sc['who'].replace(' ','')}.json"
        d=json.load(open(f)) if os.path.exists(f) else {'lines':[],'replies':[]}
        d={'lines':set(d['lines']),'replies':{tuple(x) for x in d['replies']}}
        play(sc,d); time.sleep(3); shot(sc['name']+'-end'); say('  THEN',run('state.py').strip()[:120],'|| LOG',' / '.join(l.strip() for l in lines()[-14:] if l.strip())[-420:]); json.dump({'lines':sorted(d['lines']),'replies':sorted(d['replies'])},open(f,'w'))
        if 'find' in sc: continue
        key=sc.get('key') or KEY[sc['who']]; talk=talk_of(*key); say('  seen',len(d['lines']),'of',len(talk),'left',[j+1 for j in range(len(talk)) if j not in d['lines']])

