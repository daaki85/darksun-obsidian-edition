"""Start the game with the party going straight to a square of a map being made ("Test from here").

The editor writes a plan: a folder with every map of the game, and test.json with the square, the hour
and the story flags. `python -m dsloader play --area-test PLAN` starts the game with those maps. Once a
save is loaded, the party's next step runs a script that sets the flags and moves it to the square, as
a door does, so the map's own entry scenes run. Saves made in a test are not kept: a normal start can
lack the map they stand on.
"""
import json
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
        self.saves = None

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
        folders = [Path(folder)]
        cloud = find_file(str(folder), "cloud_saves")
        if cloud:
            folders.append(Path(cloud))
        if ownsaves.folder(str(folder)):  # (made now: what the game folder has isn't the test's)
            folders.append(Path(ownsaves.bring(str(folder))))
        self.saves = {path: path.read_bytes() for path in _saves(folders)}
        self.folders = folders

    def restore_saves(self):
        if self.saves is None:
            return
        for path in _saves(self.folders):
            if path not in self.saves:
                path.unlink(missing_ok=True)
        for path, data in self.saves.items():
            if not path.exists() or path.read_bytes() != data:
                gff.write_atomic(str(path), data)
        self.saves = None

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


def _saves(folders):
    """However their names are spelt: on Linux too the game and the Loader find Save01.Sav."""
    return sorted(path for folder in folders for path in folder.iterdir()
                  if (path.suffix.lower() == ".sav" or path.name.lower() == CHARACTERS) and path.is_file())


CURRENT = None  # the Test of this run


def begin(path):
    global CURRENT
    CURRENT = Test(path)
    return CURRENT
