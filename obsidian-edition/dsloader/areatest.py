"""Start the game with the party going straight to a square of a map being made ("Test from here").

The editor writes a plan: a folder with every map of the game, and test.json with the square, the hour
and the story flags. `python -m dsloader play --area-test PLAN` starts the game with those maps. Once a
save is loaded, the party's next step runs a script that sets the flags and moves it to the square, as
a door does, so the map's own entry scenes run. Saves made in a test are not kept: a normal start can
lack the map they stand on.
"""
import hashlib
import json
import os
import re
import secrets
import shutil
import struct
from contextlib import nullcontext
from pathlib import Path

from . import areas, areaset, areastory, game, gff, gpl, kalzith, ownsaves, ravager
from .files import find_file

PLAN = "test.json"
START = 1  # (past the script's first byte, 19h)
DEFAULT_HOUR = 12
RECORDS = {"sl": 0x42CC, "wotr": 0x40C0}  # DS: the far pointer to the triggers' records
HEADS = {"sl": 0x377E, "wotr": 0x3C10}  # their lists' segment, from the load segment
BOXES, FREE = 0x09, 0x30 + 0x32D  # the box list's head and the free list's, in that segment
SIZE, PLACE, NEXT, NONE = 13, 4, 0x0B, 0xFFFF  # (a record; its column and row; the next one)
ROUND = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1))
# The player's saves while a test runs, on the disk too: a Loader ended before its test (a power cut) leaves
# them here, and the next one puts them back (recover, #1469).
KEPT = Path(__file__).resolve().parent.parent / "area-test-saves"
LIST = "saves.json"  # (written last: without it a copy is not whole)
FROM_TEST = "made-in-test"
BEFORE = "from-before"  # (in KEPT: the saves by their names, for a player who has to put them back)
MARK = "obsidian-edition.area-test"  # (in the game's folder while its saves wait here: it goes where the game goes)
# (a save's own files, in the game's folder and GOG's cloud_saves)
CHARACTERS = "charsave.gff"


def choices(layout, game_name):
    """The story flags a test can switch on, by name: not the ones an encounter or the clock keeps."""
    kept = {encounter[key] for encounter in areastory.encounters(layout) for key in areaset.ENCOUNTER
            if key in encounter and key != "repeat_after"}
    kept |= clock_flags(layout)
    flags = {**layout.get("flags", {}), **areastory.shared_flags(game_name, layout)}
    return sorted(name for name in flags if name not in kept and not name.startswith("Finds "))


def clock_flags(layout):
    return {layout[key] for key in ("night flag", "starlight flag") if key in layout}


def words(layout, game_name, on):
    """{saved number: its value} with the flags named in ON set and the map's others cleared, its
    counters and encounters too: the map as on a first visit, but for ON."""
    flags = {**areastory.shared_flags(game_name, layout), **layout.get("flags", {})}
    unknown = set(on) - set(flags)
    if unknown:
        raise ValueError("No such flag: " + ", ".join(sorted(unknown)))
    values = {word: 0 for name, value in layout.get("counters", {}).items() for word in areastory.spans(value, name)}
    for name, place in flags.items():
        if name in clock_flags(layout):
            continue
        word, bit = areastory.location(place)
        for part in areastory.spans(place):
            values.setdefault(part, 0)
        if name in on:
            values[word] |= 1 << (bit or 0)
    return values


def script(area, square, values):
    """Set the saved numbers, then move the party (5Eh) and exit."""
    x, y = square
    code = b""
    for word, value in sorted(values.items()):
        kind, n, shift = areastory.place(word, 0)
        if kind == areastory.LONG:  # (its other half may be another map's)
            new = ("expr", ["(", ("var", kind | 0x80, n), "&", gpl.dword(~(0xFFFF << shift)), ")", "|", gpl.dword(value << shift)])
        else:
            new = ("n", value - 0x10000 if value > 0x7FFF else value)
        code += gpl.encode_op((0x16, [new, ("var", kind, n)]))
    return b"\x19" + code + areas._command(0x5E, gpl.PARTY, area, x, y, 0) + b"\x31"


def write(folder, game_name, layouts, file, square, hour=DEFAULT_HOUR, on=()):
    """The plan for a test of LAYOUTS[FILE] in FOLDER; its test.json's path."""
    layout = layouts[file]
    areas.square(*square)
    areas.number(hour, 0, 23)
    maps = Path(folder, "areas", game_name)
    maps.mkdir(parents=True, exist_ok=True)
    for old in maps.glob("*.json"):
        old.unlink()
    for name, other in layouts.items():
        if name == file or other["area"] != layout["area"]:
            (maps / name).write_text(json.dumps(other), encoding="utf-8")
    path = Path(folder, PLAN)
    path.write_text(json.dumps({"game": game_name, "file": file, "area": layout["area"], "square": list(square),
                                "hour": hour, "on": list(on)}), encoding="utf-8")
    return path


def ring(col, row):
    """The squares round (COL, ROW), always as many: by the map's edge the spare ones share a square."""
    squares = [(col + dx, row + dy) for dx, dy in ROUND
               if 0 <= col + dx < areas.COLS and 0 <= row + dy < areas.ROWS]
    return squares + squares[:1] * (len(ROUND) - len(squares))


class Test:
    """The test this Loader was started for: its script put in the game's copy, then its step waited for."""
    def __init__(self, path):
        path = Path(path)
        plan = json.loads(path.read_text(encoding="utf-8"))
        self.game, self.area, self.square = plan["game"], plan["area"], plan["square"]
        self.hour, self.file = plan["hour"], plan["file"]
        areas.LAYOUTS = path.parent / "areas"  # (shared flags and saved numbers are looked up there too)
        layout = json.loads((areas.LAYOUTS / self.game / self.file).read_text(encoding="utf-8"))
        self.values = words(layout, self.game, plan["on"])
        self.number = None  # the script's
        self.clock = None  # the game's, as last seen: it goes back when a save is loaded
        self.moved = False
        self.last = None  # the leader's square at the last pass
        self.saves, self.kept, self.mark = None, False, None

    def install(self, dos):
        """The test's script at the end of the copy the start has just made (areas.install)."""
        marker = Path(dos) / (self.game + "-areas.json")
        if not marker.exists() or str(self.area) not in map(str, json.loads(marker.read_text())):
            areas.LEFT_OUT.append(f"the test (its map, {self.file}, could not be built)")
            return
        path = Path(dos) / (ravager.SCRIPT_COPY if self.game == "wotr" else kalzith.SCRIPTS_FILE)
        raw = path.read_bytes()
        chunks = gff.read_gff(raw)
        self.number = 1 + max(n for kind, n in chunks if kind == "GPL ")
        chunks["GPL ", self.number] = script(self.area, self.square, self.values)
        gff.write_atomic(str(path), gff.write_gff(raw, chunks))

    def keep_saves(self, folder):
        """Remember the player's saves. Those made in the test go when it ends (restore_saves)."""
        from . import launch
        own = ownsaves.folder(str(folder))
        # (Dark Sun Recompiled with a folder of the saves' own writes nowhere else: the game folder's saves are
        # left alone, for another Loader may be playing from them meanwhile)
        folders = [] if own and launch.STARTED else [Path(folder)]
        cloud = find_file(str(folder), "cloud_saves")
        if folders and cloud:
            folders.append(Path(cloud))
        if own:  # (made now: what the game folder has isn't the test's)
            folders.append(Path(ownsaves.bring(str(folder))))
        # (their times too: the quick saves go by them, #1471)
        self.saves = {path: (path.read_bytes(), path.stat().st_mtime_ns) for path in _saves(folders)}
        self.folders = folders
        try:
            self.mark = _keep(self.saves, folders, self.game)
            self.kept = True
        except OSError:
            pass  # (no room or a folder that can't be written: they are still put back when the test ends)

    def restore_saves(self):
        if self.saves is None:
            return
        _put_back(self.saves, self.folders)
        self.saves = None
        if self.kept:  # (never another test's, still to be put back)
            _forget(self.folders, self.mark)
            self.kept = False

    def watch(self, log):
        """A pass of the dice log, with a game loaded: the eight squares round the leader made to run the
        script, once for each save loaded. They follow the leader, once still, to another square:
        a party spreads out after a load, or walks off before they are put."""
        gd = log.game
        if gd is None or self.number is None:
            return
        clock = gd.game_time()
        col, row = gd.leader_square()  # (the member walking in front, whose step alone sets such a box off)
        if clock is None or not gd.region() or not (0 < col < areas.COLS and 0 < row < areas.ROWS) or gd.in_combat():
            return
        if self.clock is not None and clock < self.clock:
            self.moved = False
        self.clock = clock
        still, self.last = self.last == (col, row), (col, row)
        records, heads = self._places(gd)
        boxes = self._boxes(gd, records, heads)
        if boxes and still:  # (put, not stepped on yet; never moved from under a step)
            self._follow(log, gd, boxes, col, row)
        if self.moved or boxes:
            return
        if self._put(log, gd, records, heads, col, row):
            self.clock = self._set_hour(log, gd, clock)
            self.moved = True

    def _places(self, gd):
        off, seg = struct.unpack("<HH", gd.guest.read(gd.ds * 16 + RECORDS[self.game], 4))
        return seg * 16 + off, (gd.load_seg + HEADS[self.game]) * 16

    def _word(self, gd, at):
        return struct.unpack("<H", gd.guest.read(at, 2))[0]

    def _boxes(self, gd, records, heads):
        """Where the records of the test's boxes on the map are."""
        n, found = self._word(gd, heads + BOXES), []
        for _ in range(512):
            if n == NONE:
                break
            row = gd.guest.read(records + n * SIZE, SIZE)
            if struct.unpack_from("<H", row, 2)[0] == self.number:
                found.append(records + n * SIZE)
            n = struct.unpack_from("<H", row, NEXT)[0]
        return found

    def _follow(self, log, gd, boxes, col, row):
        """The boxes moved to the squares round (COL, ROW), if they are round another."""
        squares = ring(col, row)
        if {struct.unpack("<hh", gd.guest.read(at + PLACE, 4)) for at in boxes} == set(squares):
            return
        with _writable(log, [(at + PLACE, 4) for at in boxes]):
            for at, square in zip(boxes, squares):
                gd.guest.write(at + PLACE, struct.pack("<hh", *square))

    def _put(self, log, gd, records, heads, col, row):
        for x, y in ring(col, row):
            n = self._word(gd, heads + FREE)
            if n == NONE:
                return False
            at = records + n * SIZE
            following = gd.guest.read(at + NEXT, 2)
            box = struct.pack("<hhhhBBBH", START, self.number, x, y, 1, 1, 0, self._word(gd, heads + BOXES))
            with _writable(log, [(at, SIZE), (heads + FREE, 2), (heads + BOXES, 2)]):
                gd.guest.write(heads + FREE, following)
                gd.guest.write(at, box)
                gd.guest.write(heads + BOXES, struct.pack("<H", n))
        return True

    def _set_hour(self, log, gd, clock):
        """The clock moved on to the test's hour, and the maps' night flags with it."""
        ahead = (self.hour * 3600 - (clock + game.CLOCK_START) % game.DAY) % game.DAY
        clock += ahead
        scale = gd.guest.read(gd.ds * 16 + game.GAME_TIME_SCALE, 1)[0]
        at = game.far_pointer(gd.guest, gd.ds, game.GAME_TIME_PTR)
        with _writable(log, [(at, 4)]):
            gd.guest.write(at, struct.pack("<i", clock * scale))
        return clock


def _writable(log, ranges):
    return log._writable(ranges) if hasattr(log, "_writable") else nullcontext()


def _is_save(path):
    """However its name is spelt: on Linux too the game and the Loader find Save01.Sav."""
    return path.suffix.lower() == ".sav" or path.name.lower() == CHARACTERS


def _saves(folders):
    return sorted(path for folder in folders for path in folder.iterdir() if _is_save(path) and path.is_file())


def _keep(saves, folders, game_name):
    """SAVES ({file: (its bytes, its time)}) of FOLDERS copied to KEPT, for GAME_NAME ("sl" or "wotr");
    FileExistsError over a copy that still waits. Returns the test's mark."""
    if pending():
        raise FileExistsError(str(KEPT / LIST))
    KEPT.mkdir(exist_ok=True)
    mark = secrets.token_hex(16)
    rows, marked = [], []
    for n, (path, (data, when)) in enumerate(saves.items()):
        gff.write_atomic(str(KEPT / f"{n}.sav"), data)
        rows.append([str(path.absolute()), when, hashlib.sha256(data).hexdigest()])
    places = {_game_folder(folder) for folder in folders}
    try:
        for folder in places:
            try:
                gff.write_atomic(str(_mark_in(folder, mark)), mark.encode())
                marked.append(str(folder.absolute()))
            except OSError:
                pass  # (a folder that can't be written: its saves can't change either, _is_it)
        gff.write_atomic(str(KEPT / LIST), json.dumps({"game": game_name, "mark": mark, "marked": marked,
                                                       "folders": [str(f.absolute()) for f in folders], "saves": rows}).encode())
    except BaseException:
        _unmark(places, mark)
        raise
    return mark


def _mark_in(folder, mark):
    """The file that marks FOLDER as the one of the test MARK: each test's its own, for two mod folders may each
    have one that was cut short."""
    return folder / f"{MARK}-{mark[:8]}"


def _unmark(places, mark):
    for folder in places if mark else ():
        try:
            _mark_in(folder, mark).unlink(missing_ok=True)
        except OSError:
            pass


def pending():
    """Whether KEPT holds the saves of a test that aren't back yet: in either game, there is one copy."""
    return (KEPT / LIST).exists()


def _put_back(saves, folders, aside=None):
    """FOLDERS with SAVES and no others. ASIDE: a folder that takes what was there instead (none lost)."""
    for path in _saves(folders):
        want = saves.get(path)
        if want and path.read_bytes() == want[0]:
            continue
        if aside:
            aside.mkdir(parents=True, exist_ok=True)
            n = 0
            while (to := aside / (f"{n}-" * bool(n) + path.name)).exists():
                n += 1
            shutil.copy2(path, to)
        if not want:
            path.unlink(missing_ok=True)
    for path, (data, when) in saves.items():
        if not path.exists() or path.read_bytes() != data:
            gff.write_save(str(path), data)
        if when is not None and path.stat().st_mtime_ns != when:
            os.utime(path, ns=(when, when))


def _forget(folders, mark):
    """The copy in KEPT and the MARK in FOLDERS taken away: its list first, so a part of it is never put back."""
    try:
        (KEPT / LIST).unlink(missing_ok=True)
        shutil.rmtree(KEPT / BEFORE, ignore_errors=True)
        for path in KEPT.glob("*.sav"):
            path.unlink()
        KEPT.rmdir()
    except OSError:
        pass  # (made-in-test in it, or a file held: without its list the rest does nothing)
    _unmark({_game_folder(folder) for folder in folders}, mark)


def _game_folder(folder):
    """The game's folder that FOLDER, one with saves, belongs to: its own or, for GOG's cloud_saves, the one it is
    in. A folder of the saves' own (ownsaves) stands for itself."""
    return folder.parent if folder.name.lower() == ownsaves.CLOUD_SAVES else folder


def _holds_saves(folder):
    """Whether FOLDER is one the Loader keeps a game's saves in. The list in KEPT may be damaged, or have come with
    somebody else's copy of the mod: nothing is written or taken away anywhere else."""
    if not folder.is_dir():
        return False
    return folder.name in ownsaves.NAMES or find_file(str(_game_folder(folder)), "DSUN.EXE") is not None


class Another(ValueError):
    """The folder of the test holds another copy of the game now, as far as can be told."""


def _marked(folder, mark):
    return bool(mark) and _bytes(_mark_in(_game_folder(folder), mark)) == mark.encode()


def _is_it(folder, listed, saves):
    """Whether FOLDER, on the test's list, still holds the game that was tested. Another may stand there since (a
    drive's letter another disk's now, the game installed again: #1703): the test's mark tells. A folder that
    couldn't take one couldn't have its saves changed either: they are all as they were, or not this game's. A
    list from before 2.22.0 has no marks: a save as it was before the test has to do."""
    if not _holds_saves(folder):
        return False
    if str(_game_folder(folder)) in listed.get("marked", ()):
        return _marked(folder, listed.get("mark"))
    mine = {path: data for path, (data, _) in saves.items() if path.parent == folder}
    if "mark" in listed:
        return {path: _bytes(path) for path in _saves([folder])} == mine
    slots = [path for path in mine if path.suffix.lower() == ".sav"]
    return not slots or any(_bytes(path) == mine[path] for path in slots)


def _moved(folders, game_name, mark):
    """{one of FOLDERS: where it is now} for a game moved since its test, found where the Loader finds it now. A
    folder there without the test's MARK is left out: the drive with the game may only be away, and this may be
    another copy, with saves of its own (one save alike proves nothing: a slot copied or synced, #1696)."""
    from . import launch
    sl = launch.find_game_dir()
    now = ravager.find_dir(sl) if game_name == "wotr" else sl if game_name == "sl" else None
    if not now:
        return {}
    places = {}
    for folder in folders:
        if folder.name in ownsaves.NAMES:
            to = ownsaves.folder(now)
        else:
            to = now if _game_folder(folder) == folder else find_file(now, ownsaves.CLOUD_SAVES)
        if to and _marked(Path(to), mark):
            places[folder] = Path(to)
    return places


def _bytes(path):
    try:
        return path.read_bytes()
    except OSError:
        return None


def _checked(listed, saves):
    """(SAVES, the folders) of the list in KEPT as they may be put back, each where it is now. Raises ValueError
    for a list that names anything but saves in the games' own folders."""
    folders = [Path(name) for name in listed["folders"]]
    for path in saves:
        if path.parent not in folders or not _is_save(path):
            raise ValueError(f"{path} is no save in the game's folder")
    missing = [folder for folder in folders if not _is_it(folder, listed, saves)]
    if missing:
        places = {folder: folder for folder in folders if folder not in missing}
        places.update(_moved(missing, listed.get("game"), listed.get("mark")))
        lost = [folder for folder in missing if folder not in places or not _holds_saves(places[folder])]
        needed = [folder for folder in lost if folder == _game_folder(folder) or any(path.parent == folder for path in saves)]
        if any(map(_holds_saves, needed)):
            raise Another(f"another copy of the game seems to be in {next(filter(_holds_saves, needed))} now")
        if needed:
            raise ValueError(f"{needed[0]} isn't there, or isn't a Dark Sun game's folder")
        folders = [places[folder] for folder in folders if folder not in lost]
        saves = {places[path.parent] / path.name: kept for path, kept in saves.items()}
    for path in (*saves, *_saves(folders)):  # (a link may lead anywhere)
        if path.is_symlink() and not _is_save(Path(os.path.realpath(path))):
            raise ValueError(f"{path} leads to a file that is no save")
    return saves, folders


def _date(when):
    """A listed time as os.utime takes it, or None for one it can't: the save counts, not its date."""
    return when if type(when) is int and 0 <= when < 1 << 63 else None


def _by_name(saves):
    """SAVES in KEPT's from-before under their own names, for a player to put back by hand. False if they can't be."""
    try:
        for path, (data, when) in saves.items():
            folder = KEPT / BEFORE / (path.parent.name if path.parent.name not in ("", "..") else "saves")
            to = folder / path.name
            if _is_save(path) and _bytes(to) != data:
                folder.mkdir(parents=True, exist_ok=True)
                gff.write_atomic(str(to), data)
                if when is not None:
                    os.utime(to, ns=(when, when))
    except OSError:
        return False
    return True


def recover():
    """The saves of a test whose Loader ended before it could put them back, put back now, with the game closed
    (launch.launch, the Loader's window). A line that says so, or None with nothing to do. The saves they
    replace are kept in KEPT's made-in-test: the player may have gone on from one."""
    if CURRENT and CURRENT.saves is not None:
        return None
    if not pending():
        return None
    try:
        listed = json.loads((KEPT / LIST).read_text(encoding="utf-8"))
        saves = {}
        for n, (name, when, *whole) in enumerate(listed["saves"]):
            data = (KEPT / f"{n}.sav").read_bytes()
            if whole and whole[0] != hashlib.sha256(data).hexdigest():  # (cut off, by a power cut perhaps)
                raise ValueError(f"{n}.sav, {name}, isn't whole")
            saves[Path(name)] = data, _date(when)
        [Path(name) for name in listed["folders"]]
        mark = listed.get("mark")
        if not (mark is None or isinstance(mark, str) and re.fullmatch("[0-9a-f]{32}", mark)):
            raise ValueError("its mark")
    except (OSError, ValueError, KeyError, TypeError) as e:  # (one of the listed saves gone too, #1519)
        return f"The saves kept from an area test in {KEPT} can't be read ({e}). Nothing was changed."
    from . import folderlock, launch
    kept = saves
    try:
        saves, folders = _checked(listed, saves)
        with folderlock.held({str(_game_folder(folder)) for folder in folders}, "a Loader putting saves back"):
            _put_back(saves, folders, KEPT / FROM_TEST)
    except (OSError, ValueError, TypeError, launch.GameBusy) as e:
        line = f"The last area test ended early, and your saves from before it couldn't be put back ({e}). "
        if isinstance(e, Another) and _by_name(kept):
            return line + (f"They are kept in {KEPT / BEFORE}, and the next start tries again. If it is the same game, "
                           f"installed again, copy them into its folder yourself, then delete {KEPT / LIST}.")
        return line + f"They are kept in {KEPT}, and the next start tries again."
    _forget(folders, mark)
    line = "The last area test ended early. Your saves from before it are back."
    if (KEPT / FROM_TEST).is_dir():
        line += f" The ones made since are in {KEPT / FROM_TEST}."
    return line


CURRENT = None  # the Test of this run


def begin(path):
    global CURRENT
    CURRENT = Test(path)
    return CURRENT
