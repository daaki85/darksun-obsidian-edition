# emu.py [-r]: a Shattered Lands game stopped in a computer-played member's turn, run on in Unicorn from a copy of its memory
# (WORK/snap.bin, made if it isn't there): three passes of the computer's turn (5786Dh) for combatant 0, with the
# attack command's and the attack routine's path. -r: DSCLOG's ammo_out cleared first. AO and DS below are that game's:
# DSCLOG's segment and ammo_out's offset (nasm -l). Run from playtest/ with unicorn installed.
import sys,os,struct
exec(open(os.path.join(os.getcwd(),'live.py')).read())
from unicorn import *; from unicorn.x86_const import *
f=os.path.join(WORK,'snap.bin')
if not os.path.exists(f): open(f,'wb').write(b''.join(g.read(a,0x10000) for a in range(0,0x110000,0x10000)))
mem=bytearray(open(f,'rb').read()); DS=0x44F8; BASE=0x56CC0
d=open(os.path.join(GAME,'DSUN.EXE'),'rb').read()
sig=d[0x57F44:0x57F53]; i=mem.find(sig); print(hex(i),mem.count(sig)); 
assert i>=0; lin=i-(0x57F44-BASE); CS=lin>>4; assert lin%16==0; print('overlay seg',hex(CS))
AO=0xCA1B*16+0x9C7D; print('ammo_out',struct.unpack_from('<hh',mem,AO-2))
reset='-r' in sys.argv
if reset: mem[AO:AO+2]=b'\xff\xff'
def call(mu,fa,args,trace):
    sp=0xF938; mu.mem_write(DS*16+sp,struct.pack('<HH',0x1111,CS)+b''.join(struct.pack('<h',a) for a in args))
    for r,v in ((UC_X86_REG_CS,CS),(UC_X86_REG_DS,DS),(UC_X86_REG_SS,DS),(UC_X86_REG_ES,DS),(UC_X86_REG_SP,sp),(UC_X86_REG_BP,0xF960)): mu.reg_write(r,v)
    mu.emu_start(CS*16+fa-BASE,CS*16+0x1111,count=4000000); return mu.reg_read(UC_X86_REG_AX)
mu=Uc(UC_ARCH_X86,UC_MODE_16); mu.mem_map(0,0x120000); mu.mem_write(0,bytes(mem[:0x110000]))
tr=[]; last=[None]
def hook(u,a,s,x):
    fa=a-CS*16+BASE
    if fa==0x58019: tr.append('\n58019 cmd')
    if fa==0x5883A: sp=u.reg_read(UC_X86_REG_SP); tr.append('\n5883A %s'%(struct.unpack('<9h',u.mem_read(DS*16+sp+4,18)),))
    if fa in (0x58995,0x58C38,0x58971): bp=u.reg_read(UC_X86_REG_BP); tr.append('\n %05X shots %d dx %d made %d ax %d'%(fa,*struct.unpack('<h',u.mem_read(DS*16+bp-8,2)),u.reg_read(UC_X86_REG_DX),*struct.unpack('<h',u.mem_read(DS*16+bp-0x14,2)),u.reg_read(UC_X86_REG_AX)))
    if 0x58019<=fa<0x58600 or 0x5883A<=fa<0x58C52:
        if last[0] is None or not (0<=fa-last[0]<=8): tr.append('%05X'%fa)
        last[0]=fa
def wr(u,t,a,s,v,x):
    if a==AO: tr.append('\n[ammo_out:=%d]'%v)
def intr(u,n,x):
    sp=(u.reg_read(UC_X86_REG_SP)-6)&0xffff; fl=u.reg_read(UC_X86_REG_EFLAGS)&0xffff
    u.mem_write(u.reg_read(UC_X86_REG_SS)*16+sp,struct.pack('<HHH',u.reg_read(UC_X86_REG_IP),u.reg_read(UC_X86_REG_CS),fl)); u.reg_write(UC_X86_REG_SP,sp)
    ip,cs=struct.unpack('<HH',u.mem_read(n*4,4)); u.reg_write(UC_X86_REG_CS,cs); u.reg_write(UC_X86_REG_IP,ip)
mu.hook_add(UC_HOOK_CODE,hook); mu.hook_add(UC_HOOK_INTR,intr); mu.hook_add(UC_HOOK_MEM_WRITE,wr)
for k in range(3):
    tr.append('\n=== AI pass'); 
    try:
        r=None
        def go(first):
            if first: return call(mu,0x5786D,(0,),tr)
            mu.emu_start(mu.reg_read(UC_X86_REG_CS)*16+mu.reg_read(UC_X86_REG_IP),CS*16+0x1111,count=4000000); return mu.reg_read(UC_X86_REG_AX)
        first=True
        while 1:
            try: r=go(first); break
            except UcError:
                c,i_=mu.reg_read(UC_X86_REG_CS),mu.reg_read(UC_X86_REG_IP)
                b=bytes(mu.mem_read(c*16+i_,4))
                if b[:2]!=b'\xfe\x38': raise
                tr.append('<cb %02x%02x ax=%x>'%(b[3],b[2],mu.reg_read(UC_X86_REG_AX))); mu.reg_write(UC_X86_REG_IP,i_+4); first=False
    except UcError as e: c,i_=mu.reg_read(UC_X86_REG_CS),mu.reg_read(UC_X86_REG_IP); tr.append('%s at %X:%X %s'%(e,c,i_,mu.mem_read(c*16+i_,12).hex())); break
    tr.append('-> %d'%r)
print(' '.join(tr)[:6000])
