"""Any picture of either game in more colors than the palette's 256, for Dark Sun Recompiled: figures, townsfolk, monsters, spells, icons, the
windows' stone and buttons, an item on the pointer, the story's scenes and Wake of the Ravager's films.

No picture is painted yet. This is the way in for them: ARCHIVE, once it is there, has what our painting changes, no picture (paints.py's way):
for each dot its painted color XOR the one the player's own game draws there. write puts the two together from the player's files at each start,
in FILE (SEQUEL for Wake of the Ravager) beside the Loader's copies; without ARCHIVE the file has no picture and nothing changes. A figure that
the Loader draws while the game runs can have painted dots too: a Paint in its rows goes to the file as the figure is encoded (Added).

The program knows a frame by the CRC-32 of its size and its numbers (runtime/paints.c has FILE's form), so the games and DOSBox go on drawing
the numbers they always did. A number the games run through their palette (fire, water, magic: RUNS) has a color for each step.

    python -m dsloader.colors export GAME_DIR WAKE_DIR FOLDER PICTURE...   (each frame as a PNG, to paint over)
    python -m dsloader.colors import GAME_DIR WAKE_DIR FOLDER              (what is in FOLDER put in ARCHIVE; the other pictures there stay)

PICTURE: GAME/FILE/KIND/NUMBER, as sl/SEGOBJEX.GFF/OJFF/8000 or wotr/OBJEX.GFF/BMP/2095; a scene's with its palette after it,
sl/CINE.GFF/BMP/7/8; a film's with the frames wanted, wotr/3.FLI/100-140. FOLDER has a folder of that name for each, with FRAME.png in it, and for a frame
with moving dots FRAME-STEP.png for each step but the first. A dot left as it was, or clear, stays the game's. The Loader's copies must have been
made: the pictures are those the games show."""

import os
import struct
import sys
import zlib
from pathlib import Path
from typing import Dict, Iterable, Iterator, List, NamedTuple, Optional, Sequence, Tuple
from zipfile import ZIP_DEFLATED, BadZipFile, ZipFile, ZipInfo

from . import art, files, gff, owncolors

FILE, SEQUEL = "COLORS.DAT", "COLORS2.DAT"
MAGIC = b"COLORS1\0"
MOST = 1 << 27  # (what the program reads)
ARCHIVE = Path(__file__).with_name("colors.zip")
GAMES = "sl", "wotr"
WIDTH, HEIGHT = 320, 200
RECORD = struct.Struct("<IHHBBHI")  # (CRC, width, height, palette, 0, dots that move, dots with a number)
RGB = Tuple[int, int, int]
Rows = Sequence[Sequence[Optional[int]]]
# The numbers each game runs through its palette in every area
RUNS = ((range(1, 6), range(6, 11), range(11, 16), range(240, 249)),
        (range(1, 6), range(6, 11), range(11, 16), range(16, 24), range(24, 32)))
FILMS = "1.FLI", "2.FLI", "3.FLI", "4.FLI", "5.FLI"
PALETTES_MOST, RUNS_MOST = 64, 128  # (what the program has room for)
NEXT_TO_NOTHING = 100  # (how far a palette may be from another one faded, the mean of the squares; the program takes up to 400)


class Paint(owncolors.Own):
    """A number of the running game's palette at a dot shown in RGB, a color the palette needn't have. STEPS, for a number of RUNS: its color at
    each step of the run, the first RGB. OWN as an Own's (0: none), for a program that knows no painted dots."""
    rgb: RGB
    steps: Tuple[RGB, ...]

    def __new__(cls, number: int, rgb: RGB, steps: Sequence[RGB] = (), own: int = 0):
        made = super().__new__(cls, number, own or getattr(number, "own", 0))
        made.rgb, made.steps = tuple(rgb), tuple(map(tuple, steps))
        return made

    def through(self, change) -> "Paint":
        """The dot with its number through CHANGE, as a figure of Shattered Lands' goes into the sequel's numbers."""
        return Paint(change(int(self)), self.rgb, self.steps, self.own)

    def __add__(self, by):
        return Paint(int(self) + by, self.rgb, self.steps, self.own)

    __radd__ = __add__

    def __sub__(self, by):
        return Paint(int(self) - by, self.rgb, self.steps, self.own)


def _run_of(number: int, sequel: bool) -> int:
    """The run NUMBER is in, -1: none."""
    return next((i for i, run in enumerate(RUNS[sequel]) if number in run), -1)


def _packed(rgb: Sequence[int]) -> bytes:
    """RGB as the file has it: black is all but black, since all 0 leaves a dot as it is."""
    return bytes(rgb) if any(rgb) else b"\1\1\1"


def record(rows: Rows, sequel: bool, palette: int = 0) -> bytes:
    """The frame ROWS as the file has it; b"": none of its dots is a Paint."""
    if not any(isinstance(p, Paint) for row in rows for p in row):
        return b""
    head, width = owncolors._head(rows)
    colors, moving, dots, moves = [], [], 0, 0
    for y, row in enumerate(rows):
        for x, p in enumerate(row):
            if not p:
                continue
            dots += 1
            painted = isinstance(p, Paint)
            colors.append(_packed(p.rgb) if painted else bytes(3))
            run = _run_of(int(p), sequel) if painted and not palette else -1
            if run >= 0:
                steps = p.steps or (p.rgb,)
                moving.append(struct.pack("<HBB", y * width + x, run, 0) + b"".join(_packed(steps[k % len(steps)]) for k in range(len(RUNS[sequel][run]))))
                moves += 1
    crc, w, h = struct.unpack("<IHH", head)
    if w > WIDTH or h > HEIGHT:  # (the program knows none so big, and stops reading at one)
        return b""
    return RECORD.pack(crc, w, h, palette, 0, moves, dots) + b"".join(colors + moving)


# --- the palettes ---------------------------------------------------------------------------------------

class Colors(NamedTuple):
    """What a game's pictures are drawn in."""
    names: List[str]                   # (what each palette is for: "" the areas, a PAL of CINE.GFF, a script there and which of its palettes, as
    #                                     "5.0", or a film and which of its, as "3.FLI/0")
    palettes: List[Tuple[RGB, ...]]
    steady: List[frozenset]            # (each one's numbers that only a fade changes)
    runs: List[Tuple[int, List[RGB]]]  # (first number, colors at step 0: one for each of RUNS, then the colors other areas have there)


def _turned(base: List[RGB], other: List[RGB]) -> List[RGB]:
    """OTHER turned round till it is as like BASE as it can be: so a step is the same in both."""
    def far(k):
        return sum((a - b) ** 2 for one, two in zip(base, other[k:] + other[:k]) for a, b in zip(one, two))
    k = min(range(len(other)), key=far)
    return other[k:] + other[:k]


def _runs(base: Sequence[RGB], areas: Iterable[Sequence[RGB]], sequel: bool) -> List[Tuple[int, List[RGB]]]:
    first = [(run[0], [base[n] for n in run]) for run in RUNS[sequel]]
    out = list(first)
    for area in areas:
        for at, colors in first:
            its = at, _turned(colors, list(area[at:at + len(colors)]))
            if its not in out:
                out.append(its)
    return out[:RUNS_MOST]


def scene_palettes(script: bytes) -> List[Tuple[RGB, ...]]:
    """The palettes that a scene's script (an ACF chunk of CINE.GFF) puts up: its steps are a length, a command and what goes with it, 14h a
    color (red, number, blue, green) and 15h all of them shown."""
    out, palette, at = [], [(0, 0, 0)] * 256, 0
    while at + 2 <= len(script) and script[at] >= 2:
        if script[at + 1] == 0x14:
            red, number, blue, green = script[at + 2:at + 6]
            palette[number] = art.palette_colours(bytes((red, green, blue)).ljust(768, b"\0"))[0]
        elif script[at + 1] == 0x15:
            out.append(tuple(palette))
        at += script[at]
    return out


def _faded(one: Sequence[RGB], other: Sequence[RGB]) -> bool:
    """Whether OTHER is ONE faded, or all but the same: the program shows both by ONE."""
    off = 0.0
    for k in range(3):
        a, b = [c[k] for c in one], [c[k] for c in other]
        ma, mb = sum(a) / 256, sum(b) / 256
        spread = sum((x - ma) ** 2 for x in a)
        by = sum((x - ma) * (y - mb) for x, y in zip(a, b)) / spread if spread else 0
        off += sum((mb + by * (x - ma) - y) ** 2 for x, y in zip(a, b)) / 256
    return off < NEXT_TO_NOTHING


def _apart(palettes: Sequence[Tuple[RGB, ...]], known: Iterable[Tuple[RGB, ...]] = ()) -> List[Tuple[RGB, ...]]:
    """PALETTES without those that are one of KNOWN or of the others faded, the brightest first."""
    known, out = list(known), []
    for palette in sorted(dict.fromkeys(palettes), key=lambda p: -sum(map(sum, p))):
        if any(map(any, palette)) and not any(_faded(one, palette) for one in known + out):
            out.append(palette)
    return out


def _read(folder: Optional[str], name: str) -> gff.Chunks:
    with files.opened(files.find_file(folder or "", name)) as f:
        return gff.read_gff(f.read())


def colors_of(game_dir: str, sequel: bool, story: bool = True) -> Colors:
    """The palettes and runs of the game in GAME_DIR; STORY: its scenes' and films' palettes too."""
    scenes: Dict[str, Tuple[RGB, ...]] = {}
    if sequel:
        from . import ravitems
        raw = ravitems.region_palettes(game_dir)
        base = _read(game_dir, "RESOURCE.GFF")["PAL ", 1000]
        for name in FILMS if story else ():
            if files.find_file(game_dir, name):
                its = dict.fromkeys(palette for _, palette in film(game_dir, name) if any(map(any, palette)))
                scenes.update((f"{name}/{i}", palette) for i, palette in enumerate(its))
    else:
        chunks = _read(game_dir, "GPLDATA.GFF")
        raw = [p for (kind, _), p in sorted(chunks.items()) if kind == "PAL "]
        base = chunks["PAL ", art.PORTRAIT_PALETTE]
        if story:
            cine = _read(game_dir, "CINE.GFF")
            scenes = {str(n): tuple(art.palette_colours(p)) for (kind, n), p in sorted(cine.items()) if kind == "PAL "}
            for (kind, n), script in sorted(cine.items()):
                if kind == "ACF ":
                    its = _apart(scene_palettes(script), scenes.values())
                    scenes.update((f"{n}.{i}", palette) for i, palette in enumerate(its))
    areas, colors = [art.palette_colours(p) for p in raw if len(p) >= 768], tuple(art.palette_colours(base))
    moving = {n for run in RUNS[sequel] for n in run}
    steady = frozenset(n for n in range(1, 256) if n not in moving and all(a[n] == colors[n] for a in areas))
    names = ["", *scenes][:PALETTES_MOST]
    return Colors(names, [colors, *scenes.values()][:len(names)], [steady] + [frozenset(range(1, 256))] * (len(names) - 1),
                  _runs(colors, areas, sequel))


def start(colors: Colors) -> bytes:
    """What a file begins with: the palettes and the runs."""
    out = [MAGIC, bytes((len(colors.palettes), len(colors.runs), 0, 0))]
    out += [b"".join(bytes((1, *p[n])) if n in steady else bytes(4) for n in range(256)) for p, steady in zip(colors.palettes, colors.steady)]
    out += [bytes((0, first, len(run), 0)) + b"".join(map(bytes, run)) for first, run in colors.runs]
    return b"".join(out)


# --- the films ------------------------------------------------------------------------------------------

def film(game_dir: str, name: str) -> Iterator[Tuple[bytes, Tuple[RGB, ...]]]:
    """Each frame of the film NAME (Autodesk's FLI): its 64000 numbers and its palette."""
    with files.opened(files.find_file(game_dir, name)) as f:
        data = f.read()
    screen, palette, at = bytearray(WIDTH * HEIGHT), ((0, 0, 0),) * 256, 128
    while at + 16 <= len(data):
        size, kind, chunks = struct.unpack_from("<IHH", data, at)
        if kind != 0xF1FA or size < 16:
            return
        p = at + 16
        for _ in range(chunks):
            length, what = struct.unpack_from("<IH", data, p)
            if what == 11:
                palette = _film_colors(data, p + 6, palette)
            else:
                _film_chunk(data, p + 6, what, screen)
            p += length
        yield bytes(screen), palette
        at += size


def _film_colors(data: bytes, p: int, palette: Tuple[RGB, ...]) -> Tuple[RGB, ...]:
    """PALETTE with a color chunk's changes: how many to skip, how many follow, and those."""
    out, i, p, pieces = list(palette), 0, p + 2, struct.unpack_from("<H", data, p)[0]
    for _ in range(pieces):
        i, count, p = i + data[p], data[p + 1] or 256, p + 2
        out[i:i + count] = art.palette_colours(data[p:p + 3 * count].ljust(768, b"\0"))[:count]
        i, p = i + count, p + 3 * count
    return tuple(out)


def _film_chunk(data: bytes, p: int, what: int, screen: bytearray) -> None:
    """A picture chunk's changes to SCREEN: 12 the lines that differ, 15 the whole picture in runs, 16 as it is, 13 black."""
    if what == 16:
        screen[:] = data[p:p + WIDTH * HEIGHT]
    elif what == 13:
        screen[:] = bytes(WIDTH * HEIGHT)
    elif what in (12, 15):
        first, lines = struct.unpack_from("<HH", data, p) if what == 12 else (0, 200)
        p += 4 if what == 12 else 0
        for y in range(first, first + lines):
            at, pieces, p = y * 320, data[p], p + 1
            while pieces if what == 12 else at < (y + 1) * 320:
                if what == 12:
                    at, pieces, p = at + data[p], pieces - 1, p + 1
                n, p = data[p], p + 1
                if (n < 128) == (what == 12):  # (12 has bytes as they are below 128 and a run above; 15 the other way round)
                    n = n if n < 128 else 256 - n
                    screen[at:at + n], p = data[p:p + n], p + n
                else:
                    n = n if n < 128 else 256 - n
                    screen[at:at + n], p = data[p:p + 1] * n, p + 1
                at += n


# --- the pictures ---------------------------------------------------------------------------------------

class Frame(NamedTuple):
    rows: Rows
    palette: int  # (its place among Colors.palettes)


def decoded(chunk: bytes) -> Iterator[Rows]:
    """Each frame of a picture chunk; of a BMA, which is pictures one after the other (their length first), the frames of all."""
    from . import sequelicons
    while len(chunk) > 6:
        length, count = struct.unpack_from("<IH", chunk)
        for i in range(count):
            yield sequelicons.decode(chunk, i)
        chunk = chunk[length:] if length else b""


class Game:
    """A game's pictures as it shows them, with the Loader's copies in DOS."""

    def __init__(self, sequel: bool, game_dir: str, dos: str):
        self.sequel, self.game_dir, self.dos = sequel, game_dir, dos
        self.colors = colors_of(game_dir, sequel)
        self._chunks: Dict[Tuple[str, str], gff.Chunks] = {}

    def _picture(self, file: str, kind: str, number: int) -> bytes:
        from . import ravager
        copy = file if not self.sequel else {"RESOURCE.GFF": ravager.RESOURCE_COPY, "GPLDATA.GFF": ravager.SCRIPT_COPY,
                                             "OBJEX.GFF": ravager.OBJECTS_COPY}.get(file.upper(), file)
        for folder, name in ((self.dos, copy), (self.game_dir, file)):
            if (folder, name) not in self._chunks:
                self._chunks[folder, name] = _read(folder, name) if files.find_file(folder, name) else {}
            if (kind.ljust(4), number) in self._chunks[folder, name]:
                return self._chunks[folder, name][kind.ljust(4), number]
        raise KeyError(f"{file}: no {kind} {number}")

    def frames(self, name: str) -> Dict[int, Frame]:
        """The frames of the PICTURE called NAME, without its game."""
        file, *parts = name.split("/")
        if file.upper() in FILMS:
            first, _, last = parts[0].partition("-")
            return self.film(file, range(int(first), int(last or first) + 1))
        kind, number, *palette = parts
        return {i: Frame(rows, self.colors.names.index("".join(palette)))
                for i, rows in enumerate(decoded(self._picture(file, kind, int(number)))) if any(map(any, rows))}

    def film(self, file: str, wanted) -> Dict[int, Frame]:
        out = {}
        for i, (screen, palette) in enumerate(film(self.game_dir, file)):
            if i in wanted:
                its = next((n for n, p in enumerate(self.colors.palettes) if self.colors.names[n].startswith(file) and p == palette), 0)
                if its:  # (0: all black)
                    out[i] = Frame([screen[y:y + 320] for y in range(0, 64000, 320)], its)
        return out

    def steps(self, frame: Frame) -> int:
        """How many steps the moving dots of FRAME have, at most; 1: none moves."""
        runs = {_run_of(p, self.sequel) for row in frame.rows for p in row if p} - {-1} if not frame.palette else ()
        return max((len(RUNS[self.sequel][run]) for run in runs), default=1)

    def shown(self, number: int, palette: int, step: int = 0) -> RGB:
        """The color of NUMBER at STEP."""
        run = _run_of(number, self.sequel) if step and not palette else -1
        if run >= 0:
            its = RUNS[self.sequel][run]
            number = its[(number - its[0] + step) % len(its)]
        return self.colors.palettes[palette][number]


# --- what our painting changes ---------------------------------------------------------------------------

def _xor(a: Sequence[int], b: Sequence[int]) -> RGB:
    return tuple(x ^ y for x, y in zip(a, b))


def changes(game: Game, frame: Frame, pictures: Sequence[Sequence[Sequence[int]]]) -> bytes:
    """What ARCHIVE keeps of FRAME as painted in PICTURES, the dots (RGBA) at each step: its head, then for each step all reds, all greens and
    all blues XOR the game's. b"": nothing is changed."""
    head, width = owncolors._head(frame.rows)
    out = []
    for step, dots in enumerate(pictures):
        planes = [bytearray(width * len(frame.rows)) for _ in range(3)]
        for y, row in enumerate(frame.rows):
            for x, p in enumerate(row):
                i = y * width + x
                if p and dots[i][3]:
                    for plane, c in zip(planes, _xor(dots[i], game.shown(p, frame.palette, step))):
                        plane[i] = c
        out += planes
    return head + b"".join(out) if any(map(any, out)) else b""


def painted(game: Game, frame: Frame, change: bytes) -> Optional[Rows]:
    """FRAME with a Paint for each dot that CHANGE paints; None: CHANGE is another picture's, which was there when it was painted."""
    head, width = owncolors._head(frame.rows)
    size = width * len(frame.rows)
    if change[:len(head)] != head:
        return None
    steps = (len(change) - len(head)) // (3 * size)

    def dot(i, p):
        its = [tuple(change[len(head) + (3 * step + k) * size + i] for k in range(3)) for step in range(steps)]
        if not p or not any(map(any, its)):
            return p
        run = _run_of(p, game.sequel) if not frame.palette else -1
        count = min(steps, len(RUNS[game.sequel][run])) if run >= 0 else 1
        colors = [_xor(its[step], game.shown(p, frame.palette, step)) for step in range(count)]
        return Paint(p, colors[0], colors if run >= 0 else ())
    return [[dot(y * width + x, p) for x, p in enumerate(row)] for y, row in enumerate(frame.rows)]


def records(game: Game) -> bytes:
    """Every painted frame of GAME in ARCHIVE, as the file has it."""
    out: Dict[bytes, None] = {}
    with ZipFile(ARCHIVE) as archive:
        pictures: Dict[str, List[str]] = {}
        for member in archive.namelist():
            its, _, name = member.partition("/")
            if its == GAMES[game.sequel]:
                pictures.setdefault(name.split("/")[0] if name.split("/")[0].upper() in FILMS else name.rpartition("/")[0], []).append(member)
        for name, members in pictures.items():
            wanted = {int(m.rpartition("/")[2]): m for m in members}
            try:
                frames = game.film(name, wanted) if name.upper() in FILMS else game.frames(name)
            except (KeyError, ValueError):  # (the player's files have no such picture)
                continue
            for i, member in wanted.items():
                rows = painted(game, frames[i], archive.read(member)) if i in frames else None
                if rows:
                    out[record(rows, game.sequel, frames[i].palette)] = None
    return b"".join(out)


def write(folder: str, game_dir: Optional[str], sequel: bool) -> bool:
    """The file of the game in GAME_DIR written in FOLDER, the Loader's copies beside it: without ARCHIVE with no picture, for
    Added. Without what it needs there is none."""
    path = os.path.join(folder, SEQUEL if sequel else FILE)
    try:
        if ARCHIVE.is_file():
            game = Game(sequel, game_dir or "", folder)
            data = start(game.colors) + records(game)
        else:
            data = start(colors_of(game_dir or "", sequel, story=False))
        gff.write_atomic(path, data[:MOST])
        return True
    except (OSError, TypeError, KeyError, ValueError, IndexError, struct.error, zlib.error, BadZipFile, gff.GffError) as e:
        files.without(e)
    try:
        os.remove(path)
    except OSError:
        pass
    return False


# --- figures drawn while the game runs --------------------------------------------------------------------

_frames: Optional[Dict[bytes, Tuple[bytes, Rows]]] = None  # (each frame's head, with its record and rows, encoded since Added was made)
_sequel = False


def note(rows: Rows) -> None:
    """The frame ROWS kept, if any of its dots is a Paint."""
    if _frames is not None:
        its = record(rows, _sequel)
        if its:
            _frames[owncolors._head(rows)[0]] = its, [list(row) for row in rows]


def restored(rows: Rows) -> Optional[Rows]:
    """ROWS as decoded from a picture, with the Paints note kept of it; None: it has none."""
    kept = _frames.get(owncolors._head(rows)[0]) if _frames else None
    return kept and [list(row) for row in kept[1]]


class Added:
    """Adds the frames encoded from here on to FOLDER's file, while the game runs."""

    def __init__(self, folder: str, sequel: bool):
        global _frames, _sequel
        self.path, self.count = os.path.join(folder, SEQUEL if sequel else FILE), 0
        _frames, _sequel = {}, sequel

    def add(self) -> None:
        """Every record kept since, at the file's end. The program looks for more a few times a second. Nothing without a file."""
        if not _frames or self.count == len(_frames):
            return
        try:
            more = b"".join(its for its, _ in list(_frames.values())[self.count:])
            with open(self.path, "r+b") as f:
                if f.seek(0, os.SEEK_END) + len(more) > MOST:
                    return
                f.write(more)
            self.count = len(_frames)
        except OSError:
            pass


# --- the pictures out, to paint, and back ------------------------------------------------------------------

def _names(folder: Path) -> List[str]:
    """The pictures FOLDER holds."""
    return sorted({p.parent.relative_to(folder).as_posix() for p in folder.rglob("*.png")})


def _export(game: Game, frames: Dict[int, Frame], folder: Path) -> None:
    from PIL import Image
    folder.mkdir(parents=True, exist_ok=True)
    for i, frame in frames.items():
        width = max(map(len, frame.rows))
        for step in range(game.steps(frame)):
            picture = Image.new("RGBA", (width, len(frame.rows)))
            picture.putdata([(*game.shown(row[x], frame.palette, step), 255) if x < len(row) and row[x] else (0, 0, 0, 0)
                             for row in frame.rows for x in range(width)])
            picture.save(folder / (f"{i}-{step}.png" if step else f"{i}.png"))


def _import(game: Game, frame: Frame, folder: Path, i: int) -> bytes:
    from PIL import Image
    pictures = []
    for step in range(game.steps(frame)):
        path = folder / (f"{i}-{step}.png" if step else f"{i}.png")
        with Image.open(path) as picture:
            if picture.size != (max(map(len, frame.rows)), len(frame.rows)):
                raise ValueError(f"{path}: {picture.size} dots, not {(max(map(len, frame.rows)), len(frame.rows))}")
            data = picture.convert("RGBA").tobytes()
        pictures.append([data[k:k + 4] for k in range(0, len(data), 4)])
    return changes(game, frame, pictures)


def main(argv: Sequence[str]) -> int:
    if len(argv) < 4 or argv[0] not in ("export", "import") or (argv[0] == "export") != (len(argv) > 4):
        print(__doc__)
        return 2
    folder, dos, games = Path(argv[3]), str(Path(__file__).parent.parent / "dos"), {}
    members: Dict[str, bytes] = {}
    if argv[0] == "import" and ARCHIVE.is_file():
        with ZipFile(ARCHIVE) as archive:
            members = {name: archive.read(name) for name in archive.namelist()}
    for name in argv[4:] or _names(folder):
        its, _, rest = name.partition("/")
        game = games.setdefault(its, None) or Game(its == GAMES[1], argv[1 + GAMES.index(its)], dos)
        games[its], frames = game, game.frames(rest)
        if argv[0] == "export":
            _export(game, frames, folder / name)
            print(name, len(frames), "frames")
            continue
        for i, frame in frames.items():
            if (folder / name / f"{i}.png").is_file():
                change = _import(game, frame, folder / name, i)
                member = f"{its}/{rest.split('/')[0]}/{i}" if rest.split("/")[0].upper() in FILMS else f"{name}/{i}"
                members.pop(member, None)
                if change:
                    members[member] = change
        print(name, "painted")
    if argv[0] == "import":
        with ZipFile(ARCHIVE, "w", ZIP_DEFLATED, compresslevel=9) as archive:
            for member in sorted(members):
                archive.writestr(ZipInfo(member), members[member], ZIP_DEFLATED, 9)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
