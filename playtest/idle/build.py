import textwrap
out=[]
for w,(exe,parts) in enumerate((('/tmp/playtest/inst/DSUN.EXE',((0x25723,0x25760),(0x2576F,0x25772),(0x257EF,0x25853),(0x258B2,0x258F9))),
                  ('/tmp/playtest/rav/DSUN.EXE',((0x29884,0x298C1),(0x298D0,0x298D3),(0x2996C,0x299D0),(0x29A34,0x29A7B))))):
    base=(0x256D9,0x29837)[w]; b=open(f'/tmp/idle/st{w}.bin','rb').read(); d=open(exe,'rb').read()
    out.append(('SL','WAKE')[w]+'_STEPPER = (')
    for i,(a,e) in enumerate(parts):
        o=d[a:e]; n=bytearray(b[a-base:e-base]); assert len(n)==len(o),(hex(a),len(n),len(o))
        if i==2: assert n[0x37:0x39]==b'\0\0'; n[0x37:0x39]=o[0x37:0x39]
        out.append(f'    (0x{a:X}, "{o.hex()}",\n     "{n.hex()}"),')
    out.append(')')
print('\n'.join(textwrap.fill(l,118,subsequent_indent='      ',break_long_words=False) if len(l)<118 else l for l in out))
