"""probe.py ASM: DSCLOG2's counters and its DARK table in the running sequel."""
import argparse, os, struct, sys, subprocess, tempfile, hashlib
PT='/home/user/darksun-obsidian-edition/playtest'
sys.path.insert(0, PT+'/../obsidian-edition')
from dsloader.__main__ import connect
asm=sys.argv[1]
with tempfile.TemporaryDirectory() as t:
    src=open(asm).read()
    open(t+'/m.asm','w').write(f'[map symbols {t}/m.map]\n'+src)
    subprocess.run(['nasm','-f','bin','-I',os.path.dirname(asm)+'/','-o',t+'/m.exe',t+'/m.asm'],check=True)
    lst=open(t+'/m.map').read()
img={};equ={}
blk=lst.split('---- Section image')[1].split('---- Section')[0]
for line in blk.splitlines():
    p=line.split()
    if len(p)==3 and all(c in '0123456789ABCDEF' for c in p[1]): img[p[2]]=int(p[1],16)
for line in lst.split('No Section')[1].split('---- Section')[0].splitlines():
    p=line.split()
    if len(p)==2 and all(c in '0123456789ABCDEF' for c in p[0]): equ[p[1]]=int(p[0],16)
WORK=os.environ.get('PLAYTEST_WORK','/tmp/playtest')
g=connect(argparse.Namespace(pid=int(open(os.path.join(WORK,'rav.pid')).read()),host_base=None))
seg=struct.unpack('<H',g.read(0xF5*4+2,2))[0]; h=seg*16
w=lambda n: struct.unpack('<H',g.read(h+img[n],2))[0]
farseg=struct.unpack('<H',g.read(h+142,2))[0]
dark=g.read(farseg*16+equ['FAR_DARK'],256)
print(f'seg {seg:04X} dark_builds {w("dark_builds")} prot_count {w("prot_count")} mc_count {w("mc_count")} boots_count {w("boots_count")} '
      f'p_flags {g.read(h+img["p_flags"],10).hex()} dark_md5 {hashlib.md5(dark).hexdigest()[:8]}')
