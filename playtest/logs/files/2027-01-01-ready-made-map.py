# 2027-01-01-ready-made-map.py GAME COL ROW: a throwaway map with each ready-made kind of the area editor on it, made by pressing the
# window's buttons. Run it from obsidian-edition/ with DISPLAY, DSUN_SL and DSUN_WOTR set: sl 53 78, or wotr 33 75 (the top left square
# of open ground 26 by 12). It writes $PLAYTEST_WORK/ready-GAME.json. Copy that into areas/sl or areas/wotr for the play, then take it away.
import sys,os,json,copy
sys.path.insert(0,'.')
import tkinter as tk
from dsloader import areas,editor,areaeditready,areaeditstory
from unittest.mock import patch
g=sys.argv[1]; X,Y=int(sys.argv[2]),int(sys.argv[3]); S,W=os.environ['DSUN_SL'],os.environ['DSUN_WOTR']
st=areas.Stock(*( (S,g,W) if g=='sl' else (W,g,S)))
src,area=(int(os.environ.get('SRC','5')),98) if g=='sl' else (50,91)
P=dict(vill=73,shop=111,two=116,beat=227,foe=199,chest=1564,item=1183,goods=[1012,1020,1021]) if g=='sl' else dict(vill=90,shop=153,two=91,beat=296,foe=299,chest=2201,item=603,goods=[607,612,805])
at=lambda c,r:(16*(X+c)+8,16*(Y+r)+8)
spots=[('bring','vill',3,2),('shop','shop',7,2),('two','two',11,2),('chest1','chest',3,9),('chest2','chest',7,9),('beat','beat',11,9),('foe1','foe',22,4),('foe2','foe',22,7)]
lay=dict(game=g,source=src,area=area,version=1,name='Ready Made',objects=[[None,[*at(c,r),0,0,-P[k]]] for _,k,c,r in spots])
root=tk.Tk(); ed=editor.Editor(root); ed.start(st,lay); ed.switch('Objects')
def page(name):
    _,k,c,r=next(s for s in spots if s[0]==name)
    i=next(i for i,row in enumerate(ed.placed) if tuple(row[:2])==at(c,r) and abs(row[4])==P[k])
    ed.select(i); return areaeditstory.StoryDialog(ed,editor.ERRORS)
def ready(name,title,after=None,**v):
    p=page(name); opened=[]; start=areaeditready.Ready.__init__
    with patch.object(areaeditready.Ready,'__init__',lambda s,*a:opened.append(s) or start(s,*a)):
        todo=[p.body]
        for w in todo: todo+=w.winfo_children()
        next(b for b in todo if isinstance(b,tk.Button) and b['text']=='Ready-made').invoke()
    w,=opened; w.names.selection_clear(0,'end'); w.names.selection_set([k.title for k in w.kinds].index(title)); w.choose()
    for key,val in v.items():
        f=w.form.fields[key]
        if hasattr(f,'set'): f.set(val)
        else:
            e=getattr(f,'entry',f); e.delete(0,'end'); e.insert(0,str(val))
    w.fill()
    with patch.object(areaeditready.messagebox,'showerror',side_effect=lambda *a,**k:sys.exit(name+': '+a[1])): w.make()
    if after: after(p)
    p.apply() if hasattr(p,'apply') else sys.exit([m for m in dir(p) if not m.startswith('_')])
def goods(p): next(a for a in p.data['actors'] if a.get('mood')=='merchant')['shop']=P['goods']
ready('foe1','Lies in ambush',box=f'{X+15} {Y} 2 12',group='Raiders')
for a in ed.layout['actors']: a['loot']=[]
n=spots[7]; ed.layout['actors'].append(dict(at=[*at(n[2],n[3]),P['foe']],mood='hostile',group='Raiders'))
ready('bring','Wants an item brought back',item=P['item'],reward=P['goods'][0])
ready('shop','Shopkeeper',after=goods)
ready('two','Answers two questions')
ready('beat','Wants a group beaten',group='Raiders')
ready('chest1','Locked chest',lock="to a thief's skill",item=P['item'])
ready('chest2','Locked chest',lock='with a new key',trap='Yes',item=P['goods'][1])
key=next(iter(ed.layout['items']))
for a in ed.layout['actors']:
    if a.get('loot')==[]: a['loot']=[{'item':key}]
d=ed.layout; json.dump(d,open(os.path.join(os.environ.get('PLAYTEST_WORK','/tmp/playtest'),f'ready-{g}.json'),'w'),indent=1)
print(json.dumps(d)[:6000])
