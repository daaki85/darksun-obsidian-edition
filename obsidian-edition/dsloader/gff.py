"""Reader and writer for SSI's GFF container format (Dark Sun resource and save files).

Layout, as seen in both games' saves, rosters and resource files:
  header:  "GFFI", then six u32: version (30000h), data offset (28: the header's length; the
           first chunk starts there), TOC offset, TOC length, flags (0 in saves and SL's resource
           files, 8 in rosters and the sequel's regions), and a number that changes from file to
           file (1 or 3 in most of the install's files, 7 in SL's roster, 117 in the sequel's, 3 to
           22 in turn across the sequel's regions, and in a save's CHARSAVE.GFF one more than in
           the SAVEnn.SAV written with it: perhaps a count kept by the game's GFF writer; unread).
  TOC:     u32 the type table's offset in the TOC (always 8), u32 the free list's offset in the
           TOC, u16 type count, then per type:
             4-char type, u32 chunk count, then per chunk: u32 id, u32 offset, u32 length
           or, when the count has its top bit set (the game's resource files), the ids as
           ranges: u32 total, u32 id of the GFFI chunk that holds the chunks' offsets,
           u32 range count, then per range: u32 first id, u32 count. That GFFI chunk is
           u32 count, then per chunk: u32 offset, u32 length.
           Then the free list: u16 count, then per hole u32 offset, u32 length. The TOC length
           ends there. A hole is a chunk's old place, its old bytes still in it (the sequel's
           roster has 7; a save one now and then).
  The game rewrites a file in place without making it shorter: bytes can follow the TOC (4 to
  864 in some of our saves). To give a file back byte for byte, keep every chunk's offset, the
  holes' bytes and anything after the TOC. (The Preserver Engine's author worked
  out the free list and the 28-byte header on our saves, 2026-12-17.)
"""

import contextlib
import ctypes
import errno
import os
import stat
import struct
import sys
import time
from typing import Callable, Dict, Iterable, List, Optional, Tuple

from . import look as looks
from .files import find_file, temporary_beside

Chunks = Dict[Tuple[str, int], bytes]


class GffError(Exception):
    pass


def read_gff(data: bytes) -> Chunks:
    """{(type, id): chunk bytes} for every chunk in a GFF file."""
    if data[:4] != b"GFFI":
        raise GffError("Not a GFF file (missing GFFI signature)")
    try:
        toc_offset, = struct.unpack_from("<I", data, 12)
        pos = toc_offset + 8
        type_count, = struct.unpack_from("<H", data, pos)
        pos += 2
        places = {}
        ranged = []
        for _ in range(type_count):
            ctype, count = struct.unpack_from("<4sI", data, pos)
            ctype = ctype.decode("latin1")
            pos += 8
            if count & 0x80000000:
                _, index, runs = struct.unpack_from("<III", data, pos)
                pos += 12
                ids = []
                for _ in range(runs):
                    first, n = struct.unpack_from("<II", data, pos)
                    pos += 8
                    if len(ids) + n > len(data) // 8:  # (each id's place takes 8 bytes of the file: a
                        raise GffError(f"A run of {n} {ctype!r} ids is longer than the file can index")  # corrupt count)
                    ids += range(first, first + n)
                ranged.append((ctype, index, ids))
                continue
            for _ in range(count):
                cid, offset, length = struct.unpack_from("<III", data, pos)
                pos += 12
                places[(ctype, cid)] = (offset, length)
        for ctype, index, ids in ranged:
            if ("GFFI", index) not in places:
                raise GffError(f"No index chunk for {ctype!r}")
            at = places[("GFFI", index)][0] + 4
            for i, cid in enumerate(ids):
                places[(ctype, cid)] = struct.unpack_from("<II", data, at + 8 * i)
        chunks = {}
        for (ctype, cid), (offset, length) in places.items():
            if offset + length > len(data):
                raise GffError(f"Chunk {ctype!r} {cid} runs past the end of the file")
            chunks[(ctype, cid)] = data[offset:offset + length]
    except struct.error as e:
        raise GffError(f"Truncated GFF table of contents: {e}") from e
    return chunks


def pictures_in(path: str) -> Optional[bool]:
    """Whether the archive PATH has pictures in it. None when read_gff can't read it or its table of contents isn't all
    there, as when its copying stopped. Its table and one picture's start are read, no more: a picture lost here and
    there isn't seen."""
    try:
        with open(path, "rb") as f:
            return _pictures_listed(f, os.fstat(f.fileno()).st_size)
    except (OSError, struct.error):
        return None


def _pictures_listed(f, size: int) -> Optional[bool]:
    """pictures_in for the open file F of SIZE bytes. Dark Sun Recompiled's has_pictures (runtime/game_files.c) goes
    the same way. A struct.error where the file or its table ends too soon."""
    def at(offset: int, length: int) -> bytes:
        f.seek(offset)
        return f.read(length)

    if at(0, 4) != b"GFFI":
        return None
    table_at, = struct.unpack("<I", at(12, 4))
    table = at(table_at, size)
    lists, pos = [], 10  # (each kind's name and places, or for a ranged one the number of the chunk that holds them)
    for _ in range(struct.unpack_from("<H", table, 8)[0]):
        kind, count = struct.unpack_from("<4sI", table, pos)
        pos += 8
        if not kind[0]:
            return None  # (a table filled so far and no further)
        if count >> 31:
            _, index, runs = struct.unpack_from("<III", table, pos)
            pos += 12
            if sum(n for _, n in struct.iter_unpack("<II", _part(table, pos, 8 * runs))) != count & 0x7FFFFFFF:
                return None
            lists.append((kind, count & 0x7FFFFFFF, index))
            pos += 8 * runs
        else:
            lists.append((kind, list(struct.iter_unpack("<III", _part(table, pos, 12 * count))), None))
            pos += 12 * count
    if not lists:
        return None
    chunks = {number: (offset, length) for kind, entries, index in lists if kind == b"GFFI" and index is None
              for number, offset, length in entries}
    shown = False
    for kind, entries, index in lists:
        if index is None:
            places = [(offset, length) for _, offset, length in entries]
        elif index in chunks and chunks[index][1] >= 4 + 8 * entries:
            places = list(struct.iter_unpack("<II", _part(at(chunks[index][0] + 4, 8 * entries), 0, 8 * entries)))
        else:
            return None
        if any(offset < 28 or offset + length > size for offset, length in places):
            return None  # (28: the header's length)
        shown = shown or kind == b"BMP " and any(any(at(offset, min(length, 16))) for offset, length in places)
    return shown


def _part(data: bytes, start: int, length: int) -> bytes:
    """LENGTH bytes of DATA from START; a struct.error when it hasn't got them all."""
    if start + length > len(data):
        raise struct.error("ends too soon")
    return data[start:start + length]


def write_gff(template: bytes, chunks: Chunks, *, preserve_room=()) -> bytes:
    """Repack a region or script file, including any new ids and resized chunks.

    Keep the template's type order, physical order, header flags and choice of
    direct or ranged indexes. Rebuild GFFI chunks and the TOC from scratch.
    For types in preserve_room retain capacity for in-place updates, without
    including padding in the indexed length. Other unused space is discarded.
    """
    if template[:4] != b"GFFI":
        raise GffError("Missing GFFI signature")
    start, toc = struct.unpack_from("<II", template, 8)
    pos = toc + 10
    kinds, ranged = [], {}
    for _ in range(struct.unpack_from("<H", template, toc + 8)[0]):
        tag, count = struct.unpack_from("<4sI", template, pos)
        kind = tag.decode("latin1")
        kinds.append(kind)
        pos += 8
        if count >> 31:
            _, index, runs = struct.unpack_from("<III", template, pos)
            ranged[kind] = index
            pos += 12 + 8 * runs
        else:
            pos += 12 * count

    ids = {kind: [] for kind in kinds}
    for kind, n in chunks:
        if kind not in ids:
            raise GffError(f"No {kind!r} type in template")
        if kind != "GFFI":
            ids[kind].append(n)
    if ranged:
        ids["GFFI"] = list(ranged.values())
    for numbers in ids.values():
        numbers.sort()

    out = bytearray(template[:start])
    places = {}

    def put(key, data):
        places[key] = struct.pack("<II", len(out), len(data))
        out.extend(data)

    old = {(kind, n): offset for kind in kinds if kind != "GFFI"
           for n, (_, offset, _) in index_places(template, kind).items()}
    if preserve_room:
        starts = sorted(set(old.values()) | {toc, len(template)})
        capacity = {start: end - start for start, end in zip(starts, starts[1:])}
    keys = (key for key in chunks if key[0] != "GFFI")
    for key in sorted(keys, key=lambda k: old.get(k, len(template))):
        put(key, chunks[key])
        if key[0] in preserve_room and key in old:
            out.extend(bytes(max(0, capacity.get(old[key], 0) - len(chunks[key]))))
    for kind, index in sorted(ranged.items(), key=lambda pair: pair[1]):
        numbers = ids[kind]
        put(("GFFI", index), struct.pack("<I", len(numbers)) +
            b"".join(places[kind, n] for n in numbers))

    table = bytearray(struct.pack("<H", len(kinds)))
    for kind, numbers in ids.items():
        count = len(numbers)
        table += struct.pack("<4sI", kind.encode("latin1"), count | (int(kind in ranged) << 31))
        if kind in ranged:
            runs = []
            for n in numbers:
                if runs and runs[-1][0] + runs[-1][1] == n:
                    runs[-1][1] += 1
                else:
                    runs.append([n, 1])
            table += struct.pack("<III", count, ranged[kind], len(runs))
            for first, length in runs:
                table += struct.pack("<II", first, length)
        else:
            for n in numbers:
                table += struct.pack("<I", n) + places[kind, n]
    struct.pack_into("<II", out, 12, len(out), len(table) + 10)
    out += struct.pack("<II", 8, len(table) + 8) + table + b"\0\0"
    return bytes(out)


def index_places(data: bytes, ctype: str) -> Dict[int, Tuple[int, int, int]]:
    """{id: (where its offset and length are in DATA, offset, length)} for the chunks of CTYPE:
    where the file's index says each one is, and where that is said (to have it name another
    place: the game reads it there each time it loads the chunk)."""
    try:
        toc_offset, = struct.unpack_from("<I", data, 12)
        pos = toc_offset + 8
        type_count, = struct.unpack_from("<H", data, pos)
        pos += 2
        listed: Dict[Tuple[str, int], int] = {}
        wanted = None
        for _ in range(type_count):
            kind, count = struct.unpack_from("<4sI", data, pos)
            kind = kind.decode("latin1")
            pos += 8
            if count & 0x80000000:
                _, index, runs = struct.unpack_from("<III", data, pos)
                pos += 12
                ids: List[int] = []
                for _ in range(runs):
                    first, n = struct.unpack_from("<II", data, pos)
                    pos += 8
                    if len(ids) + n > len(data) // 8:  # (each id's place takes 8 bytes of the file: a
                        raise GffError(f"A run of {n} {kind!r} ids is longer than the file can index")  # corrupt count)
                    ids += range(first, first + n)
                if kind == ctype:
                    wanted = (index, ids)
                continue
            for _ in range(count):
                cid, = struct.unpack_from("<I", data, pos)
                listed[(kind, cid)] = pos + 4
                pos += 12
        out: Dict[int, Tuple[int, int, int]] = {}
        if wanted is None:
            for (kind, cid), at in listed.items():
                if kind == ctype:
                    out[cid] = (at,) + struct.unpack_from("<II", data, at)
            return out
        index, ids = wanted
        if ("GFFI", index) not in listed:
            raise GffError(f"No index chunk for {ctype!r}")
        base = struct.unpack_from("<I", data, listed[("GFFI", index)])[0] + 4
        for i, cid in enumerate(ids):
            at = base + 8 * i
            out[cid] = (at,) + struct.unpack_from("<II", data, at)
        return out
    except struct.error as e:
        raise GffError(f"Truncated GFF table of contents: {e}") from e


def rooms(data: bytes, ctype: str, left: Iterable[int] = ()) -> Dict[int, int]:
    """{id: the bytes from where each chunk of CTYPE starts to where the next chunk of any type
    (or the table of contents, or the file's end, or one of LEFT, where a chunk was once) does}: the room it has."""
    try:
        toc_offset, = struct.unpack_from("<I", data, 12)
        type_count, = struct.unpack_from("<H", data, toc_offset + 8)
    except struct.error as e:
        raise GffError(f"Truncated GFF table of contents: {e}") from e
    kinds, pos = [], toc_offset + 10
    for _ in range(type_count):
        try:
            kind, count = struct.unpack_from("<4sI", data, pos)
        except struct.error as e:
            raise GffError(f"Truncated GFF table of contents: {e}") from e
        kinds.append(kind.decode("latin1"))
        try:
            pos += 8 + (12 + 8 * struct.unpack_from("<I", data, pos + 16)[0] if count & 0x80000000 else 12 * count)
        except struct.error as e:  # (a ranged type's run count cut short too)
            raise GffError(f"Truncated GFF table of contents: {e}") from e
    starts = sorted({off for kind in kinds for _, off, _ in index_places(data, kind).values()}
                    | {toc_offset, len(data), *left})
    out: Dict[int, int] = {}
    for cid, (_, off, _) in index_places(data, ctype).items():
        after = next((s for s in starts if s > off), len(data))
        out[cid] = after - off
    return out


PLACE = struct.Struct("<4sII")  # (before each place CopyIndex adds: ADDED, its room, where its chunk was at first)
ADDED = b"DSOE"
REST = 5.0  # (seconds a place is left alone once its chunk has gone elsewhere)


class CopyIndex:
    """A copy of a game file the Loader writes chunks into while the game runs (the class outfits' pictures:
    sprites.Dresser in SEGOBJEX's copy, ravdress.RavDresser in OBJEX2.GFF): for each chunk of KINDS, keyed
    (kind, id), its place (index_places: where the index says it, offset, length) and its room (rooms), read again
    whenever the file has changed since it was last read or written here.

    The game reads a chunk's place and length together, 8 bytes in one read, and then the chunk: it may do so at any
    moment, and stop for any time between the two. So a chunk is never written over the one the index names: it goes
    whole into another place as big, and then its 8 bytes in the index are changed in one write. Whoever read them
    before finds the old chunk where it was. The places are added at the end of the file, past its table of contents,
    where the game doesn't look; one is used again when it was left REST ago and another since, so three do for a chunk
    changed now and then.

    GATE(lengths, change): calls change(), which changes the index, and says whether it did: the game reads the 8 bytes
    twice for a picture, and mustn't find a longer one the second time (loadgate.LoadGate)."""

    def __init__(self, path: str, kinds=("BMP ",), gate: Optional[Callable[[dict, Callable[[], None]], bool]] = None):
        self.path, self.kinds, self.gate = path, tuple(kinds), gate
        self.places: Dict[Tuple[str, int], Tuple[int, int, int]] = {}
        self.rooms: Dict[Tuple[str, int], int] = {}
        self._first: Dict[Tuple[str, int], int] = {}  # (where each chunk was at first)
        self._left: Dict[Tuple[str, int], List[Tuple[float, int]]] = {}  # (its places in the file no longer named: when
        # each was left, the longest ago first)
        self._next: Dict[Tuple[str, int], int] = {}  # (the place it goes to next, chosen and not named yet)
        self._stamp: Optional[Tuple[int, int, int]] = None  # (the file as last read or written here)

    @staticmethod
    def _stamp_of(st) -> Tuple[int, int, int]:
        return st.st_mtime_ns, st.st_size, st.st_ino  # (the file number too: a copy put in its place, #1011)

    def _now(self) -> Tuple[int, int, int]:
        return self._stamp_of(os.stat(self.path))

    def refresh(self) -> Tuple[bool, Optional[bytes]]:
        """(whether there is a copy to write in, the file's bytes if it was read again: then what any chunk
        in it shows is what the Loader wrote it as, not what was written here)."""
        try:
            stamp = self._now()
        except OSError:
            return False, None
        if stamp == self._stamp:
            return True, None
        try:
            with open(self.path, "rb") as f:
                data = f.read()
            places = {(kind, n): p for kind in self.kinds for n, p in index_places(data, kind).items()}
            contents, = struct.unpack_from("<I", data, 12)
            added = {key: PLACE.unpack_from(data, offset - PLACE.size) for key, (_, offset, _) in places.items()
                     if offset > contents and data.startswith(ADDED, offset - PLACE.size)}  # (by an earlier Loader)
            left = [first for _, _, first in added.values()]
            rooms_ = {(kind, n): r for kind in self.kinds for n, r in rooms(data, kind, left).items()}
        except (OSError, GffError, struct.error):
            return False, None
        rooms_.update({key: room for key, (_, room, _) in added.items()})
        self.places, self.rooms, self._stamp = places, rooms_, stamp
        self._first = {key: added[key][2] if key in added else offset for key, (_, offset, _) in places.items()}
        self._left, self._next = {}, {}
        return True, data

    def forget(self) -> None:
        """The file read again at the next refresh (what was read of it made no sense to the caller)."""
        self._stamp = None

    def read(self, kind: str, number: int) -> bytes:
        """The chunk as the copy has it now (KeyError: none; OSError: no copy)."""
        _, offset, length = self.places[kind, number]
        with open(self.path, "rb") as f:
            f.seek(offset)
            return f.read(length)

    def _place(self, f, key: Tuple[str, int]) -> int:
        """Where KEY's next chunk goes in the file F: a place it left long enough ago, else a new one at the end."""
        if key not in self._next:
            left = self._left.setdefault(key, [])
            if len(left) > 1 and time.monotonic() - left[0][0] >= REST:
                self._next[key] = left.pop(0)[1]
            else:
                self._next[key] = f.seek(0, os.SEEK_END) + PLACE.size
                f.write(PLACE.pack(ADDED, self.rooms[key], self._first[key]) + bytes(self.rooms[key]))
        return self._next[key]

    def write(self, chunks: Dict[Tuple[str, int], bytes]) -> bool:
        """CHUNKS ({(kind, id): bytes}) each in a place of its own no one reads, and then in the file's index; False
        (the index as it was) if one is not in it, or longer than its room (ROOMS: the room the copy itself has,
        whatever the caller reckons), or while the gate says no. The file opened must be the one the places were read
        from: another copy made since (the Loader preparing one while an outfit is updated, #1011) has its chunks
        elsewhere, and a write at the old places would land in other pictures; then nothing is written and the next
        refresh reads it."""
        if any(key not in self.places or len(chunk) > self.rooms.get(key, 0) for key, chunk in chunks.items()):
            return False
        try:
            with open(self.path, "r+b") as f:
                if self._stamp is None or self._stamp_of(os.fstat(f.fileno())) != self._stamp:
                    self.forget()
                    return False
                places = {key: (self.places[key][0], self._place(f, key), len(chunk)) for key, chunk in chunks.items()}
                for key, chunk in chunks.items():
                    f.seek(places[key][1])
                    f.write(chunk)
                f.flush()

                def change():
                    for entry, offset, length in places.values():
                        f.seek(entry)
                        f.write(struct.pack("<II", offset, length))
                        f.flush()  # (each in one write of its own)
                changed = True
                if self.gate is None:
                    change()
                else:
                    changed = self.gate({key: self.places[key][2] for key in chunks}, change)
                if changed:
                    for key in places:
                        self._left[key].append((time.monotonic(), self.places[key][1]))
                        del self._next[key]
                    self.places.update(places)
                number = os.fstat(f.fileno()).st_ino
            now = self._now()  # (after the close: some systems set the time then)
            if now[2] != number:  # (another file put at the path after the open: read at the next refresh)
                self.forget()
                return False
            self._stamp = now
        except OSError:
            self.forget()
            return False  # (tried again at the next update)
        return changed

    def holds(self, chunks: Dict[Tuple[str, int], bytes]) -> bool:
        """Whether the copy already holds each of CHUNKS as it is (and there are some)."""
        try:
            with open(self.path, "rb") as f:
                for key, chunk in chunks.items():
                    place = self.places.get(key)
                    if place is None or place[2] != len(chunk):
                        return False
                    f.seek(place[1])
                    if f.read(len(chunk)) != chunk:
                        return False
        except OSError:
            return False
        return bool(chunks)


REPLACE_TRIES, REPLACE_WAIT = 5, 0.05
COPY_MODE = 0o644  # (a copy of the game's files: as open() makes one with the usual umask)


def replace_retried(tmp: str, dest: str, look: Callable[[], None] = lambda: None, put: Optional[Callable[[str, str], None]] = None) -> None:
    """TMP put in DEST's place, again after a moment (5 tries, 50 ms apart, as
    launch.save_settings) when Windows refuses it: a virus scan holding the last DSUNLOG.EXE for a
    moment had the game start without the dice log. LOOK is called before every try, and stops it if it raises: a
    game can save in the slot during the wait (#1745). PUT: what puts it there, os.replace unless given."""
    for attempt in range(REPLACE_TRIES):
        look()
        try:
            (put or os.replace)(tmp, dest)
            return
        except PermissionError:
            if attempt == REPLACE_TRIES - 1:
                raise
            time.sleep(REPLACE_WAIT)


# what a system answers that can't flush a folder (some shared ones), or doesn't let this account open it
CANT_FLUSH = {errno.EINVAL, errno.ENOTSUP, errno.EOPNOTSUPP, errno.ENOSYS, errno.EBADF, errno.EISDIR, errno.EACCES, errno.EPERM}


def flush_folder(folder: str) -> None:
    """FOLDER's own entries flushed to the disk, where the system can (not Windows): without it a power cut
    may bring back the file a write has just replaced. OSError where the disk says it couldn't write them: what
    was put there may be gone tomorrow, so nothing may be deleted on the strength of it (#1761)."""
    if os.name == "nt":
        return
    try:
        fd = os.open(folder, os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    except OSError as e:
        if e.errno not in CANT_FLUSH:
            raise


def make_folder(folder: str) -> None:
    """os.makedirs, each new folder on the disk before anything in it counts. OSError where a link leads nowhere now, or
    the drive isn't there."""
    if looks.is_folder(folder):
        return
    if looks.is_link(folder):
        raise looks.away(folder)
    above = os.path.dirname(os.path.abspath(folder))
    if above == os.path.abspath(folder):
        raise FileNotFoundError(errno.ENOENT, "this drive isn't there now", folder)
    make_folder(above)
    os.makedirs(folder, exist_ok=True)
    flush_folder(above)


class Changed(OSError):
    """A save isn't what the caller saw there: another program has it now, and it isn't touched. KEPT: the name that
    what it saved has instead, where it couldn't be put back in its place."""

    def __init__(self, text: str, kept: Optional[str] = None):
        super().__init__(text + (f"; what it saved is in {kept}" if kept else ""))
        self.kept = kept


def _renamed(tmp: str, dest: str, linux: int, mac: int) -> bool:
    """TMP renamed DEST in the way the system's flag says, or False where this system or this drive has none."""
    try:
        libc = ctypes.CDLL(None, use_errno=True)
        if sys.platform == "darwin":
            failed = libc.renamex_np(os.fsencode(tmp), os.fsencode(dest), mac)
        else:
            failed = libc.renameat2(-100, os.fsencode(tmp), -100, os.fsencode(dest), linux)  # (-100: AT_FDCWD)
    except (AttributeError, OSError):
        return False
    if failed:
        error = ctypes.get_errno()
        if error in (errno.EINVAL, errno.ENOSYS, errno.ENOTSUP, errno.EOPNOTSUPP):
            return False
        raise OSError(error, os.strerror(error), tmp, None, dest)
    return True


def _rename_new(tmp: str, dest: str) -> bool:
    """TMP renamed DEST by the system's own renaming that writes over nothing (FileExistsError), or False where this
    system or this drive has none."""
    if os.name == "nt":
        os.rename(tmp, dest)
        return True
    return _renamed(tmp, dest, 1, 4)  # (RENAME_NOREPLACE, RENAME_EXCL)


# what ReplaceFileW answers: another program has the file for now (so it may be writing it), or this drive can't
HELD = {5, 32, 33, 1175, 1176}  # (ACCESS_DENIED, SHARING_VIOLATION, LOCK_VIOLATION, UNABLE_TO_REMOVE_REPLACED, _MOVE_REPLACEMENT)
CANT_REPLACE = {1, 50, 87, 120}  # (INVALID_FUNCTION, NOT_SUPPORTED, INVALID_PARAMETER, CALL_NOT_IMPLEMENTED)
HALF_DONE = 1177  # (UNABLE_TO_MOVE_REPLACEMENT_2: what was there has the other name already, and nothing its own)


def _swap(tmp: str, dest: str) -> Optional[str]:
    """TMP put in DEST's place, and what was there up to that very moment kept: its name now, or None, and nothing
    done, where this system or this drive has no such step."""
    if os.name != "nt":
        return tmp if _renamed(tmp, dest, 2, 2) else None  # (RENAME_EXCHANGE, RENAME_SWAP)
    fd, out = temporary_beside(dest)
    os.close(fd)
    os.remove(out)  # (a name nobody has)
    replace = ctypes.WinDLL("kernel32", use_last_error=True).ReplaceFileW
    replace.argtypes = [ctypes.c_wchar_p] * 3 + [ctypes.c_ulong, ctypes.c_void_p, ctypes.c_void_p]
    if replace(dest, tmp, out, 2 | 4, None, None):  # (REPLACEFILE_IGNORE_MERGE_ERRORS, _IGNORE_ACL_ERRORS)
        return out
    error = ctypes.get_last_error()
    if error in CANT_REPLACE:
        return None
    if error == HALF_DONE:
        try:
            put_new(out, dest)
        except OSError as e:
            raise Changed(f"{dest} is being changed by another program", out) from e
    if error in HELD or error == HALF_DONE:
        raise PermissionError(errno.EACCES, ctypes.FormatError(error), dest)
    raise ctypes.WinError(error)


def _holds(path: str, data: bytes) -> bool:
    """Whether PATH is surely a file with DATA in it."""
    try:
        return stat.S_ISREG(os.lstat(path).st_mode) and _there(path) == data
    except OSError:
        return False


def _put_instead(tmp: str, dest: str, data: bytes, instead: bytes) -> None:
    """TMP, with DATA in it, in DEST's place, where INSTEAD was at the last look. What another program saved there
    since comes out in the same step, goes back, and is Changed."""
    try:
        out = _swap(tmp, dest)
    except FileNotFoundError as e:
        raise Changed(f"{dest} is being changed by another program") from e
    if out is None:
        os.replace(tmp, dest)
    elif _holds(out, instead):
        _drop(out)
    else:
        raise Changed(f"{dest} is being changed by another program", _put_back(out, dest, data))


def _put_back(theirs: str, dest: str, ours: bytes) -> Optional[str]:
    """THEIRS, what another program saved, at DEST again in the place of OURS. One it saved over ours meanwhile is
    newer, and goes back in its turn. Where that can't be done: the name it is kept by."""
    for attempt in range(REPLACE_TRIES):
        try:
            put = _there(theirs) if stat.S_ISREG(os.lstat(theirs).st_mode) else None
            out = _swap(theirs, dest)
        except FileNotFoundError:  # (it took ours away)
            with contextlib.suppress(OSError):
                put_new(theirs, dest)
                return None
        except OSError:
            time.sleep(REPLACE_WAIT)
        else:
            if out is None:
                break
            if _holds(out, ours):
                _drop(out)
                return None
            if put is None:
                theirs = out
                break
            theirs, ours = out, put
    for n in range(1, 1000):
        kept = f"{dest}.kept-{n}"
        try:
            put_new(theirs, kept)
            return kept
        except FileExistsError:
            continue
        except OSError:
            break
    return theirs


def _drop(path: str) -> None:
    """PATH, no use any more, deleted; again after a moment where a virus scan holds it."""
    for _ in range(REPLACE_TRIES):
        try:
            return os.remove(path)
        except FileNotFoundError:
            return
        except OSError:
            time.sleep(REPLACE_WAIT)


def put_new(tmp: str, dest: str) -> None:
    """TMP renamed DEST in one step that never writes over anything there: FileExistsError then."""
    if _rename_new(tmp, dest):
        return
    try:
        os.link(tmp, dest)
    except FileExistsError:
        raise
    except OSError:  # (no hard links there either: the name is claimed with an empty file, and that one replaced.
        #   A stop between the two leaves it empty, and a game that saves there in that instant is written over)
        with _claimed(dest):
            if os.path.getsize(dest):
                raise FileExistsError(errno.EEXIST, os.strerror(errno.EEXIST), dest)
            os.replace(tmp, dest)
    else:
        os.unlink(tmp)


@contextlib.contextmanager
def _claimed(path: str):
    """PATH made as an empty file, for its name to be this caller's alone (FileExistsError: it is another's), and
    something put in its place. Taken away again if that failed."""
    os.close(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, COPY_MODE))
    try:
        yield
    except BaseException:
        with contextlib.suppress(OSError):
            if not os.path.getsize(path):
                os.remove(path)
        raise


def write_new(dest: str, data: bytes, look: Callable[[], None] = lambda: None, when: Optional[int] = None) -> None:
    """write_atomic for a file that must not be there yet: FileExistsError, and nothing written, if it is, even one
    that came a moment ago. Nothing can be lost by it, whoever else writes in the folder."""
    _write(dest, data, look, when, put_new)


def write_save(dest: str, data: bytes, instead: Optional[bytes], look: Callable[[], None] = lambda: None,
               when: Optional[int] = None) -> None:
    """write_atomic for a save or roster of the player's: where DEST is a link (a slot kept in a synced folder),
    the file it leads to is written and the link stays. INSTEAD: what the caller read there (None: nothing, however
    it is spelt), and has seen to; anything else there by now is somebody's, and Changed, even one that came
    after the last look (_put_instead). LOOK: the caller's own last
    look."""
    to = looks.real(dest) if looks.is_link(dest) else dest

    def last():
        look()
        if instead is None and not looks.is_link(dest) and find_file(os.path.dirname(dest) or ".", os.path.basename(dest), sure=True) \
                or _there(dest) != instead:
            raise Changed(f"{dest} is being changed by another program")
    _write(to, data, last, when, put_new if instead is None else lambda tmp, dest: _put_instead(tmp, dest, data, instead))


def _there(path: str) -> Optional[bytes]:
    try:
        with open(path, "rb") as f:
            return f.read()
    except FileNotFoundError:
        return None


def write_atomic(dest: str, data: bytes, look: Callable[[], None] = lambda: None, when: Optional[int] = None) -> None:
    """DATA written to DEST whole or not at all: into a temporary file of this write's own beside
    it (two writers of one copy, the window and `play`, never share one), then put in its place
    (replace_retried). A write that fails (a full disk; on Windows DEST held open by the game or an
    antivirus) leaves no temporary file behind (a copy's is megabytes) and DEST as it was. Flushed
    to the disk before it is put in place, and its folder after. A new file is readable by all as an
    ordinary file is (temporary_beside's is the owner's alone); one written over keeps its
    permissions, but for the owner's, who can always read and write it. A link at DEST is replaced,
    never followed (a copy's could lead to the game's own file): a save's writers use write_save. LOOK is called
    last, the new file ready beside DEST, and stops the write if it raises. WHEN: the file's time, in nanoseconds."""
    _write(dest, data, look, when, os.replace)


def _write(dest: str, data: bytes, look: Callable[[], None], when: Optional[int], put: Callable[[str, str], None]) -> None:
    try:
        mode = os.stat(dest, follow_symlinks=False)
        mode = COPY_MODE if stat.S_ISLNK(mode.st_mode) else mode.st_mode & 0o777 | 0o600
    except OSError:
        mode = COPY_MODE
    fd, tmp = temporary_beside(dest)
    written = kept = None
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, mode)
        if when is not None:
            os.utime(tmp, ns=(when, when))
        written = _written(tmp)

        def last():
            look()
            if written != _written(tmp):
                raise Changed(f"{tmp} is being changed by another program")
        replace_retried(tmp, dest, last, put)
        flush_folder(os.path.dirname(dest) or ".")
    except Changed as e:
        kept = e.kept
        raise
    finally:
        with contextlib.suppress(OSError):
            if kept != tmp and written in (None, _written(tmp)):
                os.remove(tmp)


def _written(path: str) -> Tuple[int, int]:
    """What tells the file PATH from another put there since, or from itself cut off or written to."""
    found = os.lstat(path)
    return found.st_size, found.st_mtime_ns
