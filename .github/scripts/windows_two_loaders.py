"""Two Obsidian Edition folders and one game, for real: the Loader's own "play" started from each, GOG's DOSBox
running the game, the lock beside the saves (dsloader/folderlock.py) watched from outside.

    windows_two_loaders.py GAMES sl|rav SAVE_FOLDER PLACE=FOLDER...

GAMES holds both games (sl, rav), SAVE_FOLDER the saves put into the game under test. Each PLACE is a name for the
report and a folder on the drive to try; "read-only" as the name takes the right to write there away first. Run from
obsidian-edition. Prints what each step found, nothing of the games' own, and ends with 1 if a check failed."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

NAME = "obsidian-edition.lock"
WINDOWS = os.name == "nt"
FAILED = []

# The Loader's message boxes would wait for a click: their words go to a file (boxed() below shows a real one).
QUIET = """
import os
if os.environ.get("SAID"):
    import tkinter.messagebox as box
    def said(title, text, **kw):
        with open(os.environ["SAID"], "a", encoding="utf-8") as f:
            f.write(text + "\\n")
    box.showwarning = box.showerror = said
"""


def check(what, good, more=""):
    print(("  ok    " if good else "  FAIL  ") + what + (f": {more}" if more and not good else ""), flush=True)
    if not good:
        FAILED.append(what)


def wait(until, seconds):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        found = until()
        if found:
            return found
        time.sleep(0.25)
    return until()


def saves(folder):
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.iterdir())
            if p.suffix.lower() == ".sav" or p.name.upper() == "CHARSAVE.GFF"}


def empty(lock):
    """Let go: nothing in it any more but blanks."""
    return not lock.exists() or not lock.read_bytes().strip(b" \0\r\n")


class Loader:
    """One mod folder's "play"."""

    def __init__(self, mod, game, temp, boxes=False, more=()):
        self.mod, self.said = mod, temp / f"said-{time.monotonic_ns()}.txt"
        self.log = mod / "play.log"
        self.from_ = self.log.stat().st_size if self.log.exists() else 0
        env = dict(os.environ, PYTHONPATH=str(temp / "hook"))
        if not boxes:
            env["SAID"] = str(self.said)
        where = ["--ravager", str(game)] if GAME == "rav" else ["--game-dir", str(game)]
        self.out = open(temp / "out.txt", "ab")
        self.proc = subprocess.Popen([sys.executable, "-m", "dsloader", "play", "--dosbox", "--windowed", *where, *more],
                                     cwd=mod, env=env, stdin=subprocess.DEVNULL, stdout=self.out, stderr=self.out)

    def new_log(self):
        return self.log.read_bytes()[self.from_:].decode("utf-8", "replace") if self.log.exists() else ""

    def follows(self, seconds=420):
        wait(lambda: "The dice log follows" in self.new_log() or self.proc.poll() is not None, seconds)
        return "The dice log follows" in self.new_log() and self.proc.poll() is None

    def ended(self, seconds=60):
        wait(lambda: self.proc.poll() is not None, seconds)
        return self.proc.poll()

    def words(self):
        return self.said.read_text(encoding="utf-8") if self.said.exists() else ""


def games():
    """The DOSBoxes that run now."""
    if WINDOWS:
        rows = subprocess.run(["tasklist", "/fo", "csv", "/nh"], capture_output=True, text=True).stdout.splitlines()
        return [int(r.split('","')[1]) for r in rows if r.lower().startswith('"dosbox')]
    return [int(p) for p in subprocess.run(["pgrep", "-x", "dosbox"], capture_output=True, text=True).stdout.split()]


def kill(pid):
    if WINDOWS:
        subprocess.run(["taskkill", "/f", "/pid", str(pid)], capture_output=True)
    else:
        os.kill(pid, 9)


def windows_of(pid):
    import ctypes
    from ctypes import wintypes
    user, found = ctypes.WinDLL("user32"), []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def look(hwnd, _):
        owner = wintypes.DWORD()
        user.GetWindowThreadProcessId(hwnd, ctypes.byref(owner))
        if owner.value == pid and user.IsWindowVisible(hwnd):
            found.append(hwnd)
        return True
    user.EnumWindows(look, 0)
    return found


def text_of(hwnd):
    """A message box's title and words."""
    import ctypes
    from ctypes import wintypes
    user, said = ctypes.WinDLL("user32"), []

    def read(h):
        buffer = ctypes.create_unicode_buffer(4096)
        user.GetWindowTextW(wintypes.HWND(h), buffer, 4096)
        said.append(buffer.value)

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def look(h, _):
        read(h)
        return True
    read(hwnd)
    user.EnumChildWindows(wintypes.HWND(hwnd), look, 0)
    return " | ".join(filter(None, said))


def close_window(pid):
    """The window's own X."""
    if not WINDOWS:
        os.kill(pid, 15)
        return
    import ctypes
    from ctypes import wintypes
    for hwnd in windows_of(pid):
        ctypes.WinDLL("user32").PostMessageW(wintypes.HWND(hwnd), 0x10, 0, 0)  # WM_CLOSE


def ends(*pids):
    return wait(lambda: not set(pids) & set(games()), 30)


def refused(mod, other, game, temp, before, words):
    """A start from MOD is refused in WORDS, starting nothing and changing no save."""
    running, loader = games(), Loader(mod, game, temp)
    code = loader.ended()
    check("refused, ending with 1", code == 1, f"code {code}")
    said = loader.words()
    print("        it said: " + said.strip().replace(str(temp), "..."), flush=True)
    check("in the right words", all(w in said for w in words), f"wanted {words}")
    check("and written to play.log", said.strip()[:60] in loader.new_log())
    check("no second game started", games() == running)
    check("saves as they were", saves(game) == before)
    if code is None:
        kill(loader.proc.pid)


def boxed(mod, game, temp):
    """The same refusal as the player meets it: a real message box."""
    loader = Loader(mod, game, temp, boxes=True)
    boxes = wait(lambda: [t for t in map(text_of, windows_of(loader.proc.pid)) if "already started" in t], 60)
    check("a message box says it", bool(boxes))
    if boxes:
        print("        the box: " + boxes[0].replace(str(temp), "..."), flush=True)
    close_window(loader.proc.pid)
    check("the refused Loader ends once it is closed", loader.ended(20) == 1)
    if loader.proc.poll() is None:
        kill(loader.proc.pid)


def unreadable(path):
    try:
        path.read_bytes()
        return False
    except OSError:
        return True


def closed_normally(loader, game, before, what):
    lock = game / NAME
    pids = games()
    for pid in pids:
        close_window(pid)
    check(f"{what}: the game closes", bool(ends(*pids)))
    code = loader.ended()
    check("its Loader ends well", code == 0, f"code {code}; {loader.new_log()[-300:]}")
    check("the lock is empty", empty(lock))
    check("saves as they were", saves(game) == before)


def started(mod, game, temp, what, more=()):
    loader = Loader(mod, game, temp, more=more)
    good = loader.follows()
    check(what, good, f"code {loader.proc.poll()}; {loader.words()} {loader.new_log()[-600:]}")
    return loader if good else None


def play(old, new, game, temp):
    lock, before = game / NAME, saves(game)
    first = started(old, game, temp, "a normal start")
    if not first:
        return
    if GAME == "rav":  # (the first start makes the sheets in the saves bigger, and keeps each as it was)
        check("each save kept as it was before", all(hashlib.sha256((game / (n + ".42H")).read_bytes()).hexdigest() == h
                                                     for n, h in before.items()))
        before = saves(game)
    pid = games()[0]
    said = json.loads(lock.read_text(encoding="utf-8")) if lock.exists() else {}
    check("the lock names the Loader and the game", (said.get("loader") or {}).get("pid") == first.proc.pid
          and (said.get("game") or {}).get("pid") == pid and said.get("folder") == str(old), str(said))
    check("with the times they began", bool((said.get("loader") or {}).get("began")) and bool((said.get("game") or {}).get("began")), str(said))
    for mod in (old, new):  # (what F5 and F9 go by, for the Loader that started it and for another mod folder's)
        known = subprocess.run([sys.executable, "-c", f"from dsloader import folderlock; print(folderlock.played_from({pid}))"], cwd=mod,
                               capture_output=True, text=True)
        check(f"{mod.name} knows the folder the game plays from", known.stdout.strip() == str((str(game), "dosbox")), known.stdout + known.stderr[-300:])
    print("  a second start, from the other folder", flush=True)
    refused(new, old, game, temp, before, ("already started or followed by", f"(process {first.proc.pid})", str(old),
                                           "close that Loader and its game first"))
    print("  the same with the lock's file read-only (#1695)", flush=True)
    lock.chmod(0o444)
    refused(new, old, game, temp, before, ("already started or followed by", f"(process {first.proc.pid})", str(old)))
    if WINDOWS:  # (read-only by its rights, as another account's is)
        lock.chmod(0o666)
        rights = subprocess.run(["icacls", str(lock), "/deny", f"{os.environ['USERNAME']}:(WD,AD,WEA,WA)"], capture_output=True)
        print("  and by its rights" if rights.returncode == 0 else "  (this drive keeps no rights)", flush=True)
        refused(new, old, game, temp, before, ("already started or followed by", f"(process {first.proc.pid})", str(old)))
        boxed(new, game, temp)
        subprocess.run(["icacls", str(lock), "/remove:d", os.environ["USERNAME"]], capture_output=True)
        if subprocess.run(["icacls", str(lock), "/deny", f"{os.environ['USERNAME']}:(R,W)"], capture_output=True).returncode == 0:
            print("  one that can't be read at all (#1704)", flush=True)
            refused(new, old, game, temp, before, ("its lock file", os.path.realpath(lock), "can't be read", "delete that file")
                    if unreadable(lock) else ("already started or followed by",))  # (exFAT keeps no rights)
            subprocess.run(["icacls", str(lock), "/remove:d", os.environ["USERNAME"]], capture_output=True)
    closed_normally(first, game, before, "a normal close")

    second = started(new, game, temp, "the other folder starts now")
    if not second:
        return
    pid = games()[0]
    kill(second.proc.pid)
    second.proc.wait()
    print("  that Loader killed, its game still on, the lock's file read-only", flush=True)
    lock.chmod(0o444)
    refused(old, new, game, temp, before, ("has closed since, is still running", f"(process {pid})", "Close that game first"))
    kill(pid)
    ends(pid)

    third = started(old, game, temp, "the game killed too: the first folder starts")
    if not third:
        return
    pid = games()[0]
    kill(pid)
    code = third.ended()
    check("the game killed: its Loader ends", code is not None)
    check("the lock is empty", empty(lock))

    fourth = started(new, game, temp, "a start after that")
    if not fourth:
        return
    pid = games()[0]
    kill(fourth.proc.pid)
    kill(pid)
    fourth.proc.wait()
    ends(pid)
    check("Loader and game both killed: a lock is left behind", lock.exists())
    fifth = started(old, game, temp, "the left lock keeps nobody out")
    if fifth:
        closed_normally(fifth, game, before, "a last normal close")


MAKE_PLAN = """
import json, sys
from pathlib import Path
from dsloader import areaset, areatest
layouts = {name: json.loads(path.read_text(encoding="utf-8")) for name, path in areaset.files("sl").items()}
print(areatest.write(sys.argv[1], "sl", layouts, "far-sands.json", (30, 30)))
"""


def area_test(mod, game, temp):
    """The area editor's "Test from here", for real: closed normally, and killed half way."""
    if GAME != "sl":
        return
    before, kept = saves(game), mod / "area-test-saves"
    marks = lambda: [p.name for p in game.rglob("obsidian-edition.area-test-*")]
    plan = subprocess.run([sys.executable, "-c", MAKE_PLAN, str(temp / "plan")], cwd=mod, capture_output=True, text=True)
    check("a plan for a test", plan.returncode == 0, plan.stderr[-600:])
    if plan.returncode:
        return
    slot = sorted(n for n in before if n.upper().endswith(".SAV"))[0]
    for end in ("closed", "held open", "killed", "copied over"):
        test = started(mod, game, temp, f"an area test, to be {end}", ("--area-test", plan.stdout.strip()))
        if not test:
            return
        check("the saves are kept, the folder marked", (kept / "saves.json").exists() and len(marks()) == 1 + (game / "cloud_saves").is_dir())
        (game / slot).write_bytes(b"the test's " + end.encode())
        (game / "SAVE10.SAV").write_bytes(b"new in the test " + end.encode())
        pids = games()
        if end == "closed":
            for pid in pids:
                close_window(pid)
            check("the game closes", bool(ends(*pids)))
            check("its Loader ends well", test.ended() == 0, test.new_log()[-300:])
        elif end == "held open":  # (saves.json, by a virus scanner say: #1754)
            with open(kept / "saves.json", "rb"):
                for pid in pids:
                    close_window(pid)
                check("the game closes", bool(ends(*pids)))
                check("its Loader ends well", test.ended() == 0, test.new_log()[-300:])
                check("the saves are back with the list held open", saves(game) == before)
                check("the list is there yet, and said to be done with", not WINDOWS or
                      (kept / "saves.json").exists() and (kept / "saves-are-back").exists())
            mine = (game / slot).read_bytes()
            (game / slot).write_bytes(b"played on")
            theirs = saves(game)
            again = started(mod, game, temp, "a start after more was played")
            if again:
                closed_normally(again, game, theirs, "a normal close")
            (game / slot).write_bytes(mine)
        else:
            kill(test.proc.pid)
            for pid in pids:
                kill(pid)
            test.proc.wait()
            ends(*pids)
            if end == "copied over":  # (another game where the tested one was)
                away = game.with_name(game.name + " away")
                game.rename(away)
                shutil.copytree(away, game, ignore=shutil.ignore_patterns("obsidian-edition*"))
                (game / slot).write_bytes(b"another campaign")
                theirs = saves(game)
                other = started(mod, game, temp, "a start with another game in its place")
                if other:
                    closed_normally(other, game, theirs, "a normal close")
                check("its saves by name", {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in
                                            (kept / "from-before" / game.name).iterdir()} == {n: h for n, h in before.items()})
                shutil.rmtree(game)
                away.rename(game)
            again = started(mod, game, temp, "the next start")
            if again:
                closed_normally(again, game, before, "a normal close")
        check("the player's saves are back", saves(game) == before)
        made = {p.read_bytes() for p in (kept / "made-in-test").iterdir()}
        check("the test's are kept", {b"the test's " + end.encode(), b"new in the test " + end.encode()} <= made)
        check("nothing left behind", not marks() and not (kept / "saves.json").exists() and not list(kept.glob("*.sav")), str(marks()))


def deny(game):
    if WINDOWS:
        subprocess.run(["icacls", str(game), "/deny", f"{os.environ['USERNAME']}:(OI)(CI)(WD,AD,WEA,WA,DC,DE)"], check=True, capture_output=True)
    else:
        game.chmod(0o555)


def allow(game):
    if WINDOWS:
        subprocess.run(["icacls", str(game), "/remove:d", os.environ["USERNAME"]], check=True, capture_output=True)
    else:
        game.chmod(0o755)


def play_read_only(old, new, game, temp):
    """No lock can be made here. Nobody may be kept from the game for that."""
    before = saves(game)
    if GAME == "rav":
        deny(game)
        try:
            loader = Loader(old, game, temp)
            code = loader.ended(200)
            check("saves that can't be made the Loader's: it ends", code == 1, f"code {code}")
            print("        it said: " + loader.words().strip().replace(str(temp), "..."), flush=True)
            check("and says so", "couldn't be made the Loader's" in loader.words())
            check("no game started, saves as they were", not games() and saves(game) == before)
            if code is None:
                kill(loader.proc.pid)
                return
        finally:
            allow(game)
        first = started(old, game, temp, "written once")
        if not first:
            return
        before = saves(game)
        closed_normally(first, game, before, "a normal close")
        print("  the folder read-only again", flush=True)
    deny(game)
    try:
        try:
            (game / "try.txt").write_text("x")
            check("the folder can't be written", False)
        except OSError:
            check("the folder can't be written", True)
        first = started(old, game, temp, "a normal start")
        if first:
            check("no lock, and no word of one", not (game / NAME).exists() and "lock" not in first.words().lower())
            closed_normally(first, game, before, "a normal close")
            second = started(new, game, temp, "the other folder starts too")
            if second:
                closed_normally(second, game, before, "a normal close")
    finally:
        allow(game)
    print("  a lock file left behind that is itself read-only", flush=True)
    (game / NAME).write_text("{}")
    (game / NAME).chmod(0o444)
    third = started(old, game, temp, "a normal start")
    if third:
        for pid in games():
            close_window(pid)
        check("a normal close", third.ended() == 0)
    check("and that file is empty, or as it was", empty(game / NAME) or (game / NAME).read_text() == "{}")


def main():
    global GAME
    stock, GAME, save, places = Path(sys.argv[1]).resolve(), sys.argv[2], Path(sys.argv[3]).resolve(), sys.argv[4:]
    if games():
        sys.exit("a DOSBox already runs here")
    temp = Path(tempfile.mkdtemp())
    (temp / "hook").mkdir()
    (temp / "hook" / "sitecustomize.py").write_text(QUIET)
    mods = [temp / "Obsidian Edition old", temp / "Obsidian Edition new"]
    for mod in mods:
        shutil.copytree(".", mod, ignore=shutil.ignore_patterns("tests", "__pycache__", "settings.json", "manual"))
        (mod / "settings.json").write_text(json.dumps({"game_dir": str(stock / "sl"), "wotr_dir": str(stock / "rav"),
                                                       "autosave": False, "quick_save": False}))
    for place in places:
        name, _, where = place.partition("=")
        game = Path(where) / f"Dark Sun {GAME} {name}"
        shutil.copytree(stock / GAME, game)
        for path in save.iterdir():
            shutil.copy(path, game / path.name.upper())
        print(f"{GAME}, {name} ({Path(where).anchor}), {len(saves(game))} saves", flush=True)
        try:
            if name != "area-test":  # (that step alone)
                (play_read_only if name == "read-only" else play)(*mods, game, temp)
            if name in ("own", "area-test"):
                area_test(mods[0], game, temp)
        finally:
            for pid in games():  # (none ran when this began: they are this test's)
                kill(pid)
            time.sleep(1)
    print("FAILED: " + "; ".join(FAILED) if FAILED else "all as it should be")
    sys.exit(bool(FAILED))


if __name__ == "__main__":
    main()
