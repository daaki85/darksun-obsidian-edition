# play.py sl|wake FOLDER: the Loader's own start of a game on Dark Sun Recompiled, as a player's button does it, with the
# combat log and the talk also written to $PLAYTEST_WORK/dice.txt (sl) and log.txt (wake). go.sh runs it.
# JUMPS=1 prepares startat.py's jumps too: only for a part whose report says that it was jumped to.
import os, subprocess, sys
which, folder = sys.argv[1:3]
R, W, DSUN = os.environ['MOD'], os.environ['PLAYTEST_WORK'], os.environ['DSUN']
sys.path.insert(0, R + '/obsidian-edition'); os.chdir(R + '/obsidian-edition')
from dsloader import combatlog, dicelog, launch, textlog, __main__ as loader
s = launch.load_settings()
s.update(game_dir=folder if which == 'sl' else W + '/inst', wotr_dir=folder if which == 'wake' else W + '/rav', autosave=True, quick_save=True)
launch.save_settings(s)

def put(name, lines):
    with open(W + '/' + name, 'a', errors='replace') as f: f.writelines(x + '\n' for x in lines)

lines0, take0, add0, flush0 = dicelog.DiceLog.lines, dicelog.DiceLog.take_dialogue, combatlog.Log.add, textlog.Dialogue.flush
def lines(self, *a, **k):
    out = lines0(self, *a, **k); put('dice.txt', map(str, out)); return out
def take(self):
    out = take0(self)
    for e in out:
        if e.chosen: put('dice.txt', ['      > ' + e.chosen]); continue
        try: who = self.speaker(e.portrait, self.area(), e)
        except Exception as x: who = repr(x)
        put('dice.txt', ['  >> [%s] %s' % (who, textlog.shown(e.text))] + ['      %d. %s' % (n, r) for n, r in enumerate(e.replies, 1)])
    return out
def add(self, new, rolls_only=False):
    put('log.txt', [('~ ' if rolls_only else '') + str(x) for x in new]); return add0(self, new, rolls_only)
def flush(self):
    out = flush0(self)
    for e in out:
        if e.text: put('log.txt', ['T[%s] %s' % (e.portrait, e.text)])
        put('log.txt', ['    %d. %s' % (n, r) for n, r in enumerate(e.replies, 1)])
    return out
if which == 'sl': dicelog.DiceLog.lines, dicelog.DiceLog.take_dialogue = lines, take
else: combatlog.Log.add, textlog.Dialogue.flush = add, flush

run0 = launch._run
def run(command, recompiled=False, **how):
    if os.environ.get('JUMPS'):
        subprocess.run([sys.executable, R + '/playtest/startat.py', '--prepare'] + (['--rav'] if which == 'wake' else []), env=dict(os.environ, DS_GAME=folder, GAME=folder))
    p = run0(command, recompiled, **how)
    for name in ('dsun.pid', 'rav.pid'):
        with open(W + '/' + name, 'w') as f: f.write(str(p.pid))
    print('RUN', command, p.pid, flush=True); return p
launch._run = run
sys.argv = ['dsloader', 'play'] + (['--game-dir', folder] if which == 'sl' else ['--ravager', folder]) + ['--recompiled', DSUN]
sys.exit(loader.main())
