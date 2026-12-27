# notegame.py PIDFILE FOLDER [recompiled]: tell the Loader's lock file (obsidian-edition/game.lock) which folder the
# game that the kit started plays from, as the Loader does for the games it starts. Without it F5, F9 and the autosaves are off
# (DiceLog.played: "the Loader can't find this game's saves folder"). start.sh and ravstart.sh run it, and with
# "recompiled" (the engine, for DOSBox else) start_recomp.sh and ravload_recomp.sh. The file names one
# game: with another game of this same checkout running, that one keeps it and this one's quick saves are off.
import json
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'obsidian-edition'))
from dsloader import launch, process  # noqa: E402

pid = int(open(sys.argv[1]).read())
try:
    launch.hold_game('the playtest kit')
    engine = sys.argv[3] if len(sys.argv) > 3 else '%s %s' % (launch.DOSBOX, json.dumps(launch.cloud_to_mount(sys.argv[2])))
    launch.note_game(pid, process.arguments(pid)[0], folder=sys.argv[2], engine=engine)
except launch.LaunchError as e:
    print('quick saves off in this game: %s' % e)
finally:
    launch.release_game()
