# 2026-12-23-party-to-wake-save.py: a copy of trap-user's save with the spells and items of the transfer test
# (../2026-12-23-release-review-fixes.md). Paths are that run's: /tmp/xn the tree, /tmp/g2 Wake, /tmp/made.pkl a pickle of
# ravtransfer.made_objects(SL folder, dos folder); the copy goes to /tmp/xfer/SAVE01.SAV.
import sys,struct,pickle,shutil,os
sys.path.insert(0,'/tmp/xn/obsidian-edition')
from dsloader import gff,ravtransfer as rt,dataitems
made=pickle.load(open('/tmp/made.pkl','rb'))
src='/tmp/xn/playtest/saves/trap-user/SAVE01.SAV'
raw=open(src,'rb').read(); sv=gff.read_gff(raw)
_,moved=rt.roster(sv,rt.load_sequel('/tmp/g2'))
items=rt._chunk(sv,rt.ITEMS); cr=rt._chunk(sv,rt.CREATURES); lists=rt._chunk(sv,rt.LISTS)
def chain(m):
    out=[]; r=cr[m*rt.SL_CREATURE:]
    for at,_ in rt.SL_LISTS:
        l=struct.unpack_from('<H',r,at)[0]
        if l==rt.NONE: continue
        n=struct.unpack_from('<H',lists,l*3+1)[0]
        while n!=rt.NONE:
            out.append(n); n=struct.unpack_from('<H',items,n*rt.SL_ITEM+rt.ITEM_NEXT)[0]
    return out
for m in range(4):
    print(m,[(n,rt.sl_object(items[n*rt.SL_ITEM:][:rt.SL_ITEM]),items[n*rt.SL_ITEM+0x11],struct.unpack_from('<H',items,n*rt.SL_ITEM+rt.ITEM_CONTENTS)[0]) for n in chain(m)])
print(rt.ITEM_NEXT,rt.ITEM_CONTENTS,[k for k in sv if k[0]=='SAVE'][:40]); print(rt.SPELLS,rt.ITEMS,rt.SHEETS)
print('---')
items=bytearray(items)
def put(n,obj,**kw):
    rec=bytearray(dataitems.records(made['RDFF',obj])[0][0].data); at=n*rt.SL_ITEM; old=items[at:at+rt.SL_ITEM]
    rec[4:6]=old[4:6]; rec[8:10]=struct.pack('<H',rt.NONE); rec[0x11]=old[0x11]; rec[6:8]=old[6:8]
    for k,v in kw.items(): struct.pack_into('<H',rec,int(k[1:],16),v)
    print(obj,rec.hex(' '),'was',old.hex(' ')); items[at:at+rt.SL_ITEM]=rec
put(243,4630);put(244,4631);put(242,4632);put(241,4633);put(293,31009);put(2,31022);put(8,1410)
put(21,1410,**{'x%x'%rt.SCROLL_SPELL:35})
sh=bytearray(rt._chunk(sv,rt.SHEETS)); sp=bytearray(rt._chunk(sv,rt.SPELLS)); i=struct.unpack_from('<H',cr,rt.SL_SHEET_INDEX)[0]*0x47
print('sheet',sh[i:i+0x47].hex(' '))
struct.pack_into('<I',sh,i,500000); sh[i+0x21:i+0x24]=bytes((11,0,0)); sh[i+0x24:i+0x27]=bytes((10,0,0))
print('spell byte',sp[10])
for s in (34,64,26): sp[s]=1
j=struct.unpack_from('<H',cr,rt.SL_CREATURE+rt.SL_SHEET_INDEX)[0]*0x47
struct.pack_into('<I',sh,j,500000); sh[j+0x21:j+0x24]=bytes((11,0,0)); sh[j+0x24:j+0x27]=bytes((10,0,0))
for s in (0,35,65): sp[rt.SL_SPELLS+s]=1
out=bytearray(raw)
for num,new in ((rt.ITEMS,items),(rt.SHEETS,sh),(rt.SPELLS,sp)):
    old=sv['SAVE',num]; assert out.count(old)==1 and len(old)==len(new); at=out.find(old); out[at:at+len(old)]=new
os.makedirs('/tmp/xfer',exist_ok=True); open('/tmp/xfer/SAVE01.SAV','wb').write(out)
