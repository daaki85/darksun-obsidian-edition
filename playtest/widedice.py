"""widedice.py: the dice log, publishing the Loader's wide sheet files (widesheet.py: the party file, with the
class lines and the bite/claw THAC0, and the item file) for a program the kit started, as the Loader's launch
does. Usage: python3 widedice.py DIR PID [dicelog arguments]: DIR is where the files go (start_recomp.sh
gives the program DS_WIDE_SHEETS=DIR/party and DS_WIDE_ITEMS=DIR/items when PT_WIDE_SHEETS is set)."""
import os
import sys
import types

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "obsidian-edition"))
from dsloader import widesheet, __main__ as cli  # noqa: E402

folder, pid = sys.argv[1], int(sys.argv[2])
os.makedirs(folder, exist_ok=True)
widesheet._session = types.SimpleNamespace(name=folder)  # (launch.py's TemporaryDirectory, here the kit's)
widesheet.started(pid)
sys.argv = ["dsloader", "dicelog", "--pid", str(pid)] + sys.argv[3:]
sys.exit(cli.main())
