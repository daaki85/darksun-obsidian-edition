"""Every field of every Scripts page: type in it, change tab, come back. Kept, asked about, or lost?"""
import sys; import importlib, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent))
globals().update(vars(importlib.import_module('2026-12-26-whole-map-drive')))
from dsloader import areaeditpages, areaeditstock
from dsloader.areaeditstory import StoryDialog, anchor
g=sys.argv[1]; F={'sl':('/tmp/games/sl','/tmp/games/rav',2,98),'wotr':('/tmp/games/rav','/tmp/games/sl',50,91)}[g]
root=tk.Tk(); root.geometry('1440x900+0+0'); ed=editor.Editor(root)
stock=areas.Stock(F[0],g,F[1]); base={'game':g,'source':F[2],'area':F[3],'version':1}
from dsloader import dataitems
def fresh(role=None):
    ed.start(stock,json.loads(json.dumps(base))); ed.switch('Objects')
    i=None
    if role:
        want = 1 if role in ('loot','use','switch','water','rest','exposed') else 2
        i=next(i for i,r in enumerate(ed.placed) if ('RDFF',abs(r[4])) in stock.objects and dataitems.records(stock.objects['RDFF',abs(r[4])])[0][0].kind==want)
        ed.select(i)
    w=StoryDialog(ed,editor.ERRORS); 
    if role: 
        w.data['flags']={'Night here':areas_flag(w),'Told':{'number':free(w)[0],'bit':0}}
        w.data['counters']={}
        d=dict(peaceful='Peaceful',talk='Talk',hostile='Attack on sight',merchant='Merchant',healer='Healer',loot='Choose loot',use='Search once',switch='Switch')
        if role in d: press(w,d[role])
    return w
from dsloader import areastory
def free(w): return areastory.free_flags(stock,w.taken)[20]
def areas_flag(w): return areastory.free_counter(stock,w.taken,{})
def every(p):
    f=[p]
    for x in f: f+=x.winfo_children()
    return f
def press(w,label): next(b for b in every(w.window) if isinstance(b,tk.Button) and b['text']==label).invoke()
def fields(w): return [x for x in every(w.body) if isinstance(x,(tk.Text,tk.Entry,tk.Checkbutton)) and not (str(x.cget('state'))=='disabled')]
def val(x): return x.get('1.0','end') if isinstance(x,tk.Text) else x.get() if isinstance(x,tk.Entry) else x.getvar(str(x['variable']))
def put(x,i):
    if isinstance(x,tk.Checkbutton): x.invoke(); return
    if isinstance(x,ttk.Combobox):
        v=[v for v in x['values'] if str(v)!=x.get()]
        if not v: return False
        x.set(v[min(1,len(v)-1)]); x.event_generate('<<ComboboxSelected>>'); return
    old=val(x).strip()
    new = {'': TRY[i]}.get(old, str(int(old)+1) if old.isdigit() and i==0 else [old+' z', '3', 'x'][i])
    if isinstance(x,tk.Text): x.delete('1.0','end'); x.insert('1.0',new)
    else: x.delete(0,'end'); x.insert(0,new)
TRY=['7','Told','if Told']
def sub(name):
    def go(w):
        if name in ('Talk before the shop',): press(w,name)
        elif name=='add visit': pass
        else: press(w,name)
    return go
PAGES=[('Items',None,None),('Quest flags',None,None),('Triggers',None,'New trigger'),('Rest',None,None),('This map',None,None),('Visits','hostile','grp'),('Nightfall','hostile',None),('Hours',None,'New'),('Quests',None,'New')]
PAGES+=[('Placement',r,None) for r in ('peaceful','talk','hostile','merchant','healer','loot','use','switch')]
PAGES+=[('Placement','merchant','Talk before the shop'),('Placement','hostile','When attacked'),('Placement','peaceful','First sight')]
def openpage(p,r,extra):
    w=fresh(r)
    if extra=='grp':
        a=w.data['actors'][0]; a['group']='Gang'; w.flush=None; w.switch(w.placement); 
    if p!='Placement': press(w,p)
    if extra=='grp': press(w,'New')
    elif extra: press(w,extra)
    return w
for p,r,extra in PAGES:
    try: w=openpage(p,r,extra)
    except Exception as e: print(p,r,extra,'NOT OPENED',repr(e)); continue
    n=len(fields(w)); page=w.shown[0]
    if n==0: print(p,r,extra,'no fields', boxes[-1:]); 
    w.window.destroy()
    for k in range(n):
        for t in range(3):
            w=openpage(p,r,extra); boxes.clear(); page=w.shown[0]
            x=fields(w)[k]; was=val(x)
            try:
                if put(x,t) is False: break
            except Exception as e: print('  put',e); break
            now=val(x); other='Triggers' if p!='Triggers' else 'Rest'
            press(w,other)
            if boxes: res='refused'
            else:
                w.switch(page, w.tab); y=fields(w); back=val(y[k]) if k<len(y) else None
                res='kept' if back is not None and str(back).split()==str(now).split() else f'*** LOST {now!r} -> {back!r}'
            tag=type(x).__name__
            if res!='refused' or t==2: print(p,r,extra,k,tag,f'{was!r}'[:30],'try',t,res, flush=True)
            w.window.destroy()
            if isinstance(x,(ttk.Combobox,tk.Checkbutton)): break
os._exit(0)
