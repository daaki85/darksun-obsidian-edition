# profdice.py PIDFILE | rav SECONDS OUT: the dice log (of the game whose pid is in PIDFILE, or ravdice.py's of the sequel) with the Options
# tab's switch for what classes learn by level (dsloader/proficiencies.py) at hand: off while the file $WORK/profoff is there,
# read at each pass. A line tells each change.
import os
import runpy
import sys

PT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PT, "..", "obsidian-edition"))
from dsloader import __main__, proficiencies  # noqa: E402

OFF = os.path.join(os.environ.get("PLAYTEST_WORK", "/tmp/playtest"), "profoff")
_update = proficiencies.Proficiencies.update


def update(self, *args, **kwargs):
    on = not os.path.exists(OFF)
    said = [f"(the switch {'on' if on else 'off'})"] if on != self.on else []
    self.on = on
    return said + _update(self, *args, **kwargs)


proficiencies.Proficiencies.update = update
if sys.argv[1] == "rav":
    sys.argv = ["ravdice.py", *sys.argv[2:]]
    runpy.run_path(os.path.join(PT, "ravdice.py"), run_name="__main__")
else:
    with open(sys.argv[1]) as f:
        pid = f.read().strip()
    __main__.main(["dicelog", "--pid", pid])
