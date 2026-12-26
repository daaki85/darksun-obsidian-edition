# judge.py [REPLY...]: (in a play's playtest/, the party in the court) opens the tomb if it is shut, takes the staff and picks the
# replies in turn. Prints what the talk log says. With no reply the judge's first words are left up.
import sys, os, subprocess, time
sys.path.insert(0,'../obsidian-edition')
args=sys.argv[1:]; sys.argv=sys.argv[:1]
exec(open(os.path.join(os.getcwd(),'live.py')).read())
W=subprocess.run("xdotool search --class dosbox|head -1",shell=True,capture_output=True,text=True).stdout.strip()
def sh(*a,t=60): r=subprocess.run([sys.executable,*map(str,a)],capture_output=True,text=True,timeout=t); return r.stdout+r.stderr
LOG=os.path.join(WORK,'dice.txt'); start=len(open(LOG,errors='replace').read())
def log(): return open(LOG,errors='replace').read()[start:]
def click(): sh('click.py',160,30); time.sleep(1.3)
def key(k): subprocess.run(['xdotool','key','--window',W,k]); time.sleep(1.3)
def use():
    n=len(log()); sh('usething.py',615,545); time.sleep(.5)
    if len(log())==n: sh('usething.py',615,555); time.sleep(.5)
use()
for i in range(14):
    t=log()
    if 'Take the staff' in t[-90:] or 'Take the staff' in t.split('[Narration]')[-1]:
        key('y'); continue
    if '[Meorty]' in t: break
    if 'cold runs its fingers' in t.split('[Narration]')[-1] or 'dead to forgive you' in t.split('[Narration]')[-1]:
        click(); use(); continue
    click()
if '[Meorty]' not in log(): print(log()); sys.exit('the judge did not speak')
for r in args: sh('talkpick.py',r,t=60)
print(log())
