"""The game's saves kept a second time under the names they have in the game.

The game keeps its saves as SAVE01.SAV to SAVE10.SAV, and with the Loader's four pages
(savepages.py) SAVB, SAVC and SAVD01.SAV to 10.SAV too, in its folder or, with GOG's, in
cloud_saves (the fifth page, QUICK, SAVQ: quicksave.py's quick saves and autosaves, is left out:
its slots are written over in turn, so their copies would only come and go). Only the game's own list says which is which: the name typed for each is inside
the file (its STXT chunk). The Loader copies each into its own folder NAMED, as "Page 2 slot 05 -
Before Scar's battle.SAV", whenever the game writes one, one copy for each slot: a slot saved over
has its copy replaced. COPIED_FROM says which game folder each copy is of: a copy of another's, or one that isn't
known, is kept as "Replaced - ..." instead, and so is one later than the save now in the slot. A copy can be put back in a slot (to be loaded from the game's list) with
`restore`.

Wake of the Ravager's saves (`wotr=True`) the same way, into a folder of their own, NAMED_WOTR: its four
pages of ten (DSCLOG2's PgUp and PgDn; its quick saves' page, SAVQ, left out as Shattered Lands'), a save
told by its sheet table (SAVE 6: 17 sheets of 42h bytes, or the Loader's 48h, ravager.SHEET_SIZE). A copy
put back in a slot is made the Loader's 48h sheets first (ravager.resized_chunks), as the Loader makes
every save of the sequel's folder as it starts the game (ravager.widen_files).
"""

import json
import os
import re
import secrets
import stat
from typing import Dict, List, Optional, Tuple

from . import folderlock, ownsaves
from .files import find_file
from .gff import GffError, read_gff, write_atomic, write_save
from .savefile import party_chunks

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(HERE, "Named saves")
NAMED_WOTR = os.path.join(HERE, "Named saves (Wake of the Ravager)")
WOTR_PAGES = 4  # (the sequel's save window: four pages of ten, as SL's: DSCLOG2's MORE SAVES)
PAGES = ("SAVE", "SAVB", "SAVC", "SAVD")  # page 1 (the game's own) to 4 (not the QUICK page, SAVQ)
SLOTS = 10
COPIED_FROM = "copied-from.json"  # (in the copies' folder: {"page-slot": the game folder its save is of, _origin})
FOLDER_ID = "obsidian-edition.folder"  # (beside the saves copied: a number of the folder's own)
NAME_CHUNK = ("STXT", 1)
NAME_MOST = 60  # letters of a save's name in its copy's (the games' own have at most 44; a file's name has a limit)
UNSAFE = re.compile(r'[<>:"/\\|?*\x00-\x1f]')  # (not in a Windows file name)
COPY = re.compile(r"^Page ([1-4]) slot (\d\d) - .*\.SAV$", re.IGNORECASE)


def slot_file(page: int, slot: int) -> str:
    """The game's file for PAGE (1-4) and SLOT (1-10)."""
    return f"{PAGES[page - 1]}{slot:02d}.SAV"


def saves_dir(game_dir: str, wotr: bool = False, overlay: bool = True) -> str:
    """The folder the game writes its saves to: GOG's cloud_saves where the engine mounts it over the game
    folder (OVERLAY: Shattered Lands in DOSBox or DOSBox-X, launch.saves_overlay), else the game folder
    (Wake of the Ravager's configuration mounts no overlay; Dark Sun Recompiled's C: is the game folder).
    A folder of the saves' own (ownsaves: RecompLauncher's) comes before either."""
    own = ownsaves.folder(game_dir)
    if own:
        return own
    cloud = os.path.join(game_dir, "cloud_saves")
    return cloud if overlay and not wotr and os.path.isdir(cloud) else game_dir


def _maybe_file(path: str) -> bool:
    """PATH a file, or one that may be (its metadata unread: a stat refused or failing): never taken for a slot
    with no save, so nothing writes over it unasked (Codex's #957 review)."""
    try:
        return stat.S_ISREG(os.stat(path).st_mode)
    except (FileNotFoundError, NotADirectoryError):
        return False
    except OSError:
        return True


def _taken(path: str) -> bool:
    """PATH there (a file, a folder, a link even one going nowhere): a backup's name a restore can't write to.
    Free only when it is known not to be there; any other error (a disk's EIO, a refused look) raised, for the
    restore to stop and say so, never taken for a free name and an earlier backup written over (Codex's #1036)."""
    try:
        os.lstat(path)
    except (FileNotFoundError, NotADirectoryError):
        return False
    return True


def existing_slot(folder: str, name: str) -> Optional[str]:
    """FOLDER's file NAME as spelt on disk (the exact spelling first where two differ only in case), or None.
    (Not os.path.isfile on NAME: on Windows that is true for any case, and a write to it renames the file.)
    A slot that can't be checked is never taken for an empty one (Codex's #957): a folder that can't be listed
    (on Linux, write and search without read) still holds NAME if it is there, and a file whose metadata can't
    be read is taken as there (its read, or the restore, then fails and says so)."""
    try:
        exact = name in os.listdir(folder)
    except OSError:
        path = os.path.join(folder, name)
        return path if _maybe_file(path) else None
    if exact and _maybe_file(os.path.join(folder, name)):
        return os.path.join(folder, name)
    found = find_file(folder, name)
    return found if found and _maybe_file(found) else None


def visible_save(game_dir: str, name: str, wotr: bool, overlay: bool = True) -> Optional[str]:
    """The save file NAME as the game sees it (saves_dir's over the game folder's), or None."""
    for folder in dict.fromkeys((saves_dir(game_dir, wotr, overlay), game_dir)):
        path = existing_slot(folder, name)
        if path:
            return path
    return None


def slot_path(game_dir: str, page: int, slot: int, wotr: bool = False, overlay: bool = True) -> Optional[str]:
    return visible_save(game_dir, slot_file(page, slot), wotr, overlay)


def _wotr_save(chunks) -> None:
    """ValueError unless CHUNKS are a Wake of the Ravager save's (its sheet table, 17 sheets)."""
    from . import ravager
    if len(chunks.get(ravager.SHEETS_CHUNK, b"")) not in {ravager.SHEETS_COUNT * size for size in ravager.BACKUP}:
        raise ValueError("not a Wake of the Ravager save")


def save_name(data: bytes, wotr: bool = False) -> Optional[str]:
    """The name typed for a save in the game (WOTR: Wake of the Ravager), or None if DATA isn't one."""
    try:
        chunks = read_gff(data)
        if wotr:
            _wotr_save(chunks)
        else:
            party_chunks(chunks, shattered_lands=True)  # (whichever game is attached, #757)
        text = chunks.get(NAME_CHUNK)
    except (GffError, ValueError, IndexError, KeyError):
        return None
    if text is None:
        return None
    return text.split(b"\0", 1)[0].decode("cp437", "replace").strip()


def copy_name(page: int, slot: int, name: str) -> str:
    """The copy's file name: "Page 2 slot 05 - NAME.SAV" (characters Windows won't take as _, a long name cut)."""
    name = UNSAFE.sub("_", name)[:NAME_MOST].rstrip(". ") or "no name"
    return f"Page {page} slot {slot:02d} - {name}.SAV"


def _copies(folder: str) -> Dict[Tuple[int, int], List[str]]:
    out: Dict[Tuple[int, int], List[str]] = {}
    if os.path.isdir(folder):
        for entry in os.listdir(folder):
            m = COPY.match(entry)
            if m:
                out.setdefault((int(m.group(1)), int(m.group(2))), []).append(entry)
    return out


def _same_bytes(copy: str, data: bytes) -> bool:
    try:
        with open(copy, "rb") as f:
            return f.read() == data
    except OSError:
        return False


def sync(game_dir: str, folder: str = NAMED, wotr: bool = False, overlay: bool = True) -> List[str]:
    """Each of the game's saves copied into FOLDER under its name, where its copy is missing or not
    the same save (even if its timestamp and size match); a slot's copy under another name (the
    slot saved over) is replaced, one of another game folder's slot (COPIED_FROM) or of a later save kept. A save still being
    written waits for a later call (ownsaves.finished), an area test's are left out (areatest.waiting). The copies made.
    WOTR: Wake of the Ravager's."""
    from . import areatest  # (it needs the maps' modules, and theirs need this one)
    copies, origins = _copies(folder), _origins(folder)
    own = ownsaves.folder(game_dir)  # (with one, nothing is written in the game's folder)
    made: List[str] = []
    for page in range(1, (WOTR_PAGES if wotr else len(PAGES)) + 1):
        for slot in range(1, SLOTS + 1):
            path = slot_path(game_dir, page, slot, wotr, overlay)
            if path is None:
                continue
            existing = copies.get((page, slot), [])
            try:
                read = ownsaves.finished(path)
            except OSError:
                continue
            if read is None:
                continue
            data, stamp = read
            if areatest.waiting(os.path.dirname(path)):
                continue
            if len(existing) == 1 and _same_bytes(os.path.join(folder, existing[0]), data):
                continue
            name = save_name(data, wotr)
            if name is None:
                continue  # (being written, or not a save)
            target, key, there = copy_name(page, slot, name), f"{page}-{slot}", os.path.dirname(path)
            try:
                origin = _origin(there, new=not own or there == own)
                os.makedirs(folder, exist_ok=True)
                known = origin and origins.get(key) == origin
                for old in list(existing):
                    try:  # (not an earlier save than the slot's: a backup of the game was put back)
                        if not known or os.stat(os.path.join(folder, old)).st_mtime_ns >= stamp:
                            _keep_replaced(folder, old)
                            existing.remove(old)
                    except FileNotFoundError:  # (the player took it away just now)
                        existing.remove(old)
                target_path = os.path.join(folder, target)
                write_atomic(target_path, data, when=stamp)
                if origin and origins.get(key) != origin:
                    origins[key] = origin
                    write_atomic(os.path.join(folder, COPIED_FROM), json.dumps(origins, indent=1).encode())
                for old in existing:
                    if os.path.normcase(old) != os.path.normcase(target):
                        os.remove(os.path.join(folder, old))
            except OSError:
                continue
            made.append(target)
    return made


def _origin(folder: str, new: bool) -> Optional[List[str]]:
    """FOLDER, as COPIED_FROM tells it from another that has stood at its path (a game installed again, a drive's
    letter another disk's) and from a copy of it: its path and the number in its FOLDER_ID, given now if it has none
    (NEW: it may be). None if it can't be told. (The system's own number for a folder goes to the next one made.)"""
    path = os.path.join(folder, FOLDER_ID)
    try:
        with open(path, encoding="ascii") as f:
            number = f.read(64)
    except FileNotFoundError:
        number = ""
    except (OSError, ValueError):
        return None
    if not re.fullmatch("[0-9a-f]{32}", number):
        if not new:
            return None
        number = secrets.token_hex(16)
        try:
            write_atomic(path, number.encode())
        except OSError:
            return None
    return [os.path.realpath(folder), number]


def _origins(folder: str) -> Dict[str, List]:
    try:
        with open(os.path.join(folder, COPIED_FROM), encoding="utf-8") as f:
            said = json.load(f)
    except (OSError, ValueError):
        return {}
    return said if isinstance(said, dict) else {}


def _keep_replaced(folder: str, old: str) -> None:
    """The copy OLD in FOLDER kept as "Replaced - ...", once: a player who goes from one engine to the other and
    back (each with saves of its own) doesn't get another each time."""
    path, base = os.path.join(folder, old), f"Replaced - {old}"[:-len(".SAV")]
    with open(path, "rb") as f:
        data = f.read()
    if any(name.startswith(base) and _same_bytes(os.path.join(folder, name), data) for name in os.listdir(folder)):
        os.remove(path)
    else:
        os.replace(path, _free(folder, base + ".SAV"))


def _free(folder: str, name: str) -> str:
    """The path in FOLDER for a save kept as NAME, "(2)" and on added while that is taken."""
    base, n = name[:-len(".SAV")], 2
    while _taken(os.path.join(folder, name)):
        name, n = f"{base} ({n}).SAV", n + 1
    return os.path.join(folder, name)


def slot_name(game_dir: str, page: int, slot: int, wotr: bool = False, overlay: bool = True) -> Optional[str]:
    """The name of the save in a slot now, or None for an empty one."""
    path = slot_path(game_dir, page, slot, wotr, overlay)
    try:
        with open(path, "rb") as f:
            return save_name(f.read(), wotr) or ""
    except (OSError, TypeError):
        return None


def replaced_name(page: int, slot: int, name: str) -> str:
    """The file the save a restore replaces is kept as: "Replaced - Page 1 slot 05 - NAME.SAV" (not
    a slot's copy, so sync never replaces it)."""
    return "Replaced - " + copy_name(page, slot, name)


def is_wotr_save(path: str) -> bool:
    """PATH is a Wake of the Ravager save (a named copy of one, or the game's own)."""
    try:
        with open(path, "rb") as f:
            return save_name(f.read(), True) is not None
    except OSError:
        return False


def restore(copy: str, game_dir: str, page: int, slot: int, folder: str = NAMED, wotr: bool = False,
            overlay: bool = True) -> str:
    """A named copy (or any save file) put in the game's PAGE and SLOT, to be loaded from its list.
    The slot's save, if any, is kept first in FOLDER (replaced_name; "(2)" and on if that is taken),
    written whole before the slot is touched (a failure leaves no part-written backup):
    the slot's own named copy is replaced at the next sync, as for any slot saved over. Written
    through a temporary file, so a failure leaves the slot as it was and no temporary file. Its
    name in the game. ValueError if it isn't a save, OSError while another Loader or its game has the saves."""
    with open(copy, "rb") as f:
        data = f.read()
    name = save_name(data, wotr)
    if name is None:
        raise ValueError(f"{os.path.basename(copy)} isn't a {'Wake of the Ravager' if wotr else 'Shattered Lands'} save")
    if not (1 <= page <= (WOTR_PAGES if wotr else len(PAGES)) and 1 <= slot <= SLOTS):
        raise ValueError("no such page or slot")
    if wotr:  # (the Loader's sheets, as every save of the sequel's folder: ravager.widen_files)
        from . import icons, ravager
        wide = ravager.resized_chunks(read_gff(data), ravager.SHEET_SIZE)
        if wide:
            data = icons.with_chunks(data, wide)
    to = saves_dir(game_dir, wotr, overlay)
    os.makedirs(to, exist_ok=True)  # (a folder of the saves' own is first made by a start: ownsaves.bring)
    with folderlock.asked(to, "a Loader putting a save in a slot"):
        filename = slot_file(page, slot)
        path = existing_slot(to, filename) or os.path.join(to, filename)
        there = None
        old = slot_path(game_dir, page, slot, wotr, overlay)
        if old is not None:
            with open(old, "rb") as f:
                before = f.read()
            there = before if old == path else None
            if before != data:
                os.makedirs(folder, exist_ok=True)
                kept = _free(folder, replaced_name(page, slot, save_name(before, wotr) or "no name"))
                write_atomic(kept, before)  # (whole or not at all: a part-written copy would be taken for a backup)
                try:
                    stamp = os.stat(old).st_mtime
                    os.utime(kept, (stamp, stamp))  # (the date the slot was saved, as a copy keeps)
                except OSError:
                    pass
        write_save(path, data, there)
    return name
