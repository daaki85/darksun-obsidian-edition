"""The music of the area editor's maps: a layout's `music` and Wake of the Ravager's `fight music`, the songs in
words for the editor, and the game files that name them.

Shattered Lands: RESOURCE.GFF's RDAT chunk of an area holds its song at +47, and at +6 to +46 how far each kind of
foe stirs that song up in a fight (62F2Ah). Wake: DJ.DAT lists the CD's tracks (read 1D97Bh, chosen 1D54Ch)."""
import re
import struct
from pathlib import Path

from . import areas, gff, prepcache

KEYS = "music", "fight music"
SONG, STIRS = 47, slice(6, 48)  # (in an RDAT chunk: the song, and it with what its foes do to it)
SCORES = "GSEQ", "PSEQ", "LSEQ"  # one score of each song for each kind of sound card
ROW = struct.Struct("<BBBHB")  # area (or ANY), chance (10: always), how hurt the party is, WALK or FIGHT, track
ANY, ALWAYS, WALK, FIGHT = 255, 10, 1, 3
HURT = {1: "fights", 2: "fights, the party hurt", 3: "fights, the party badly hurt"}
LIST = "DJ.DAT"
MOST_ROWS, MOST_OF_ONE = 127, 38  # the rows, and those for one state of the party: the game keeps no room for more
TIMES = 10  # see `fights`
MINES = {57: 56, 58: 56}  # Wake looks up its three mines as one area


def rows(stock):
    """DJ.DAT's rows."""
    if LIST not in stock.files:
        raise ValueError(f"This copy of the game has no {LIST}")
    data = stock.files[LIST].read_bytes()
    if len(data) < 3 or len(data) != 3 + ROW.size * data[0]:
        raise ValueError(f"This copy of the game has another {LIST}")
    return list(ROW.iter_unpack(data[3:]))


def drawn(listed, kind, hurt=None):
    """The rows the game draws from where an area has none of its own. It never comes to the last one."""
    return [row for row in listed if row[3] == kind and (row[0] == ANY if kind == WALK else row[2] == hurt)][:-1]


def recordings(stock):
    """{track: its sound file} of Wake's CD as GOG ships it. The game's track 1 is the CD's second."""
    folder = stock.files.get("MUSIC")
    if stock.game != "wotr" or not folder or not folder.is_dir():
        return {}
    found = ((re.fullmatch(r"track(\d+)\.ogg", path.name.lower()), path) for path in folder.iterdir())
    return {int(name[1]) - 1: path for name, path in found if name and int(name[1]) > 1}


def songs(stock):
    """The numbers a layout can choose from."""
    if stock.game == "wotr":
        return sorted({row[-1] for row in rows(stock)} | recordings(stock).keys())
    return sorted({n for kind, n in stock.resources if kind in SCORES})


def own_song(stock, area):
    """The song Shattered Lands has for an area's number, on the map or not. None without one."""
    record = stock.resources.get(("RDAT", area), b"")
    return record[SONG] if len(record) > SONG else None


def homes(stock, song):
    """The game's own maps that play a song."""
    if stock.game == "wotr":
        return sorted({row[0] for row in rows(stock) if row[0] != ANY and row[3] in (WALK, FIGHT) and row[-1] == song})
    return [n for n in range(1, 255) if stock.filename(n) in stock.files and own_song(stock, n) == song]


def settings(stock, layout):
    """(the song, the fights' track) a layout asks for, each None for the game's own choice."""
    if not layout.keys() & set(KEYS):
        return None, None
    chosen = tuple(layout.get(key) for key in KEYS)
    if layout["game"] == "sl" and chosen[1] is not None:
        raise ValueError("In Shattered Lands a map's fights play its own song")
    if layout["area"] in MINES and layout["game"] == "wotr" and any(n is not None for n in chosen):
        raise ValueError(f"The game plays area {MINES[layout['area']]}'s music here, so this map can't have its own")
    there = songs(stock)
    for n in chosen:
        if n is not None and (type(n) is not int or n not in there):
            raise ValueError(f"The game has no {'song' if layout['game'] == 'sl' else 'track'} {n}")
    return chosen


def label(stock, song):
    """A song in words: the game's own maps that play it."""
    from . import areaeditmaps  # (Tk's, for the editor alone)
    places = [areaeditmaps.name(stock.game, n) or f"Area {n}" for n in homes(stock, song)]
    if stock.game == "sl":
        return f"Song {song}: {', '.join(places) or 'on none of the maps'}"
    listed = rows(stock)
    for kind, hurt, words in ((WALK, None, "most maps"), *((FIGHT, hurt, words) for hurt, words in HURT.items())):
        if any(row[-1] == song for row in drawn(listed, kind, hurt)):
            places.append(words)
    return f"Track {song}: {', '.join(places) or 'on none of the maps'}"


def lower(words):
    return words[0].lower() + words[1:]


def usual(stock, layout, key):
    """What plays with nothing chosen, in words."""
    if stock.game == "sl":
        song = own_song(stock, layout["area"]) or own_song(stock, layout["source"])
        return "The game's choice" + (f" ({lower(label(stock, song))})" if song else "")
    if key == "music":
        own = [row[-1] for row in rows(stock) if row[0] == layout["area"] and row[3] == WALK]
        return f"The game's choice ({lower(label(stock, own[0]))})" if own else "The game's choice (another on each visit)"
    return "The game's choice (another in each fight)"


def choices(stock, layout, key):
    """[(song or None, in words)] for the editor: the game's own choice, the copied map's song, then the others."""
    kind = WALK if key == "music" else FIGHT
    first = own_song(stock, layout["source"]) if stock.game == "sl" else None
    listed = {row[-1] for row in rows(stock) if row[3] == kind} if stock.game == "wotr" else set()
    order = sorted(songs(stock), key=lambda n: (n != first, n not in listed, n))
    copied = " (as the copied map)"
    return [(None, usual(stock, layout, key)), *((n, label(stock, n) + (copied if n == first else "")) for n in order)]


def record(stock, area, song=None, source=None):
    """An area's RDAT chunk with another song. A game's own map that plays it lends what its foes do to it, as a
    song has its own number of steps and the game leaves it calm at one it lacks. An area past the game's own has
    no chunk: it takes the one of the map it was copied from, SOURCE."""
    home = area if ("RDAT", area) in stock.resources else source
    old = stock.resources.get(("RDAT", home), b"")
    if len(old) <= SONG:
        raise ValueError(f"This copy of the game has no record of area {area}'s song")
    if song is None:
        return old
    lenders = homes(stock, song)
    if home in lenders:
        return old
    if not lenders:
        return old[:SONG] + bytes([song]) + old[SONG + 1:]
    return old[:STIRS.start] + stock.resources["RDAT", lenders[0]][STIRS] + old[STIRS.stop:]


def fights(listed, own, times):
    """The fights' rows: the game's, then the maps' OWN. The game looks for an area's own row, and draws one of
    them all if there is none, so another map's could come up anywhere. The last never does: one map with its own
    takes that place and nothing else changes. With more, the game's rows stand there TIMES over, to be drawn
    before theirs nearly always. The game's stay first, as it can fall back on the first of them."""
    out = []
    for hurt in HURT:
        ours = [(area, ALWAYS, hurt, FIGHT, track) for area, track in own.items()]
        theirs = [row for row in listed if row[3] == FIGHT and row[2] == hurt and row[0] not in own]
        out += (theirs[:-1] * (times if len(ours) > 1 else 1) if ours else theirs) + ours
    return out


def fitted(listed, walks, own):
    """The rows with the maps' WALKS and their OWN fights, or None if the game has no room for them all."""
    others = [row for row in listed if row[3] != FIGHT and (row[3] != WALK or row[0] not in walks)]
    others += [(area, ALWAYS, 1, WALK, track) for area, track in walks.items()]
    for times in range(TIMES, 0, -1):
        out = (fights(listed, own, times) if own else [row for row in listed if row[3] == FIGHT]) + others
        if len(out) <= MOST_ROWS and all(sum(row[2:4] == (hurt, FIGHT) for row in out) <= MOST_OF_ONE for hurt in HURT):
            return out
    return None


def track_list(stock, wanted):
    """DJ.DAT with the maps' own tracks: {area: (track, the fights' track)}. Where the game has no room for them
    all, the maps with the highest numbers do without: their fights' tracks first, three rows each."""
    listed = rows(stock)
    walks = {area: walk for area, (walk, _) in sorted(wanted.items()) if walk is not None}
    own = {area: fight for area, (_, fight) in sorted(wanted.items()) if fight is not None}
    while (out := fitted(listed, walks, own)) is None:
        tracks, what = (own, "fight music") if own else (walks, "music")
        area, _ = tracks.popitem()
        areas.LEFT_OUT.append(f"area {area}'s {what} (the game's list of tracks is full)")
    head = stock.files[LIST].read_bytes()[1:3]
    return bytes([len(out)]) + head + b"".join(ROW.pack(*row) for row in out)


def clear(dos, game):
    """Take an earlier start's track list away. The songs' file is made again without a record (`files`)."""
    if game == "wotr":
        (Path(dos) / LIST).unlink(missing_ok=True)


def files(stock, dos, wanted):
    """[(file, data)] to write in the Loader's folder for {area: (*settings, the area it was copied from)}."""
    missing = {area for area, (*_, source) in wanted.items() if stock.game == "sl" and area in areas.PAST["sl"]
               and own_song(stock, area) is None is not own_song(stock, source)}
    wanted = {area: tune for area, tune in wanted.items() if area in missing or any(n is not None for n in tune[:2])}
    if not wanted:
        return []
    if stock.game == "wotr":
        return [(Path(dos) / LIST, track_list(stock, {area: tune[:2] for area, tune in wanted.items()}))]
    copy = Path(dos) / "RESOURCE.GFF"
    if not copy.exists():  # (the start has said so: the game's own file is read, and its songs play)
        if any(song is not None for song, *_ in wanted.values()):
            areas.LEFT_OUT.append("the new areas' music (no copy of RESOURCE.GFF to put it in)")
        return []
    data = copy.read_bytes()
    chunks = gff.read_gff(data)
    chunks.update({("RDAT", area): record(stock, area, song, source) for area, (song, _, source) in wanted.items()})
    prepcache.forget(str(copy))  # (made again at the next start, with or without these maps)
    return [(copy, gff.write_gff(data, chunks))]
