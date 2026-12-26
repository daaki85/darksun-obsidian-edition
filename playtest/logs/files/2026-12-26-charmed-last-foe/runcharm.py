# runcharm.py SECS MODE: MODE auto (Computer Control goes on) or pass (after the foes are dead the party only ends its turns) or manual (stops there)
# Computer Control until a member stands on side 2; 4 s later (his turn's end) the judge and the guards are killed.
import os,sys,time,struct,subprocess
args=sys.argv[1:]; sys.argv=sys.argv[:1]
exec(open(os.path.join(os.getcwd(),'live.py')).read())
from dsloader import aging
secs=float(args[0]); mode=args[1]
W=subprocess.run("xdotool search --class dosbox|head -1",shell=True,capture_output=True,text=True).stdout.strip()
key=lambda k: subprocess.run(['xdotool','key','--window',W,k])
cr=lambda: game.far_pointer(g,ds,game.CREATURES_PTR)
t0=time.time(); last=None; done=0; lastkey=0
while time.time()-t0<secs:
    rs=[gd.creature(i) for i in range(4)]
    foes=[i for i in range(4,60) if len(gd.creature(i))>=58 and gd.creature_name(i) and gd.creature(i)[game.CREATURE_SIDE]==2 and struct.unpack_from('<h',gd.creature(i),0)[0]>0]
    auto = mode=='auto' or not done
    for m in range(4):
        fl=rs[m][0x21]; side=rs[m][game.CREATURE_SIDE]
        if side==1:
            want = fl|0x20 if auto else fl&~0x20
            if want!=fl: g.write(cr()+m*58+0x21,bytes([want]))
    row=[(gd.creature_name(i)[:6], r[game.CREATURE_SIDE], r[game.CREATURE_STATUS], struct.unpack_from('<h',r,0)[0]) for i,r in enumerate(rs)]
    eff=[(e.id, e.owner, l) for e,c,l in gd.effects_left() if e.owner<4 and e.id in (3,10,11,17)]
    now=(row,len(foes),eff,gd.whose_turn(),gd.fight_on())
    if now!=last and (done or eff or not now[4]):
        print(f"{time.time()-t0:6.1f} t={gd.game_time()} turn={now[3]} on={int(now[4])} foes={now[1]} {eff} {row}",flush=True)
    last=now
    if not done and eff and gd.fight_on():
        time.sleep(3)
        foes=[i for i in foes if gd.creature_name(i) in ('Meorty','Court Guard')]
        foes=foes[:len(foes)-int(os.environ.get('LEAVE','0'))]
        for i in foes: aging.kill(gd,i)
        print('KILLED',foes,flush=True); done=time.time()
    if done and mode=='pass' and gd.fight_on() and gd.whose_turn()<4 and time.time()-lastkey>1.2:
        key('q'); time.sleep(.5); key('e'); lastkey=time.time()
    if done and not gd.fight_on() and time.time()-done>12: break
    time.sleep(.2)
