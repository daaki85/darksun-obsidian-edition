# mrroll.py, a gdb script: sets a creature's magic resistance beside the game's real d100, to test a roll at the number or
# one over it, on Dark Sun Recompiled in either game. The program's number routine gets the roll already made; the script
# reads it there, writes roll + delta into the creature's sheet, and lets the game go on. Memory only, never save after.
#   env FN=ds1o_fn_E0741 MR=0x552e3 TG=25 DELTAS=0,-1,0 setsid nohup gdb -p PID -batch -x mrroll.py > LOG 2>&1 < /dev/null &
# FN: Shattered Lands ds1o_fn_E0741 (7A4A1h), the sequel ds2o_fn_E9315 (84AB5h). MR: the linear address of the sheet's magic
# resistance byte (far_pointer(SHEETS_PTR) + sheet x SHEET_SIZE + SHEET_MAGIC_RESISTANCE). TG: the combatant. DELTAS: one a
# roll against it (0 the number is the roll, -1 one less); after the last it detaches. "READY" in LOG says it is armed.
import gdb,os,struct
FN=os.environ['FN']; MR=int(os.environ['MR'],0); TG=int(os.environ['TG']); D=[int(x) for x in os.environ['DELTAS'].split(',')]
gdb.execute('handle all nostop noprint pass'); gdb.execute('set pagination off')
b=gdb.Breakpoint('*'+FN); inf=gdb.selected_inferior()
print('READY',flush=True)
while D:
    gdb.execute('continue',to_string=True)
    c=int(gdb.parse_and_eval('$rdi'))&(1<<64)-1; rd=lambda o,f: struct.unpack(f,bytes(inf.read_memory(c+o,struct.calcsize(f))))[0]
    mem=rd(48,'<Q'); sp=rd(38,'<H')*16+rd(28,'<H')
    w=struct.unpack('<6H',bytes(inf.read_memory(mem+sp,12)))
    if w[2]!=TG: continue
    d=D.pop(0); n=max(0,min(255,w[5]+d)); inf.write_memory(mem+MR,bytes([n])); print('roll',w[5],'number',n,'words',[hex(x) for x in w],flush=True)
b.delete(); gdb.execute('detach')
