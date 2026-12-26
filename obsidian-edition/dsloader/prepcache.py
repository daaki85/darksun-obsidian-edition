"""The start's copies kept from one start to the next (both games): a copy of a game file with the mod's
additions is built again only when something it is made from has changed.

Making Wake of the Ravager's copies took about 17 seconds at every start (2026-11-29: its scripts' copy
with the portraits made smaller, its objects' with the party's figures redrawn and its resources' with the
inventory pictures, each the same as the last start's), Shattered Lands' about 2. Each copy now has a
record in its folder's CACHE_FILE: the KEY it was built from and its own size and time, with what its
writer returned. A start whose key and copy are both as recorded keeps the copy and skips the build.

The key (`key`) is made from:
- the mod's own code and data (dsloader's files, every one's bytes: code_digest), so a new release, or
  any change to a writer, builds every copy again;
- the game files the writers read (`game_files`: the folders' GFF, EXE and BIN files, size and time, the
  roster and saves left out, which the game writes as it is played and no copy is made from);
- whatever else the caller gives (the switches, the copy's name, the other game's folder).

Shattered Lands' new areas are built into its finished copies (areas.install), so none of them is as its own
record says at the next start: that start's copies are kept together (`all_kept`, `note_all`), by one record of
every one of them.

A copy whose record is wrong or missing, or a record file that can't be read, is simply built again."""

import hashlib
import json
import os
from typing import Any, Callable, Dict, Iterable, Optional, Tuple

from . import files, gff

CACHE_FILE = "PREPCACHE.JSON"
HERE = os.path.dirname(os.path.abspath(__file__))
# files of the game folders no copy is made from: the roster and saves (changed by every play), the
# sequel's own sheet files (ravager.SHEET_FILES) and Shattered Lands' save files
PLAYED_FILES = frozenset({"CHARSAVE.GFF", "DARKRUN.GFF", "DARKSAVE.GFF", "BACKSAVE.GFF",
                          "RAVITEMS.GFF"})  # (the last the Loader's own, beside the saves: ravager.share_added)
READ_SUFFIXES = (".GFF", ".EXE", ".BIN")

_CODE: Optional[str] = None


def code_digest(folder: str = HERE) -> str:
    """The digest of FOLDER's files (dsloader: the code, the zips and data it holds), their names and
    bytes; kept for the run (the code doesn't change under a running Loader)."""
    global _CODE
    if _CODE is not None and folder == HERE:
        return _CODE
    h, count = hashlib.sha256(), 0
    for root, dirs, files in os.walk(folder):
        dirs[:] = sorted(d for d in dirs if d != "__pycache__")
        for name in sorted(files):
            if name.endswith((".pyc", ".pyo")):
                continue
            path = os.path.join(root, name)
            count += 1
            h.update(os.path.relpath(path, folder).replace(os.sep, "/").encode("utf-8", "replace") + b"\0")
            try:
                with open(path, "rb") as f:
                    h.update(hashlib.sha256(f.read()).digest())
            except OSError:
                h.update(b"?")
    # (no files read, the code somewhere it can't be walked: a key never met again, so nothing is kept)
    digest = h.hexdigest() if count else "unread-" + os.urandom(16).hex()
    if folder == HERE:
        _CODE = digest
    return digest


def game_files(folder: Optional[str]) -> list:
    """FOLDER's GFF, EXE and BIN files the copies may be made from, each (name, size, time); the roster
    and saves (PLAYED_FILES, the .SAV files) left out. [] for no folder."""
    if not folder:
        return []
    out = []
    try:
        names = sorted(os.listdir(folder))
    except OSError:
        return [("?", folder, os.urandom(16).hex())]  # (as code_digest's: nothing is kept)
    for name in names:
        upper = name.upper()
        if upper in PLAYED_FILES or not upper.endswith(READ_SUFFIXES):
            continue
        try:
            st = os.stat(os.path.join(folder, name))
        except OSError:
            continue
        out.append((upper, st.st_size, st.st_mtime_ns))
    return out


def file_stamp(path: Optional[str]) -> Any:
    """PATH's size and time, or None if it isn't there (a single input file, such as the party
    transfer's objects)."""
    if not path:
        return None
    try:
        st = os.stat(path)
    except OSError:
        return None
    return [st.st_size, st.st_mtime_ns]


def key(folders: Iterable[Optional[str]], *extra: Any) -> str:
    """The key of a copy made from FOLDERS' game files, the mod's code and EXTRA (JSON-able: sets as
    sorted lists)."""
    parts = {"code": code_digest(),
             "games": [[os.path.abspath(f) if f else None, game_files(f)] for f in folders],
             "extra": [_plain(x) for x in extra]}
    return hashlib.sha256(json.dumps(parts, sort_keys=True, default=str).encode()).hexdigest()


def _plain(x: Any) -> Any:
    if isinstance(x, (set, frozenset)):
        return sorted(str(v) for v in x)
    if isinstance(x, dict):
        return {str(k): _plain(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_plain(v) for v in x]
    return x


def _read(folder: str) -> Dict[str, dict]:
    try:
        with open(os.path.join(folder, CACHE_FILE), encoding="utf-8") as f:
            records = json.load(f)
    except (OSError, ValueError):
        return {}
    return records if isinstance(records, dict) else {}


def _write(folder: str, records: Dict[str, dict]) -> None:
    try:
        gff.write_atomic(os.path.join(folder, CACHE_FILE), json.dumps(records, indent=1, sort_keys=True).encode())
    except OSError:
        pass  # (no record: the next start builds the copy again, nothing worse)


def kept(dest: str, made_from: str) -> Tuple[bool, Any]:
    """Whether DEST is the copy built from key MADE_FROM (its record says so and the copy is still the
    size and time recorded), and what its writer returned then."""
    record = _read(os.path.dirname(dest)).get(os.path.basename(dest))
    if not isinstance(record, dict) or record.get("key") != made_from:
        return False, None
    stamp = file_stamp(dest)
    if stamp is None or stamp != record.get("stamp"):
        return False, None
    if "result" not in record:  # (a record without its writer's result is a miss: built again, #1121; a stored null is kept)
        return False, None
    return True, record["result"]


def note(dest: str, made_from: str, result: Any = None) -> None:
    """DEST recorded as built from key MADE_FROM, with its writer's RESULT (JSON-able)."""
    folder = os.path.dirname(dest)
    records = _read(folder)
    stamp = file_stamp(dest)
    if stamp is None:
        records.pop(os.path.basename(dest), None)
    else:
        records[os.path.basename(dest)] = {"key": made_from, "stamp": stamp, "result": _plain(result)}
    _write(folder, records)


def forget(dest: str) -> None:
    """DEST's record taken away (its copy removed, or built otherwise)."""
    folder = os.path.dirname(dest)
    records = _read(folder)
    if records.pop(os.path.basename(dest), None) is not None:
        _write(folder, records)


def built(dest: str, made_from: str, build: Callable[[], Any]) -> Any:
    """DEST as built from key MADE_FROM: the copy kept if it is (`kept`), else BUILD() run (it writes
    DEST and returns what its caller wants back, JSON-able) and recorded. Returns BUILD's result, the
    recorded one for a kept copy. A BUILD that raises leaves no record, nor does one that went on without a game
    file it couldn't read: what that gave would be missing from the copy for as long as it is kept."""
    ok, result = kept(dest, made_from)
    if ok:
        return result
    forget(dest)  # (a build that fails half way: no record of an older one left standing)
    with files.unread() as missed:
        result = build()
    if not missed:
        note(dest, made_from, result)
    return result


def all_kept(folder: str, name: str, made_from: str, copies: Iterable[str]) -> Tuple[bool, Any]:
    """Whether FOLDER's COPIES are all as the start recorded under NAME left them, built from key MADE_FROM
    (one it had not made still not there), and the result recorded with them."""
    record = _read(folder).get(name)
    if not isinstance(record, dict) or record.get("key") != made_from or "result" not in record:
        return False, None
    if record.get("stamps") != {c: file_stamp(os.path.join(folder, c)) for c in copies}:
        return False, None
    return True, record["result"]


def note_all(folder: str, name: str, made_from: str, copies: Iterable[str], result: Any) -> None:
    """FOLDER's COPIES as they are now recorded under NAME as built from key MADE_FROM, with RESULT."""
    records = _read(folder)
    records[name] = {"key": made_from, "result": _plain(result),
                     "stamps": {c: file_stamp(os.path.join(folder, c)) for c in copies}}
    _write(folder, records)
