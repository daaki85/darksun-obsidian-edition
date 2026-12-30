"""Start the game with the party going straight to a square of a map being made ("Test from here").

The editor writes a plan: a folder with every map of the game, and test.json with the square, the hour
and the story flags. `python -m dsloader play --area-test PLAN` starts the game with those maps. Once a
save is loaded, the party's next step runs a script that sets the flags and moves it to the square, as
a door does, so the map's own entry scenes run. Saves made in a test don't stay with the player's: a normal start can
lack the map they stand on.

The player's saves meanwhile (DEVELOPMENT-INTERNALS.md, "Whose a save is", has the rules): copied to KEPT before
the game starts, or it doesn't start; every folder they are really in marked as this test's; put back as the test
ends, or by a later start (recover), in the same way. Nothing is written or taken away in a folder without the
test's mark and without its lock held, and whatever is there instead is copied to made-in-test first.
"""
import contextlib
import hashlib
import itertools
import json
import os
import re
import secrets
import stat
import struct
import time
from pathlib import Path

from . import areas, areaset, areastory, game, gff, gpl, kalzith, look, ownsaves, ravager
from .files import find_file

PLAN = "test.json"
START = 1  # (past the script's first byte, 19h)
DEFAULT_HOUR = 12
RECORDS = {"sl": 0x42CC, "wotr": 0x40C0}  # DS: the far pointer to the triggers' records
HEADS = {"sl": 0x377E, "wotr": 0x3C10}  # their lists' segment, from the load segment
BOXES, FREE = 0x09, 0x30 + 0x32D  # the box list's head and the free list's, in that segment
SIZE, PLACE, NEXT, NONE = 13, 4, 0x0B, 0xFFFF  # (a record; its column and row; the next one)
RUN, ARRIVED = 1, 2  # Test.ran, a saved number: left by the test's script, then by the watch, for a save made after
ROUND = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1))
# The player's saves while a test runs, on the disk too: a Loader ended before its test (a power cut) leaves
# them here, and the next one puts them back (recover, #1469).
KEPT = Path(__file__).resolve().parent.parent / "area-test-saves"
LIST = "saves.json"  # (written last: without it a copy is not whole)
BACK = "saves-are-back"  # (written once all of LIST's are back: LIST itself may be held open, #1754)
FROM_TEST = "made-in-test"
BEFORE = "from-before"  # (in KEPT: the saves by their names, for a player who has to put them back)
MARK = "obsidian-edition.area-test"  # (in each folder of saves while they wait here: it goes where the folder goes)
MARKED = re.compile(re.escape(MARK) + "-[0-9a-f]{8}")  # (a mark's whole name: _mark_in's. Not one a stop left half written)
NOT_BEGUN = b"\nnot begun"  # (a mark's end until the saves are all kept: those in its folder are the player's yet)
UNLISTED = "from-an-earlier-test"  # (in KEPT: copies found there with no list, moved out of the next test's way)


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


def unused(chunks, game_name, taken):
    """A saved number that no script in CHUNKS, no map, no part of the Loader and none of TAKEN has, or None."""
    scripts = [data for (kind, _), data in chunks.items() if kind in gpl.SCRIPT_TYPES]
    fields = next((data[gpl.FIELD_TYPES_AT:] for (kind, _), data in chunks.items() if kind == "GPLX"), b"")
    used = {n for data in scripts for kind, n in areastory.variables(gpl.decode(data, fields)) if kind == areastory.NUMBER}
    left = (areastory.POOLS[game_name] - set(areastory.CLOCK_WORDS[game_name].values()) - used - set(taken)
            - set(areastory.reservations(game_name)))
    return max(left, default=None)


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
        self.ran = None  # the saved number that the script makes RUN
        self.clock = None  # the game's, as last seen: it goes back when a save is loaded
        self.moved = False
        self.last = None  # the leader's square at the last pass
        self.kept = False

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
        self.ran = unused(chunks, self.game, self.values)
        told = {} if self.ran is None else {self.ran: RUN}
        chunks["GPL ", self.number] = script(self.area, self.square, {**self.values, **told})
        gff.write_atomic(str(path), gff.write_gff(raw, chunks))

    def keep_saves(self, folder):
        """The player's saves kept, just before the game in FOLDER starts, its files made (launch's GO_ON). True;
        OSError or ValueError if they can't be: then no test may start. Again: nothing more."""
        if self.kept:
            return True
        from . import folderlock
        folder = os.path.abspath(folder)  # (as launch.launch takes the locks)
        ownsaves.bring(folder)  # (made now: what the game folder has isn't the test's)
        # (Dark Sun Recompiled with a folder of the saves' own writes nowhere else: the game folder's saves are
        # left alone, for another Loader may be playing from them meanwhile)
        folders = {}
        for name in folderlock.PLAYED.get(folder) or ownsaves.played(folder, True):
            folders.setdefault(look.real(name), Path(name))
        _keep(list(folders.values()), self.game)
        self.kept = True
        return True

    def restore_saves(self):
        """The test over: the player's saves back. A line for the player if they couldn't be, or None."""
        if not self.kept:
            return None
        self.kept = False
        done, line = _bring_back("The area test has ended")
        return None if done else line

    def watch(self, log):
        """A pass of the dice log, with a game loaded: the eight squares round the leader made to run the
        script, once for each save loaded. They follow the leader, once still, to another square:
        a party spreads out after a load, or walks off before they are put. Once the script has run they are
        taken away: a move to another map drops them, but one on the same map leaves them, and they would send the
        party back at every step (#1937). A save made after that has ARRIVED in it, and the party stays where it was."""
        gd = log.game
        if gd is None or self.number is None:
            return
        told = gd.number(self.ran) if self.ran is not None and gd.region() else 0
        if told in (RUN, ARRIVED):
            self._take(log, gd, *self._places(gd))  # (ARRIVED: put as this save was being loaded)
            if told == RUN:
                at = game.numbers_pointer(gd) + 2 * self.ran
                with _writable(log, [(at, 2)]):
                    gd.guest.write(at, struct.pack("<H", ARRIVED))
            self.clock, self.moved = gd.game_time(), True
            return
        clock = gd.game_time()
        col, row = gd.leader_square()  # (the member walking in front, whose step alone sets such a box off)
        if clock is None or not gd.region() or not (0 < col < areas.COLS and 0 < row < areas.ROWS) or gd.in_combat():
            return
        if self.ran is not None or self.clock is not None and clock < self.clock:
            self.moved = False  # (a save from before the test, whatever its hour)
        self.clock = clock
        still, self.last = self.last == (col, row), (col, row)
        records, heads = self._places(gd)
        boxes = self._boxes(gd, records, heads)
        if boxes and still:  # (put, not stepped on yet; never moved from under a step)
            self._follow(log, gd, boxes, col, row)
        if self.moved or boxes:
            return
        if self.ran is None and gd.region() == self.area:
            return  # (every number is taken: nothing would tell when to take the boxes away. The party stays)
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

    def _take(self, log, gd, records, heads):
        """The test's boxes off the map's list, their records free again."""
        link = heads + BOXES  # (where the number of the record looked at stands)
        for _ in range(512):
            n = self._word(gd, link)
            if n == NONE:
                break
            at = records + n * SIZE
            if self._word(gd, at + 2) != self.number:
                link = at + NEXT
                continue
            with _writable(log, [(link, 2), (at + NEXT, 2), (heads + FREE, 2)]):
                gd.guest.write(link, gd.guest.read(at + NEXT, 2))
                gd.guest.write(at + NEXT, gd.guest.read(heads + FREE, 2))
                gd.guest.write(heads + FREE, struct.pack("<H", n))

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
    return log._writable(ranges) if hasattr(log, "_writable") else contextlib.nullcontext()


def _is_save(path):
    return ownsaves.is_save(path.name)


def _saves(folders):
    return sorted(path for folder in folders for path in folder.iterdir() if _is_save(path) and _is_file(path))


def _is_file(path):
    """Whether PATH is there and a file. OSError where that can't be told: pathlib's is_file says no then, and a save
    would count as none."""
    there = look.found(str(path))
    return there is not None and stat.S_ISREG(there.st_mode)


def _leads(path):
    """The file a linked slot really is, or None for a file of its own."""
    return Path(look.real(str(path))) if look.is_link(str(path)) else None


def _testable(folders):
    """ValueError for a slot in FOLDERS whose save the game would change in a place that isn't kept: one that leads to
    no save, or to a file that isn't there now (its drive may be back before the test ends), or a file with a second
    name in another folder, as the game writes in place. For two that are one slot to the game too: with one of them
    gone after the test, nothing says which."""
    slots = {}
    for path in (path for folder in folders for path in folder.iterdir() if _is_save(path)):
        if (other := slots.setdefault((path.parent, path.name.upper()), path)) != path:
            raise ValueError(f"{other} and {path.name} are one save to the game. Move one of them to a folder outside the game's")
        real = _leads(path)
        if real and not _is_save(real):
            raise ValueError(f"{path} leads to {real}, which is no save")
        if real and not _is_file(real):
            raise ValueError(f"{path} leads to {real}, which isn't there")
        if _is_file(path) and os.stat(path).st_nlink > 1:
            raise ValueError(f"{path} is one file with a save somewhere else on the disk, which the test would change too")


def tests_in(folder):
    """The tests whose saves FOLDER has now, the player's kept somewhere else: {the mark's file: that place}. A mark
    says where in its second line. One left by a test that is over, or that never began, counts for nothing; one whose copy
    of the mod can't be found (on another drive, or deleted) does, unless it says that the test hadn't begun."""
    out = {}
    for name in look.names(str(folder)) or ():
        if MARKED.fullmatch(name):
            path = Path(folder, name)
            mark, _, words = path.read_bytes().partition(b"\n")
            begun = not words.endswith(NOT_BEGUN)
            home = os.fsdecode(words if begun else words[:-len(NOT_BEGUN)])
            if home != str(KEPT) and pending() and _listed_mark(KEPT) == mark:
                home = str(KEPT)  # (this copy of the mod was moved, or given another name, since)
            # (the place alone gone, and its copy of the mod there: its saves were all put back, or the player took it away)
            known = home and (home == str(KEPT) or look.is_folder(home) or look.is_folder(os.path.dirname(home)))
            if _waits(Path(home), mark) if known else begun:
                out[path] = home
    return out


def _waits(home, mark):
    """Whether HOME, a copy of the mod's KEPT, holds the saves of the test MARK still: it may have another test's, of the
    other game, and one stopped right after its list was written has marks that say it hadn't begun."""
    return pending(home) and _listed_mark(home) in (mark, None)  # (None: it can't be told)


def _listed_mark(home):
    """The mark of the test whose list is in HOME, or None where there is none that can be read."""
    try:
        return json.loads((home / LIST).read_bytes())["mark"].encode()
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None


def unfinished(folders):
    """Whether one of FOLDERS has the saves of a test of this copy of the mod still, or may have: the player's own aren't
    back, and what a game saves there now would be taken for the test's when they are."""
    if not pending():
        return False
    try:
        return any(home == str(KEPT) for folder in _with_led(folders) for home in tests_in(folder).values())
    except OSError:
        return True


def told_of_others(folders):
    """A line for the player where another copy of the mod has a test's saves in one of FOLDERS still, or in a folder
    that a slot there leads to; else None."""
    for folder in _with_led(folders):
        for mark, home in tests_in(folder).items():
            if home != str(KEPT):
                return (f"An area test in another copy of the mod isn't over. The saves in {folder} are that test's, and "
                        f"yours are in {home or 'its area-test-saves folder'}. Start the game once with that copy, and it puts "
                        f"them back. If that copy is gone, delete {mark}, and the saves here count as yours")
    return None


def _with_led(folders):
    """FOLDERS, and those that the linked slots in them are really in."""
    led = [Path(look.real(str(path))).parent for folder in folders for name in look.names(str(folder)) or ()
           if ownsaves.is_save(name) and look.is_link(str(path := Path(folder, name)))]
    return list(dict.fromkeys([*map(Path, folders), *led]))


def _keep(folders, game_name):
    """The saves of FOLDERS copied to KEPT, for GAME_NAME ("sl" or "wotr"); FileExistsError over a copy that still
    waits. The folders are marked first and looked at again last, so the copies are of what has the marks. A stop on
    the way leaves no list, and the saves as they are: the test hasn't started. The copies are read back last, as the
    test's end will read them: a disk or a virus scanner may have spoiled one."""
    from . import launch
    if pending():
        raise FileExistsError(f"The saves in {KEPT} are from before an earlier area test, and they aren't back yet")
    _tidy()
    if line := told_of_others(folders):
        raise ValueError(line)
    _testable(folders)
    links = {path: real for path in _saves(folders) if (real := _leads(path))}
    gff.make_folder(str(KEPT))
    _set_aside_unlisted()
    mark, rows, marked = secrets.token_hex(16), [], []
    words = mark.encode() + b"\n" + os.fsencode(KEPT)
    try:
        for folder in dict.fromkeys([*folders, *(real.parent for real in links.values())]):
            try:
                gff.write_atomic(str(_mark_in(folder, mark)), words + NOT_BEGUN)
                marked.append(folder)
            except OSError:
                if launch._can_change(str(folder)):
                    raise  # (no telling it from another's afterwards. Where nothing can be changed, nothing will be)
        saves = _saves(folders)
        whole = ownsaves.settled(map(str, saves))  # (one being written would be kept in part)
        for path in saves:
            if str(path) not in whole:
                raise OSError(f"{path} is being changed by another program")
        for n, path in enumerate(saves):
            data, when = whole[str(path)]
            gff.write_new(str(KEPT / f"{n}.sav"), data)
            rows.append([str(path.absolute()), when, hashlib.sha256(data).hexdigest(),
                         str(links[path]) if path in links else None])
        now = {str(path.absolute()): (hashlib.sha256(path.read_bytes()).hexdigest(), _leads(path)) for path in _saves(folders)}
        if not all(_marked(folder, mark) for folder in marked) or now != {
                name: (whole, Path(real) if real else None) for name, _, whole, real in rows}:
            raise OSError("the saves are being changed by another program")
        listed = {"game": game_name, "mark": mark, "folders": [str(f.absolute()) for f in folders],
                  "unmarked": [str(f.absolute()) for f in folders if f not in marked], "saves": rows}
        gff.write_atomic(str(KEPT / LIST), json.dumps({**listed, "whole": _digest(listed)}).encode())
        try:
            kept = Kept()  # (each copy against the list's number of it)
            if kept.damaged:
                raise ValueError("; ".join(kept.damaged.values()))
            if (kept.mark, len(kept.saves)) != (mark, len(rows)):
                raise ValueError("another test's are there")
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
            _gone(KEPT / LIST)
            raise OSError(f"the copies in {KEPT} can't be read back: {e}") from None
        try:
            for folder in marked:
                gff.write_atomic(str(_mark_in(folder, mark)), words)
        except BaseException:
            _gone(KEPT / LIST)
            raise
    except BaseException:
        if not pending():
            _unmark(marked, mark)
        raise


def _set_aside_unlisted():
    """Copies in KEPT that no list names: a player who took the list away may still want them."""
    left = [KEPT / name for name in look.names(str(KEPT)) or () if name.lower().endswith(".sav") or name == BEFORE]
    if left:
        n = 1
        while look.itself(str(to := KEPT / f"{UNLISTED}-{n}")) is not None:
            n += 1
        to.mkdir()
        for path in left:
            os.replace(path, to / path.name)


def _mark_in(folder, mark):
    """The file that marks FOLDER as one of the test MARK: each test's its own, for two mod folders may each have
    one that was cut short."""
    return folder / f"{MARK}-{mark[:8]}"


def _perhaps(path):
    """Whether PATH is there, or it can't be told."""
    try:
        return look.itself(str(path)) is not None
    except OSError:
        return True


def _marked(folder, mark):
    return bool(mark) and (_bytes(_mark_in(folder, mark)) or b"").partition(b"\n")[0] == mark.encode()


def _unmark(folders, mark):
    for folder in folders:
        try:
            if _marked(folder, mark):
                _mark_in(folder, mark).unlink()
        except OSError:
            pass


def _digest(listed):
    """A number of LISTED's own, for the list to tell that it is as it was written: one figure of it wrong could name
    a slot twice, or another one (#1755)."""
    return hashlib.sha256(json.dumps(listed, sort_keys=True).encode()).hexdigest()


def pending(home=None):
    """Whether KEPT (HOME: another copy of the mod's) holds the saves of a test that aren't back yet: in either game,
    there is one copy."""
    home = home or KEPT
    try:
        listed = (home / LIST).read_bytes()
    except OSError:
        try:
            return look.itself(str(home / LIST)) is not None or look.is_link(str(home)) and look.found(str(home)) is None
        except OSError:
            return True
    return (_bytes(home / BACK) or b"").partition(b"\n")[0] != hashlib.sha256(listed).hexdigest().encode()


def all_back():
    """Whether the saves of the list that still waits are in their places, and only the list can't be put away. A game
    saved now would have its saves taken for the test's by the next start."""
    try:
        return pending() and not Kept().places()
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return False


def _tidy():
    """The marks of a test whose saves are all back taken away, then its list and copies, as far as they can be: BACK, which
    says so and where the marks are, goes last."""
    try:
        if pending() or look.itself(str(KEPT / BACK)) is None:
            return
        away = []
        for path in _marks_left():
            if not look.is_folder(str(path.parent)):
                away.append(path)  # (on a drive that is off: BACK stays, for the start that finds it there)
            elif look.itself(str(path)) is not None:
                _gone(path)
        rows = json.loads(_bytes(KEPT / LIST) or b"{}").get("saves", ())
        _clear_before({row[2] for row in rows if len(row) > 2})
        for n in range(len(rows)):
            _gone(KEPT / f"{n}.sav")
        _gone(KEPT / LIST)
        gff.flush_folder(str(KEPT))  # (the list may never come back from a power cut without BACK)
        if not away:
            _gone(KEPT / BACK)
        KEPT.rmdir()
    except (OSError, ValueError, TypeError, AttributeError):
        pass  # (made-in-test in it, or a file held: the next start tries again, and BACK keeps the list from counting)


def _marks_left():
    """The marks that BACK names, of tests that are over."""
    try:
        said = json.loads((_bytes(KEPT / BACK) or b"").partition(b"\n")[2] or b"[]")
        return [path for path in map(Path, said) if MARKED.fullmatch(path.name)]
    except (ValueError, TypeError):
        return []


def _clear_before(kept):
    """BEFORE's copies of the KEPT saves (their digests) deleted, and its folders once empty. Any other file there is one
    the player put there: it stays."""
    if look.itself(str(KEPT / BEFORE)) is None:
        return
    for folder, _, names in os.walk(KEPT / BEFORE, topdown=False):
        for path in (Path(folder, name) for name in names):
            if not look.is_link(str(path)) and hashlib.sha256(path.read_bytes()).hexdigest() in kept:
                _gone(path)
        with contextlib.suppress(OSError):
            os.rmdir(folder)


class Waiting(Exception):
    """The save is a test's, or may be: no copy of the player's saves is made of it. With a line for the player, or none
    where it is this copy of the mod's own test."""


def players(path, unlisted=False):
    """Waiting unless the save at PATH is the player's own, as far as its folder and the one it is really in tell.
    UNLISTED: a folder that this account may not list will do, for no test of its can have begun there."""
    try:
        for folder in dict.fromkeys((os.path.dirname(path), os.path.dirname(look.real(path)))):
            if unlisted and _refused(folder):
                continue
            if tests_in(folder):
                raise Waiting(told_of_others([folder]) or "")
    except (OSError, ValueError) as e:
        raise Waiting(f"It can't be told whether {path} is an area test's ({e})") from None


def _refused(folder):
    try:
        look.names(folder)
        return False
    except PermissionError:
        return True


def leave_alone(path):
    """OSError where the slot PATH has a test's save: what is put there now goes when the player's own comes back."""
    try:
        players(path, unlisted=True)
    except Waiting as e:
        raise OSError(str(e) or "An area test is using this folder now. Anything you put there is removed when "
                                "your own saves come back. If the test still runs, end it first. If it was cut "
                                "short, start the game once") from None


class Doubt(ValueError):
    """The saves in the way may be somebody else's: nothing is touched, and the kept ones are laid out by name."""


class Kept:
    """The list in KEPT and its saves, read and checked. It may be damaged, or have come with somebody else's copy
    of the mod: it says what to look for, and the marks and the locks say what may be changed."""

    def __init__(self):
        self.raw = (KEPT / LIST).read_bytes()
        listed = json.loads(self.raw)
        self.game, self.mark = listed.get("game"), listed.get("mark")
        if not (self.mark is None or isinstance(self.mark, str) and re.fullmatch("[0-9a-f]{32}", self.mark)):
            raise ValueError("its mark")
        whole = listed.pop("whole", None)
        if self.mark and whole != _digest(listed):
            raise ValueError(f"{LIST} isn't as it was written")
        self.folders = [Path(name) for name in listed["folders"]]
        self.unmarked = [Path(name) for name in listed.get("unmarked", ())]
        self.found = {}  # {each listed folder: where it is now} (places)
        self.saves = {}  # {file: (its bytes, its time, the file it led to)}
        self.damaged = {}  # {file: why its copy can't be used} (lost, or cut off, by a power cut perhaps)
        for n, (name, when, *more) in enumerate(listed["saves"]):
            if Path(name) in {**self.saves, **self.damaged}:
                raise ValueError(f"{LIST} names {name} twice")
            whole, real = (*more, None, None)[:2]
            try:
                data = (KEPT / f"{n}.sav").read_bytes()
            except OSError as e:
                self.damaged[Path(name)] = f"{n}.sav: {e.strerror or e}"
                continue
            if whole and whole != hashlib.sha256(data).hexdigest():
                self.damaged[Path(name)] = f"{n}.sav isn't whole"
                continue
            self.saves[Path(name)] = data, _date(when), Path(real) if real else None

    def of(self, folder):
        return {path.name: kept for path, kept in self.saves.items() if path.parent == folder}

    def places(self):
        """{each listed folder: where it is now}, those with nothing to put back or take away left out. Raises
        ValueError for a list that names anything but saves in the games' own folders, or a folder that is gone,
        and Doubt for one that can't be told from another game's."""
        if self.damaged:
            raise ValueError("; ".join(f"{path}: {why}" for path, why in self.damaged.items()))
        for path in self.saves:
            if path.parent not in self.folders or not _is_save(path):
                raise ValueError(f"{path} is no save in the game's folder")
        out, lost = {}, []
        for folder in self.folders:
            if _holds_saves(folder) and (_marked(folder, self.mark) or folder in self.unmarked and self.same(folder, folder)):
                out[folder] = folder  # (one that couldn't take the mark couldn't be changed by the test either)
            elif (to := self._moved(folder)) is not None:
                out[folder] = to
            elif self.of(folder) or folder.name.lower() != ownsaves.CLOUD_SAVES:
                lost.append(folder)
        for folder in lost:
            if _holds_saves(folder):
                raise Doubt(f"the saves in {folder} may be another copy of the game's" if self.mark else
                            f"an older version of the mod kept them, so it can't be told whose the saves in {folder} are")
        if lost:
            raise ValueError(f"{lost[0]} isn't there, or isn't a Dark Sun game's folder")
        self.found = out
        out = {folder: to for folder, to in out.items() if not self.same(folder, to) or self.led(folder, to)}
        for folder, to in out.items():
            self._links(folder, to)
        return out

    def same(self, folder, to):
        """Whether TO has the saves FOLDER had, and no others. (In a folder without the mark that proves nothing: a
        copy of the game made before the test has them too, and the tested one still waits for its own.)"""
        try:
            return {path.name: _bytes(path) for path in _saves([to])} == {
                name: data for name, (data, _, _) in self.of(folder).items()}
        except OSError:
            return False

    def led(self, folder, to):
        """{the file a linked slot of FOLDER was, where it isn't one of TO's slots any more and has the test's save yet: its
        kept bytes and time}. (Saved over in the test and then deleted, only the link went.)"""
        out = {}
        for name, (data, when, real) in self.of(folder).items():
            if real and _leads(to / name) != real and _is_file(real) and _marked(real.parent, self.mark) and _bytes(real) != data:
                out[real] = data, when
        return out

    def folders_of(self, places):
        """The folders to be locked while the saves go back in PLACES."""
        return list(dict.fromkeys([*places.values(), *(real.parent for place in places.items() for real in self.led(*place))]))

    def _moved(self, folder):
        """Where FOLDER is now, for a game moved since its test: where the Loader finds the game now, and only with
        the test's mark. The drive with the game may only be away, and this be another copy, with saves of its own
        (one save alike proves nothing: a slot copied or synced, #1696)."""
        from . import launch
        sl = launch.find_game_dir()
        now = ravager.find_dir(sl) if self.game == "wotr" else sl if self.game == "sl" else None
        if not now:
            return None
        if folder.name in ownsaves.NAMES:
            to = ownsaves.folder(now)
        else:
            to = os.path.join(now, folder.name) if folder.name.lower() == ownsaves.CLOUD_SAVES else now
        return Path(to) if to and _holds_saves(Path(to)) and _marked(Path(to), self.mark) else None

    def _links(self, folder, to):
        """Doubt for a slot in TO that leads into a folder it didn't lead to as the test began, or one without the
        test's mark: what is there may be another game's (#1726)."""
        kept = self.of(folder)
        for path in to.iterdir():
            real = _leads(path) if _is_save(path) else None
            if real is None:
                continue
            data, _, before = kept.get(path.name, (None, None, None))
            if not _is_save(real):
                raise ValueError(f"{path} leads to a file that is no save")
            if real != before or not _marked(real.parent, self.mark):
                raise Doubt(f"{path} leads to {real}, which may be another game's")

    def put_back(self, places):
        """The saves back in PLACES and no others there. Each one in the way is copied to made-in-test, whole, before
        it is replaced or taken away, so a stop anywhere loses nothing: the next start goes on from there."""
        there_now = {str(path): self.of(folder).get(path.name, (None,))[0] for folder, to in places.items() for path in _saves([to])}
        led = {real: kept for place in places.items() for real, kept in self.led(*place).items()}
        others = [path for path, kept in there_now.items() if _bytes(Path(path)) != kept] + list(map(str, led))
        finished = ownsaves.settled(others)
        for path in others:
            if path not in finished:
                raise OSError(f"{path} is being changed by another program")
        for path, (data, when) in led.items():
            there = finished[str(path)][0]
            _set_aside(path, there)
            gff.write_save(str(path), data, there, lambda path=path, there=there: self._still(path.parent, path, there), when)
        for folder, to in places.items():
            kept = self.of(folder)
            # (those read above, not a second listing's: one that a look misses there would be replaced unkept)
            for path, data in [(Path(path), data) for path, (data, _) in finished.items() if Path(path).parent == to]:
                if path in led or _leads(path) in led:  # (kept and written above: two slots can lead to one file)
                    continue
                _set_aside(path, data)
                self._still(to, path, data)
                if path.name not in kept:
                    path.unlink()
            for name, (data, when, _) in kept.items():
                path = to / name
                there = _bytes(path)
                if there != data:
                    if there is not None and there != finished.get(str(path), (None,))[0]:
                        raise OSError(f"{path} is being changed by another program")
                    gff.write_save(str(path), data, there, lambda path=path, there=there: self._still(to, path, there), when)
                elif when is not None and path.stat().st_mtime_ns != when:
                    self._still(to, path, there)
                    os.utime(path, ns=(when, when))
            if not self.same(folder, to) or self.led(folder, to):
                raise OSError(f"the saves in {to} are being changed by another program")

    def _still(self, to, path, data):
        """OSError unless TO is the test's folder yet, and PATH has DATA, just before it is written or deleted: the
        lock keeps the Loaders out, not a player who moves the folder."""
        real = _leads(path)
        if not all(_marked(folder, self.mark) for folder in ((to, real.parent) if real else (to,))) or _bytes(path) != data:
            raise OSError(f"{path} is being changed by another program")

    def forget(self, places):
        """All back: said so first, in a file of its own, for the list may be held open; from then on nothing is put
        back. Then the marks go, and the list and its copies. OSError if it can't be said and the list can't be
        deleted either, or the disk can't write the folders the saves are in (this time, or the last: #1761): then the
        marks stay, and the next start goes on from there."""
        folders = {*self.found.values(), *places.values()}
        for folder in folders:  # (one that isn't there any more is an error too: its drive went with what was written)
            if not look.is_folder(str(folder)):
                raise OSError(f"{folder} isn't there any more")
            gff.flush_folder(str(folder))
        others = {*self.folders, *(real.parent for _, _, real in self.saves.values() if real)} - folders
        for folder in others:
            if look.is_folder(str(folder)):
                gff.flush_folder(str(folder))
        folders |= others
        try:
            marks = [str(_mark_in(folder, self.mark)) for folder in folders if self.mark and (
                _perhaps(_mark_in(folder, self.mark)) or folder not in self.unmarked and not look.is_folder(str(folder)))]
            marks += [str(path) for path in _marks_left() if str(path) not in marks]
            gff.write_atomic(str(KEPT / BACK), hashlib.sha256(self.raw).hexdigest().encode() + b"\n" + json.dumps(marks).encode())
        except OSError:
            _gone(KEPT / LIST)
        if self.mark:
            _unmark(folders, self.mark)
        _tidy()

    def lay_out(self):
        """The saves in KEPT's from-before under their own names, for a player to put back by hand. False if they
        can't be."""
        names = {}
        try:
            for path, (data, when, _) in self.saves.items():
                if not _is_save(path):
                    continue
                name = path.parent.name if path.parent.name not in ("", "..") else "saves"
                if path.parent not in names:
                    taken = {given.lower() for given in names.values()}
                    names[path.parent] = name if name.lower() not in taken else f"{name} ({len(names) + 1})"
                to = KEPT / BEFORE / names[path.parent] / path.name
                there = _bytes(to)
                if there != data:
                    to.parent.mkdir(parents=True, exist_ok=True)
                    if there is not None:  # (one the player put there)
                        _set_aside(to, there, to.parent, 1)
                    gff.write_save(str(to), data, there, when=when)
        except OSError:
            return False
        return bool(names)


def _gone(path):
    """PATH deleted, tried for a second (Windows: an antivirus may hold it a moment)."""
    for left in range(20, -1, -1):
        try:
            path.unlink(missing_ok=True)
            return
        except OSError:
            if not left:
                raise
            time.sleep(0.05)


def _set_aside(path, data, aside=None, first=0):
    """DATA, the save at PATH now, copied whole to KEPT's made-in-test, or to the folder ASIDE: under its own name, or with
    a number (FIRST and on) before it."""
    aside = aside or KEPT / FROM_TEST
    gff.make_folder(str(aside))
    when = path.stat().st_mtime_ns
    for n in itertools.count(first):
        to = aside / (f"{n}-" * bool(n) + path.name)
        if ownsaves.copy_of(str(to), data, str(path)):
            gff.flush_folder(str(aside))  # (that of a try that failed may not be on the disk yet)
            return
        try:
            gff.write_new(str(to), data, when=when)
            return
        except FileExistsError:
            continue


def _holds_saves(folder):
    """Whether FOLDER is one the Loader keeps a game's saves in."""
    if not look.is_folder(str(folder)):
        return False
    game_folder = folder.parent if folder.name.lower() == ownsaves.CLOUD_SAVES else folder
    return folder.name in ownsaves.NAMES or find_file(str(game_folder), "DSUN.EXE", sure=True) is not None


def _bytes(path):
    try:
        return path.read_bytes()
    except OSError:
        return None


def _date(when):
    """A listed time as os.utime takes it, or None for one it can't: the save counts, not its date."""
    return when if type(when) is int and 0 <= when < 1 << 63 else None


def _bring_back(what):
    """The saves in KEPT put back, in their folders and nowhere else. (Whether they are, a line that says so),
    beginning with WHAT happened."""
    from . import folderlock, launch
    try:
        kept = Kept()
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:  # (one of the listed saves gone too, #1519)
        return False, (f"The saves kept from an area test in {KEPT} can't be read ({e}). Nothing was changed, and the next "
                       "start tries again.")
    if kept.damaged:
        names = ", ".join(f"{path} ({why})" for path, why in kept.damaged.items())
        line = f"{what}. Your saves from before it were kept, but these copies can't be read: {names}. Nothing was changed. "
        if kept.lay_out():
            line += f"Your other saves are in {KEPT / BEFORE}: copy them into the game's folder yourself. "
        return False, line + f"To hear no more of it, delete {KEPT / LIST}."
    try:
        places = kept.places()
        if places:
            with folderlock.held(map(str, kept.folders_of(places)), "a Loader putting saves back"):
                if kept.places() != places:  # (looked at again, with nobody else about)
                    raise OSError("their folders are being changed by another program")
                kept.put_back(places)
    except (OSError, ValueError, TypeError, launch.GameBusy) as e:
        line = f"{what}, and your saves from before it couldn't be put back ({e}). "
        if isinstance(e, Doubt) and not kept.saves:
            return False, line + f"There were none. To hear no more of it, delete {KEPT / LIST}."
        if isinstance(e, Doubt) and kept.lay_out():
            return False, line + (f"They are kept in {KEPT / BEFORE}, and the next start tries again. If the folder is "
                                  f"the one you tested in, copy them into it yourself, then delete {KEPT / LIST}.")
        return False, line + f"They are kept in {KEPT}, and the next start tries again."
    try:
        kept.forget(places)
    except OSError as e:
        return False, (f"{what}. Your saves from before it are back, but {KEPT / LIST} couldn't be put away ({e}). Before "
                       "you play, close what uses it, or see to the disk it is on, and start again.")
    line = f"{what}. Your saves from before it are back."
    if os.path.isdir(KEPT / FROM_TEST):
        line += f" The ones made since are in {KEPT / FROM_TEST}."
    return True, line


def recover():
    """The saves of a test whose Loader ended before it could put them back, put back now, with the game closed
    (launch.launch, the Loader's window). A line that says so, or None with nothing to do."""
    if CURRENT and CURRENT.kept:
        return None
    if not pending():
        _tidy()
        return None
    return _bring_back("The last area test ended early")[1]


CURRENT = None  # the Test of this run


def begin(path):
    global CURRENT
    CURRENT = Test(path)
    return CURRENT
