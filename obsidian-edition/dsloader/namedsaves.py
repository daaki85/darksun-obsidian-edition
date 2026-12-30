"""The game's saves kept a second time under the names they have in the game.

The game keeps its saves as SAVE01.SAV to SAVE10.SAV, and with the Loader's four pages
(savepages.py) SAVB, SAVC and SAVD01.SAV to 10.SAV too, in its folder or, with GOG's, in
cloud_saves (the fifth page, QUICK, SAVQ: quicksave.py's quick saves and autosaves, is left out:
its slots are written over in turn, so their copies would only come and go). Only the game's own list says which is which: the name typed for each is inside
the file (its STXT chunk). The Loader copies each into its own folder NAMED, as "Page 2 slot 05 -
Before Scar's battle.SAV", whenever the game writes one, one copy for each slot. A slot saved over has its earlier
copy moved to EARLIER, in the same folder. A copy can be put back in a slot (to be loaded from the game's list) with
`restore`, and what the slot had is kept in EARLIER too.

NOTHING HERE IS EVER WRITTEN OVER OR DELETED, but for a second copy of the very same bytes. So it needn't be known
which game a copy is of, which save is the later one, or who else is copying: whatever is wrong about those, a save
is in the one place or the other. (Until 12-26 a copy was replaced where it was known to be the same slot's earlier
save, by its folder, its number and its date, and each way to know it could be wrong: #1746 to #1750, #1757.)

Wake of the Ravager's saves (`wotr=True`) the same way, into a folder of their own, NAMED_WOTR: its four
pages of ten (DSCLOG2's PgUp and PgDn; its quick saves' page, SAVQ, left out as Shattered Lands'), a save
told by its sheet table (SAVE 6: 17 sheets of 42h bytes, or the Loader's 48h, ravager.SHEET_SIZE). A copy
put back in a slot is made the Loader's 48h sheets first (ravager.resized_chunks), as the Loader makes
every save of the sequel's folder as it starts the game (ravager.widen_files).
"""

import errno
import itertools
import os
import re
import stat
import time
from typing import Dict, Iterable, Iterator, List, Optional, Tuple

from . import folderlock, look, ownsaves
from .files import find_file
from .gff import Changed, GffError, flush_folder, make_folder, put_new, read_gff, replace_retried, write_new, write_save
from .savefile import SL_PARTY, party_chunks

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMED = os.path.join(HERE, "Named saves")
NAMED_WOTR = os.path.join(HERE, "Named saves (Wake of the Ravager)")
WOTR_PAGES = 4  # (the sequel's save window: four pages of ten, as SL's: DSCLOG2's MORE SAVES)
PAGES = ("SAVE", "SAVB", "SAVC", "SAVD")  # page 1 (the game's own) to 4 (not the QUICK page, SAVQ)
SLOTS = 10
EARLIER = "Earlier saves"  # (in the copies' folder: what the slots had before, each with its date)
NAME_CHUNK = ("STXT", 1)
NAME_MOST = 60  # letters of a save's name in its copy's (the games' own have at most 44; a file's name has a limit)
STEM_MOST = 200  # ... and bytes of a copy's (the player may give it another), so that its date and a number go on it
UNSAFE = re.compile(r'[<>:"/\\|?*\x00-\x1f]')  # (not in a Windows file name)
COPY = re.compile(r"^Page ([1-4]) slot (\d\d) - .*\.SAV$", re.IGNORECASE)


def slot_file(page: int, slot: int) -> str:
    """The game's file for PAGE (1-4) and SLOT (1-10)."""
    return f"{PAGES[page - 1]}{slot:02d}.SAV"


def saves_dir(game_dir: str, wotr: bool = False, overlay: bool = True, sure: bool = False) -> str:
    """The folder the game writes its saves to: GOG's cloud_saves where the engine mounts it over the game
    folder (OVERLAY: Shattered Lands in DOSBox or DOSBox-X, launch.saves_overlay), else the game folder
    (Wake of the Ravager's configuration mounts no overlay; Dark Sun Recompiled's C: is the game folder).
    A folder of the saves' own (ownsaves: RecompLauncher's) comes before either. While a game runs there, the one it was
    started with, though another came or it went since (#1806: folderlock). SURE, for one that writes there: an
    OSError where it can't be told which it is, or where the running game's isn't there now."""
    own, mounted = ownsaves.folder(game_dir, sure), folderlock.cloud_mounted(game_dir)
    plays = own if own and folderlock.saves_base(game_dir) else mounted
    if plays and sure and not look.is_folder(plays):
        raise look.away(plays)
    if own or mounted is not None:
        return own or mounted or game_dir
    cloud = os.path.join(game_dir, "cloud_saves")
    if not overlay or wotr:
        return game_dir
    if not sure:
        return cloud if os.path.isdir(cloud) else game_dir
    if look.is_folder(cloud):
        return cloud
    if look.is_link(cloud):
        raise look.away(cloud)
    return game_dir


def _maybe_file(path: str) -> bool:
    """PATH a file, or one that may be (its metadata unread: a stat refused or failing): never taken for a slot
    with no save, so nothing writes over it unasked (Codex's #957 review)."""
    try:
        there = look.found(path)
    except OSError:
        return True
    return there is not None and stat.S_ISREG(there.st_mode)


def existing_slot(folder: str, name: str, sure: bool = False) -> Optional[str]:
    """FOLDER's file NAME as spelt on disk (the exact spelling first where two differ only in case), or None.
    (Not os.path.isfile on NAME: on Windows that is true for any case, and a write to it renames the file.)
    A slot that can't be checked is never taken for an empty one (Codex's #957): a folder that can't be listed
    (on Linux, write and search without read) still holds NAME if it is there, and a file whose metadata can't
    be read is taken as there (its read, or the restore, then fails and says so). SURE, for one that writes to an
    empty slot: an OSError where the listing fails for any other reason than that this account may not."""
    try:
        exact = name in (look.names(folder) or ())
    except OSError as e:
        if sure and not isinstance(e, PermissionError):
            raise
        path = os.path.join(folder, name)
        return path if _maybe_file(path) else None
    if exact and _maybe_file(os.path.join(folder, name)):
        return os.path.join(folder, name)
    found = find_file(folder, name, sure)
    return found if found and _maybe_file(found) else None


def visible_save(game_dir: str, name: str, wotr: bool, overlay: bool = True, sure: bool = False) -> Optional[str]:
    """The save file NAME as the game sees it (saves_dir's over the game folder's), or None. SURE: an OSError where
    that can't be told."""
    return _in_order(tuple(dict.fromkeys((saves_dir(game_dir, wotr, overlay, sure), game_dir))), name, sure)


def _in_order(folders: Tuple[str, ...], name: str, sure: bool) -> Optional[str]:
    """The first of FOLDERS' files NAME, or None. One in a later folder than the first is none where the player deleted it
    in the game (ownsaves.gone)."""
    for folder in folders:
        path = existing_slot(folder, name, sure)
        if path and (folder == folders[0] or not ownsaves.gone(path, folders[0])):
            return path
    return None


def slot_path(game_dir: str, page: int, slot: int, wotr: bool = False, overlay: bool = True) -> Optional[str]:
    return visible_save(game_dir, slot_file(page, slot), wotr, overlay)


def _wotr_save(chunks) -> None:
    """ValueError or GffError unless CHUNKS are a Wake of the Ravager save's (its sheet table, 17 sheets of either size)
    with its party whole (savefile.party_chunks, as Shattered Lands' is checked)."""
    from . import ravager
    size, rest = divmod(len(chunks.get(ravager.SHEETS_CHUNK, b"")), ravager.SHEETS_COUNT)
    if rest or size not in ravager.BACKUP:
        raise ValueError("not a Wake of the Ravager save")
    party, _, _, name_at, sheet_at = SL_PARTY
    party_chunks(chunks, (party, ravager.CREATURE_SIZE, size, ravager.creature_field(name_at),
                          ravager.creature_field(sheet_at)))


def save_name(data: bytes, wotr: bool = False) -> Optional[str]:
    """The name typed for a save in the game (WOTR: Wake of the Ravager), or None if DATA isn't one."""
    try:
        chunks = read_gff(data)
        if wotr:
            _wotr_save(chunks)
        else:
            party_chunks(chunks, SL_PARTY)  # (whichever game is attached, #757)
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
    for entry in look.names(folder) or ():
        m = COPY.match(entry)
        if m:
            out.setdefault((int(m.group(1)), int(m.group(2))), []).append(entry)
    return out


def _bytes(path: str) -> Optional[bytes]:
    try:
        with open(path, "rb") as f:
            return f.read()
    except OSError:
        return None


def _same_bytes(copy: str, data: bytes) -> bool:
    try:
        return os.path.getsize(copy) == len(data) and _bytes(copy) == data
    except OSError:
        return False


def sync(game_dir: str, folder: str = NAMED, wotr: bool = False, overlay: bool = True,
         failed: Optional[List[str]] = None) -> List[str]:
    """Each of the game's saves copied into FOLDER under its name, where its copy is missing or not
    the same save (even if its timestamp and size match), and any other copy of that slot moved to EARLIER. A save
    still being written waits for a later call (ownsaves.finished), an area test's are left out (areatest.players).
    The copies made; in FAILED, a line for each save that couldn't be copied. WOTR: Wake of the Ravager's."""
    from . import areatest  # (it needs the maps' modules, and theirs need this one)
    made: List[str] = []
    failed = [] if failed is None else failed
    try:
        copies = _copies(folder)
        places = tuple(dict.fromkeys((saves_dir(game_dir, wotr, overlay, sure=True), game_dir)))
    except OSError as e:
        failed.append(str(e))
        return made
    for page in range(1, (WOTR_PAGES if wotr else len(PAGES)) + 1):
        for slot in range(1, SLOTS + 1):
            try:
                path = _in_order(places, slot_file(page, slot), sure=True)
                read = ownsaves.finished(path) if path else None
                if path is None or read is None:
                    continue
                name = _copied(path, *read, folder, copies.get((page, slot), ()), (page, slot), wotr)
            except Changed:
                continue  # (the next call looks at it all again)
            except areatest.Waiting as e:
                if (why := str(e)) and why not in failed:
                    failed.append(why)
                continue
            except OSError as e:
                failed.append(f"{slot_file(page, slot)}: {e}")
                continue
            if name:
                made.append(name)
    return made


def _copied(path: str, data: bytes, stamp: int, folder: str, copies: Iterable[str], place: Tuple[int, int], wotr: bool) -> Optional[str]:
    """The save at PATH, DATA of the date STAMP, copied to FOLDER for its PLACE (its page and slot), with that place's
    other COPIES moved to EARLIER. The copy's name, or None where there is one already. areatest.Waiting where the save is
    an area test's."""
    others = [name for name in copies if look.itself(os.path.join(folder, name)) is not None]
    copy = next((name for name in others if ownsaves.copy_of(os.path.join(folder, name), data)), None)
    if copy is not None:
        others.remove(copy)
        if not others:
            return None
    name = save_name(data, wotr)
    if name is None:
        return None  # (being written, or not a save)
    from . import areatest
    areatest.players(path)

    def make_room():
        if not _same_bytes(path, data):
            raise Changed(f"{path} was saved again")
        areatest.players(path)  # (again, last: a test may have begun, in another Loader, since these bytes were read)
        while others:
            _to_earlier(folder, others.pop())
    if copy is not None:
        make_room()
        return None
    make_folder(folder)
    target = copy_name(*place, name)
    write_new(os.path.join(folder, target), data, make_room, stamp)
    return target


def _dated(name: str, stamp: float) -> str:
    """The copy's NAME with its save's date, by the player's clock: "Page 2 slot 05 - NAME - 2026-12-26 21.40.SAV"."""
    stem = name[:-len(".SAV")]
    while len(os.fsencode(stem)) > STEM_MOST:
        stem = stem[:-1]
    try:
        return f"{stem.rstrip()} - {time.strftime('%Y-%m-%d %H.%M', time.localtime(stamp))}.SAV"
    except (OSError, OverflowError, ValueError):
        return f"{stem}.SAV"


def _numbered(name: str) -> Iterator[str]:
    """NAME, then "(2)" and on added."""
    yield name
    for n in itertools.count(2):
        yield f"{name[:-len('.SAV')]} ({n}).SAV"


def _earlier(folder: str) -> str:
    """FOLDER's EARLIER, made if it isn't there; the next free name where that one is a file, or a link to a place that
    is away."""
    for n in itertools.count(1):
        path = os.path.join(folder, EARLIER + (f" ({n})" if n > 1 else ""))
        if look.itself(path) is None:
            make_folder(path)
            return path
        if look.is_folder(path):
            return path


def _to_earlier(folder: str, name: str) -> None:
    """The copy NAME in FOLDER moved to EARLIER, whole and in one step, under a name nothing there has. Where EARLIER
    is on another drive (a link the player made), it is written there whole before it goes from here."""
    path, earlier = os.path.join(folder, name), _earlier(folder)
    for new in _numbered(_dated(name, os.lstat(path).st_mtime)):
        to = os.path.join(earlier, new)
        try:
            replace_retried(path, to, put=put_new)
            break
        except FileExistsError:
            continue
        except OSError as e:
            if e.errno != errno.EXDEV:
                raise
            with open(path, "rb") as f:
                data, when = f.read(), os.fstat(f.fileno()).st_mtime_ns
            _keep(folder, name, data, when, path)
            if not _same_bytes(path, data):
                raise Changed(f"{path} was changed") from None
            os.remove(path)
            return
    flush_folder(earlier)
    # (a player who goes from one engine to the other and back, each with saves of its own, gets no pile of the same
    # ones: the copy just moved goes if one with a lower name has its bytes, so of two Loaders each with one, one stays)
    data = _bytes(to)
    if data is not None and _kept_already(earlier, name, data, below=new):
        os.remove(to)


def _kept_already(earlier: str, name: str, data: bytes, below: Optional[str] = None, beside: Optional[str] = None) -> bool:
    """Whether EARLIER has DATA as a save of the copy NAME's slot (BELOW: under a lower name than that; BESIDE: ownsaves.copy_of's)."""
    slot = COPY.match(name)
    for other in look.names(earlier) or ():
        m = COPY.match(other)
        if m and slot and m.groups() == slot.groups() and (below is None or (len(other), other) < (len(below), below)) \
                and ownsaves.copy_of(os.path.join(earlier, other), data, beside):
            return True
    return False


def _keep(folder: str, name: str, data: bytes, when: int, path: str) -> None:
    """DATA, the save at PATH, about to be replaced or deleted, kept in FOLDER's EARLIER, unless it is there already."""
    earlier = _earlier(folder)
    if _kept_already(earlier, name, data, beside=path):
        flush_folder(earlier)  # (that of a try that failed may not be on the disk yet)
        return
    for new in _numbered(_dated(name, when / 1e9)):
        try:
            write_new(os.path.join(earlier, new), data, when=when)
            return
        except FileExistsError:
            continue


def slot_name(game_dir: str, page: int, slot: int, wotr: bool = False, overlay: bool = True) -> Optional[str]:
    """The name of the save in a slot now, or None for an empty one."""
    path = slot_path(game_dir, page, slot, wotr, overlay)
    try:
        with open(path, "rb") as f:
            return save_name(f.read(), wotr) or ""
    except (OSError, TypeError):
        return None


def is_wotr_save(path: str) -> bool:
    """PATH is a Wake of the Ravager save (a named copy of one, or the game's own)."""
    try:
        with open(path, "rb") as f:
            return save_name(f.read(), True) is not None
    except OSError:
        return False


def _leads_somewhere(folder: str, filename: str) -> None:
    """OSError where FOLDER's slot FILENAME, however it is spelt, is a link to a place that isn't there: the save would be
    written in the empty folder its drive leaves, and be gone from sight once the drive is back."""
    try:
        names = [name for name in look.names(folder) or () if name.upper() == filename]
    except PermissionError:
        names = [filename]
    for path in (os.path.join(folder, name) for name in names):
        if look.is_link(path) and look.found(path) is None:
            raise look.away(path)


def _finished(path: str) -> Tuple[bytes, int]:
    """ownsaves.waited, or Changed: it is being written, by a game or by what keeps two folders alike (#1807)."""
    read = ownsaves.waited(path)
    if read is None:
        raise Changed(f"{path} is being saved at this moment")
    return read


def restore(copy: str, game_dir: str, page: int, slot: int, folder: str = NAMED, wotr: bool = False,
            overlay: bool = True) -> str:
    """A named copy (or any save file) put in the game's PAGE and SLOT, to be loaded from its list.
    The slot's save, if any, is kept first in FOLDER's EARLIER, written whole before the slot is touched (a failure
    leaves no part-written backup): the slot's own named copy goes there too at the next sync, as for any slot saved
    over. Written through a temporary file, so a failure leaves the slot as it was and no temporary file. Its name in
    the game. ValueError if it isn't a save, OSError while another Loader or its game has the saves."""
    data, _ = _finished(copy)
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
    to = saves_dir(game_dir, wotr, overlay, sure=True)
    os.makedirs(to, exist_ok=True)  # (a folder of the saves' own is first made by a start: ownsaves.bring)
    filename, what = slot_file(page, slot), "a Loader putting a save in a slot"
    _leads_somewhere(to, filename)
    path = existing_slot(to, filename, sure=True) or os.path.join(to, filename)
    real = look.real(path)

    def led_there_yet():
        if look.real(path) != real:
            raise Changed(f"{path} now leads to another file, so the save wasn't put there")
    # (the folder a linked slot is really in has a lock of its own, which TO's stands for only where TO can be listed)
    with folderlock.asked(to, what), folderlock.asked(os.path.dirname(real), what):
        from . import areatest
        areatest.leave_alone(path)
        there = None
        old = visible_save(game_dir, filename, wotr, overlay, sure=True)
        if old is not None:
            areatest.leave_alone(old)  # (in the game's folder, perhaps, where another copy's test runs)
            before, when = _finished(old)
            there = before if old == path else None
            if before != data:
                _keep(folder, copy_name(page, slot, save_name(before, wotr) or "no name"), before, when, old)
        write_save(path, data, there, led_there_yet)
    return name
