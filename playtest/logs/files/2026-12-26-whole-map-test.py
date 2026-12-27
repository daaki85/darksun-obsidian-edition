"""Opens the map the build saved and starts Test from here on it, sl or wotr. See ../2026-12-26-whole-map.md."""
import sys
import importlib, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent))
globals().update(vars(importlib.import_module('2026-12-26-whole-map-drive')))
g=sys.argv[1]; F={'sl':('/tmp/lp/inst',98,(61,61)),'wotr':('/tmp/lp/rav',91,(66,80))}[g]
answers[:]=[]
def steps(d):
    d.ed.folder(F[0]); yield 1500
    if d.tops(): yield d.press('Close')
    d.ed.load(pathlib.Path(f'/tmp/trial/areas/{g}/area-{F[1]}.json')); yield 1200
    yield d.press('Test from here'); d.see(*F[2]); yield 200; yield d.mouse(F[2]); print(d.title()); d.shot(g+'-test')
    yield d.press('Start the game'); yield 2500; print(d.ed.status.get(), boxes)
    d.shot(g+'-started')
    # keep the editor up as a player would
    while d.ed.testing_game and d.ed.testing_game.poll() is None and not os.path.exists('/tmp/trial/stop'): yield 1000
    print('game over', d.ed.testing_game and d.ed.testing_game.poll(), boxes); os._exit(0)
run(steps)
