# bpaudit.py [ROUTINE...]: each call that may reach the game's code while BP holds something else (many reach none: ROUTINE shows the way there)
import re,sys
def load(f):
    L=open('dos/'+f,errors='replace').read().split('\n'); sh=open('dos/shared_routines.inc',errors='replace').read().split('\n')
    macros={};cur=None
    for l in sh:
        m=re.match(r'%macro\s+(\w+)',l)
        if m: cur=m.group(1); macros[cur]=[]; continue
        if l.startswith('%endmacro'): cur=None; continue
        if cur: macros[cur].append(l)
    out=[];inm=False
    for i,l in enumerate(L):
        if l.startswith('%macro'): inm=True
        if l.startswith('%endmacro'): inm=False; continue
        if inm: continue
        c=l.split(';')[0].rstrip(); w=c.split()
        if w and w[0] in macros: out+= [(f'{i+1}m',x.split(';')[0].rstrip()) for x in macros[w[0]]]
        else: out.append((i+1,c))
    return out
GAME=re.compile(r'\b(game_far|th_far|th_far_gs|aoo_far|FAR_NEAR)\b|call\s+far\b|call\s+far_game')
for f in ('dsclog.asm','dsclog2.asm'):
    code=load(f); lab=None; fn={}
    order=[]
    for n,c in code:
        m=re.match(r'^([A-Za-z_]\w*):?(\s|$)',c)
        if m and (c.startswith(m.group(1)+':')): 
            lab=m.group(1); fn.setdefault(lab,[]); order.append(lab)
        if lab: fn[lab].append((n,c))
    calls={k:set() for k in fn}; game=set()
    for k,b in fn.items():
        for j,(n,c) in enumerate(b):
            if GAME.search(c): game.add(k)
            for t in re.findall(r'\b([A-Za-z_]\w*)\b',c):
                if t in fn and t!=k and re.search(r'\b(call|jmp|j[a-z]{1,3}|dw)\b',c): calls[k].add(t)
        last=[c for n,c in b if c.strip()][-1] if b else ''
        i=order.index(k)
        if i+1<len(order) and not re.search(r'\b(ret|iret|retf|jmp)\b',last): calls[k].add(order[i+1])
    reach=set(game); ch=True
    while ch:
        ch=False
        for k in fn:
            if k not in reach and calls[k]&reach: reach.add(k); ch=True
    print('==',f,'functions',len(fn),'direct',len(game),'reach',len(reach))
    for k,b in fn.items():
        if k not in reach: continue
        prev=''; st='ok'
        for n,c in b:
            s=re.sub(r'^\s*[.\w]*:\s*','',c).strip()
            if not s: continue
            w=re.search(r'\b(mov|xor|lea|add|sub|xchg|movzx|movsx|inc|imul|or)\s+(e?bp)\b',s)
            if w:
                if re.match(r'mov\s+bp,\s*sp\b',s): st='ok' if re.match(r'push\s+bp\b',prev) else f'SP {n}: after "{prev}"'
                else: st=f'JUNK {n}: {s}'
            elif re.match(r'pop\s+e?bp\b|popa|leave',s): st='ok'
            g=GAME.search(s) or any(t in reach for t in re.findall(r'\b([A-Za-z_]\w*)\b',s) if t in fn and re.search(r'\b(call|jmp)\b',s))
            if g and st!='ok': print(f'  {k} @{n} {s[:50]} <- {st}')
            prev=s
    from collections import deque
    def path(s):
        q=deque([[s]]);seen={s}
        while q:
            p=q.popleft()
            if p[-1] in game:
                l=[(n,c.strip()) for n,c in fn[p[-1]] if GAME.search(c)][0]
                return ' > '.join(p)+f'  [{l[0]}: {l[1]}]'
            for t in calls[p[-1]]:
                if t in reach and t not in seen: seen.add(t); q.append(p+[t])
    for s in sys.argv[1:]:
        if s in fn: print('  PATH',path(s) if s in reach else s+' none')
