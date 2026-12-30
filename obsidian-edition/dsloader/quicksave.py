"""Quick save, quick load and autosave: a fifth page of the save window, QUICK, that fills itself.

The page is SAVQ01.SAV to SAVQ10.SAV (savepages.py's QUICK button; DSCLOG's fifth letter). Slots
1 to 5 are the quick saves, 6 to 10 the autosaves: each kind writes to its first empty slot, then
over its oldest save, so five of each are kept and neither pushes the other out.

- **The quick save key** (F5) on the map saves at once, with no window: "Quick - 16 Fortuary, 14:20".
- **The quick load key** (F9) opens the game's own LOAD window on the QUICK page with the newest
  save there chosen: Enter loads it, Escape or EXIT goes back to the game.
- **LOAD on the title menu**, after a lost fight say, opens on the save made last, on whatever page it is.
- **Autosave**: a few seconds after the party comes into another area ("Auto 16 Fortuary, 14:20
  Slave pens"), and after a fight ends ("Auto 16 Fortuary, 14:20 fight").

How: DSCLOG counts the two keys (QS_SEQ, header +1882; its keys are the Loader's to set, QS_KEYS
+1878, FFFFh for none: the switch off leaves them the game's) when the map's main loop is running,
which it does only with no window, talk, screen or menu up. For a save the Loader writes the file
(the game's save path, DS:4B81h, then SAVQnn.SAV) and the name into SAVE_TEXT (the tail's, +1888)
and sets SAVE_REQ (+1886) to 1; DSCLOG, from the top of the game's main loop (PROBE_SCROLL: the
one place the game's own save can be reached from too), calls the routine the SAVE window calls
(an overlay's entry, 4242h:0089h) unless a fight is on, and leaves 3 (saved), 4 (the game's save
failed) or 5 (a fight). For a load the Loader writes the row into SAVE_TEXT's first word and sets 2: DSCLOG
makes Q the page (the letter in the game's two file names, as its page buttons do), chooses the row and
opens the LOAD window (428Ah:0020h).

Wake of the Ravager has it too (ravlog.QUICK_LAYOUT: DSCLOG2's QUICK SAVES, its header's fields past
DSCLOG's, the sequel's addresses), on the same QUICK page (DSCLOG2's MORE SAVES: its button, PgDn, F9).
Its save window also keeps the map's limits as a GREQ chunk in the roster file, numbered by the slot; a
quick save's is numbered GREQ_QUICK and the slot (Layout.greq), and DSCLOG2 reads that one back.

The save window never opens on the QUICK page by itself: its slots are written over in turn, so a save made by
hand belongs on pages 1 to 4. Both helpers put the page of 1 to 4 last used back, with its row, once F9's window, or one
turned to QUICK, has shut (SAVE_TICK).

The difficulty, the volumes and the menu's switches are in no save: both games keep them in the roster file (its
PREF chunk), which only the SAVE window writes and every load reads. A load after a quick save or an autosave alone
so took back the difficulty and the volumes of the last save by hand. The Loader writes the chunk after each of its
saves, from the game's own memory (_preferences_kept).

Which save is the oldest and which the newest is noted as they are made, in ORDER beside them: a clock may be wrong
(DEVELOPMENT-INTERNALS.md, "Whose a save is", rule 9).

An autosave is asked for out of a fight, on the map, with the main loop running. A quick-save or
quick-load keypress and an outstanding request take priority. Loading a game resets eligibility,
and fight autosaves have an AUTO_GAP cooldown. The Loader checks free space before saving because
DOSBox reports a fixed amount and the game's "Disk Space Low !!!" box waits for a click.
"""

import contextlib
import hashlib
import json
import os
import shutil
import struct
import time
from typing import Callable, Dict, Iterable, List, Mapping, NamedTuple, Optional, Sequence, Tuple

from . import gff, journal, look, namedsaves, ownfiles, ownsaves, sfxvolume
from .files import find_file

TSR_QS_KEYS, TSR_QS_SEQ, TSR_SAVE_REQ, TSR_SAVE_OFF = 1878, 1882, 1886, 1888  # DSCLOG's header
TSR_TAIL_SEG, TSR_MAIN_TICKS = 1834, 260
WAY_SIZE, WAY_AREA = 32, 30  # WAY_TEXT, right before SAVE_TEXT: the banner's words, none once it has been up; the area it is for
SAVE_FILE, SAVE_NAME = 64, 48  # SAVE_TEXT: the file's bytes, then the name's (each with its NUL)
NAME_MOST = 42  # the save window keeps 43 bytes of a name
REQ_SAVE, REQ_LOAD, DONE, FAILED, IN_FIGHT = 1, 2, 3, 4, 5
REQ_NOTICE = 0x8000  # (the numbers between are scripts: travel.py)
REQ_HOLD = 0x8001
KEY_SAVE, KEY_LOAD, NO_KEY = 0x3F00, 0x4300, 0xFFFF  # F5 and F9, as INT 16h gives them
KEY_NAMES = ("F5", "F9")
PREFIX, LETTER, PAGE = "SAVQ", "Q", 5
PAGE_LETTERS, PAGE_ROWS = "EBCDQ", 10  # pages 1 to 4 and QUICK: SAVEnn, SAVBnn...
QUICK_SLOTS, AUTO_SLOTS = (1, 2, 3, 4, 5), (6, 7, 8, 9, 10)
SAVE_PATH = 0x4B81  # DS: the folder the game writes saves to, as it puts it before a file's name
SCREEN_IS, ON_MAP = 0x0BC9, 1  # DS word: 1 on the map
AT_TITLE = 0  # (the title menu, and a game loading from it: the clock is 0 there, the area Celgor's show)
WINDOW_UP, MAP_LOADS = 2, 4  # (2 a window, a talk, a screen or a menu; 4 a map being read, for a way out or a saved game)
CAMP_BYTE, CAMPING = 0x1D, 4  # a creature's record: 4 while the party is in the camp the game's rest
                              # routine at DSUN.EXE 80Fxxh makes (F9 is the game's key that breaks it)
AREA_WAIT = 4.0  # seconds in a new area, the main loop running, before its autosave
FIGHT_WAIT = 4.0  # ... and out of a fight (the arena's waves follow each other sooner)
AUTO_GAP = 60.0  # seconds between two autosaves
SAVING_WAIT = 60.0  # seconds a save DSCLOG has taken may last (a slow drive) before the player is told of it
SAVING_PASSES = 100  # ... and passes of the map's main loop with no answer that say that none will come (a game started again)
ANSWER_WAIT = 6.0  # seconds DSCLOG has to take a request (given up then)
STILL_WAIT = 0.5  # ... with the map's main loop standing still: a window opened meanwhile
HOLD_WAIT = 0.6  # seconds DSCLOG has to hold the game (hold): the map's main loop passes many times a second
TAKE_WATCH = 0.1  # seconds a request is watched as it is written, till DSCLOG has it: a window may open that very moment
MADE_WAIT = 4.0  # seconds a save DSCLOG calls made has to be seen on the disk (a shared drive shows it late)
LOG_PASSES = 2  # passes of the map's main loop for DSCLOG to take the combat log off (PANEL_TICK) before F9's window
DISK_LEAST = 4 * 1024 * 1024  # bytes free in the saves' folder, or nothing is saved
ROOM_LOW = b"Disk Space Low !!!"  # the game's own words (Layout.room_low), and the Loader's in their place with the disk full:
NO_ROOM = b"NO ROOM ON DISK".ljust(len(ROOM_LOW), b"\0")  # ... by their first letter the game's save shows them and saves nothing
#                                                             (the patch "save_needs_room", gamepatch.disk_checks)
ROOM_EVERY = 1.0  # seconds between two looks at the disk for them
QUICK, AUTO = "Quick", "Auto"
NOT_IN_A_FIGHT = "No saving in a fight"
WHAT = {QUICK: "Quick save", AUTO: "Autosave"}
LIMITS_SIZE = 8
SL_PREFS = ((0x11AE, 2), (0x232E, 3), (0x11A8, 6))  # the PREF chunk as its SAVE window's wrapper fills it (74695h-746BCh)
GREQ_QUICK = 100  # (a quick save's GREQ chunk: this and its slot, Layout.greq: DSCLOG2's GREQ_PAGE)


ROW_DOTS = 161  # the room for a name in a row of Shattered Lands' save window; past it the name ran over the row's edge
DOTS = {**dict.fromkeys(" !*+,.:;Ij", 4), **dict.fromkeys("?fhknrstu", 5), "i": 2, "l": 2, **dict.fromkeys("$^|", 7)}  # its letters' widths (the rest: 6)


def row_dots(text: str) -> int:
    return sum(DOTS.get(letter, 6) for letter in text)


def region_short(region: Optional[int]) -> str:
    """A Shattered Lands area's name for an autosave, without its "The"."""
    name = journal.region_name(region)
    return name[4:5].upper() + name[5:] if name.startswith("The ") else name


class Layout(NamedTuple):
    """Where the quick saves' words are: the helper's header fields and the game's addresses (Shattered
    Lands' by default; the sequel's in ravlog.QUICK_LAYOUT)."""
    keys: int = TSR_QS_KEYS  # the helper's header: the two keys, their counts, the request, SAVE_TEXT's offset
    seq: int = TSR_QS_SEQ
    req: int = TSR_SAVE_REQ
    save_off: int = TSR_SAVE_OFF
    tail_seg: int = TSR_TAIL_SEG  # (SAVE_TEXT's segment)
    main_ticks: int = TSR_MAIN_TICKS
    greq: Optional[int] = None  # the header's word for a save's GREQ number (None: the game keeps none)
    greq_saves: int = 0  # ... its count of those written
    limits: int = 0  # the game's DS: the map's limits, a GREQ chunk's first LIMITS_SIZE bytes
    prefs: Tuple[Tuple[int, int], ...] = SL_PREFS  # the game's DS: (where, how many bytes) of what its PREF chunk holds, in order
    screen_is: int = SCREEN_IS  # the game's DS: 1 on the map
    save_path: int = SAVE_PATH
    camp: Optional[Tuple[int, int]] = (CAMP_BYTE, CAMPING)  # (a creature's byte, its value while camping)
    region_name: Callable[[Optional[int]], str] = region_short
    name_most: int = NAME_MOST  # an autosave's name at most this many letters (the sequel's rows are narrower)
    name_dots: int = ROW_DOTS  # ... and this wide in Shattered Lands' own letters (0: as wide as it comes)
    passing: Tuple[int, ...] = ()  # areas the party only passes through: no autosave there, but in the next one
    page_letters: Tuple[int, int] = (0x1DD2, 0x1DDD)  # the game's DS: the page's letter in "SAVE??.SAV" and in "SAVE%.2d.SAV"
    row_chosen: Tuple[int, int] = (0x3BA7 - 0x4356, 0x4E4)  # the save window's row chosen (its segment less DS, its offset)
    room_low: int = 0x147C  # the game's DS: ROOM_LOW
    hide_log: bool = True  # SCREEN_IS stays 1 under the LOAD window F9 opens: the combat log taken off first (LOAD_UP)


SL_LAYOUT = Layout(passing=(49,))  # (the skimmer under way: areas/sl/skimmer-crossing.json)


def slot_file(slot: int) -> str:
    return f"{PREFIX}{slot:02d}.SAV"


def slot_path(game_dir: str, slot: int, wotr: bool = False, overlay: bool = True) -> Optional[str]:
    return namedsaves.visible_save(game_dir, slot_file(slot), wotr, overlay)


UNKNOWN_AGE, UNWRITABLE = -1, -2  # (next_slot: a save's date unread; no slot that can be written)
UNREAD_DATE = ("{}: not made. The Loader couldn't read one of the saves on the QUICK page, so it can't tell "
               "which is the oldest. No save was replaced")
UNREAD_ORDER = ("{}: not made, because {} can't be read. That file keeps the order of your quick saves. Save "
                "again, or delete that file if that doesn't help")
DAMAGED_ORDER = ("{} is damaged. That file keeps the order of your quick saves. Delete it, then start the game "
                 "again")
NO_FOLDER = ("{} off: the Loader can't find this game's saves folder. Save with F1 and load with F2. To turn them on, start the "
             "game with a Play button")
UNSEEN = "{}: the game's new save isn't in {}. Save with F1 to be sure"
FOLDER_GONE = ("{}, because the folder of your saves, {}, isn't there now. If it is on another drive or a network, "
               "connect that. Then {} again")
NO_SLOT = ("{}: not made, because the Loader can't write to any of its slots in {}. Check that the disk isn't full "
           "and nothing there is read-only. Then save again")
BUSY = "Quick save: not made, because the game was busy"

Stamp = Tuple[Optional[float], Optional[str]]  # a save as it is: its date and its bytes' SHA-256 (None: couldn't be read)


class Saved(NamedTuple):
    """A slot's save as it is now."""
    slot: int
    path: str
    stamp: Stamp
    whole: Optional[bool]  # it can be loaded: not one cut off as it was written (its index comes last). None: unread


def _saved(slot: int, path: str) -> Saved:
    date = digest = whole = None
    try:
        date = os.path.getmtime(path)
    except OSError:
        pass
    try:
        with open(path, "rb") as f:
            data = f.read()
        digest, whole = hashlib.sha256(data).hexdigest(), bool(gff.read_gff(data))
    except OSError:
        pass
    except (gff.GffError, struct.error):
        whole = False
    return Saved(slot, path, (date, digest), whole)


def _all_saved(game_dir: str, slots: Iterable[int], wotr: bool, overlay: bool, sure: bool = False) -> List[Saved]:
    """The saves in SLOTS. SURE: an OSError where one can't be told from an empty slot."""
    paths = ((slot, namedsaves.visible_save(game_dir, slot_file(slot), wotr, overlay, sure)) for slot in slots)
    return [_saved(slot, path) for slot, path in paths if path]


ORDER = "quick-saves.json"  # beside the saves: [[slot, its save's SHA-256], ...], the one saved last at the end
Order = Sequence[Sequence]


class Damaged(OSError):
    """A note of the order that says nothing: it can't be read either, and is no empty one (#1808)."""


def read_order(folder: str) -> Order:
    """The order noted in FOLDER, none where there is no note; OSError where it can't be read, Damaged where it is."""
    path = os.path.join(folder, ORDER)
    data = ownfiles.read(path)
    if data is None:
        return []
    try:
        noted = json.loads(data)
        if isinstance(noted, list):
            return [[int(slot), str(digest)] for slot, digest in noted]
    except (ValueError, TypeError, OverflowError, RecursionError):
        pass
    raise Damaged(DAMAGED_ORDER.format(path))


def brought(game_dir: str, own: str, saves: Mapping[str, Tuple[bytes, int]]) -> None:
    """Before SAVES ({name: (its bytes, its time in nanoseconds)}) of the game folder GAME_DIR are copied to OWN, a folder of
    the saves' own: their places in the order noted in GAME_DIR noted in OWN too. Each of the two orders stays as it is, and
    a copy that OWN has from GAME_DIR has its place in both: a save made there after it comes after it here (#1858). Which
    save of the one comes before which of the other only their times can say where no copy does (played in turns, either
    folder's may be the newest: 11Q1); before those with none."""
    digests = {name: hashlib.sha256(data).hexdigest() for name, (data, _) in saves.items() if name.startswith(PREFIX)}
    if not digests:
        return
    theirs = [*map(tuple, read_order(game_dir))]
    copies = ownsaves.copied_from(own, game_dir)

    def source(entry: Sequence) -> Tuple[int, str]:
        """The save in GAME_DIR that ENTRY of OWN is a copy of (made wider since, perhaps), else ENTRY."""
        copy = copies.get(slot_file(entry[0]), ())
        return entry[0], copy[0] if entry[1] in copy else entry[1]
    paths = ((slot, find_file(own, slot_file(slot))) for slot in QUICK_SLOTS + AUTO_SLOTS)
    there = [save for save in (_saved(slot, path) for slot, path in paths if path) if save.stamp[1]]
    dates = {(save.slot, save.stamp[1]): save.stamp[0] for save in there}
    order: List[Sequence] = [*read_order(own)]
    noted = set(map(source, order))
    # (what OWN has that isn't in its order, copied before GAME_DIR had one, say: else the new ones would be older than all of it)
    unnoted = {source(entry): entry for entry in dates if source(entry) not in noted}
    new = [(entry, unnoted.get(entry, entry)) for entry in dict.fromkeys(theirs)
           if entry not in noted and (entry in unnoted or digests.get(slot_file(entry[0])) == entry[1])]
    if all(entry in unnoted for entry, _ in new):
        return
    others = set(unnoted) - set(theirs)
    order += [[save.slot, save.stamp[1]] for save in _by_age(there, order) if source((save.slot, save.stamp[1])) in others]
    rank = {entry: n for n, entry in enumerate(theirs)}
    for entry, mine in reversed(new):
        earlier = {other for other in theirs if rank[other] <= rank[entry]}
        # (... and what was copied from their slots before)
        earlier |= {(slot, copies[slot_file(slot)][0]) for slot, _ in earlier if slot_file(slot) in copies}
        at = [source(other) for other in order]
        low = max((n + 1 for n, other in enumerate(at) if other in earlier), default=0)
        high = min((n for n, other in enumerate(at) if rank.get(other, -1) > rank[entry]), default=len(order))
        date = dates[mine] if mine in dates else saves[slot_file(entry[0])][1] / 10 ** 9
        spot = next((n + 1 for n in range(high - 1, low - 1, -1) for other in [dates.get(tuple(order[n]))]
                     if None not in (other, date) and other < date), low)
        order.insert(spot, list(mine))
    gff.write_atomic(os.path.join(own, ORDER), json.dumps(order).encode())


def rewritten(folder: str, name: str, before: bytes, after: bytes) -> None:
    """Before the Loader itself writes the save NAME in FOLDER as AFTER where it was BEFORE (the sequel's sheets made wider):
    its place in the order noted for the new bytes too."""
    if not name.upper().startswith(PREFIX):
        return
    old, new = (hashlib.sha256(data).hexdigest() for data in (before, after))
    order: List[Sequence] = []
    for slot, digest in read_order(folder):
        order += [[slot, digest], [slot, new]] if (slot_file(slot), digest) == (name.upper(), old) else [[slot, digest]]
    if len({tuple(entry) for entry in order}) > len({tuple(entry) for entry in read_order(folder)}):
        gff.write_atomic(os.path.join(folder, ORDER), json.dumps(order).encode())


def _place(save: Saved, order: Order) -> int:
    """Where SAVE is in ORDER, its end for one that isn't in it. One that can't be read now is taken for the one noted last
    in its slot: a virus scanner may have it for a moment."""
    places = [n for n, (slot, digest) in enumerate(order) if slot == save.slot and save.stamp[1] in (digest, None)]
    return places[-1] if places else len(order)


def _by_age(saves: Iterable[Saved], order: Order) -> List[Saved]:
    """SAVES from the oldest to the newest: those noted in ORDER as they were saved, whatever their dates say (this
    computer's clock may have been wrong, or another system's or a drive's be); after them any that came since, made by
    hand on the QUICK page or on another computer, by date."""
    return sorted(saves, key=lambda save: (_place(save, order), save.stamp[0] or 0, save.slot))


def _writable(path: Optional[str], folder: str, name: str) -> bool:
    """Whether the game can write the save at PATH, or, with none there, a new one NAME in FOLDER, and changes no other save
    with it: one that this slot leads to, or that is one file with it. Nothing is changed here."""
    try:
        if path is None:
            from . import launch
            return not look.is_link(os.path.join(folder, name)) and launch._can_change(folder)
        if os.path.basename(look.real(path)).upper() != name or os.stat(path).st_nlink > 1:
            return False
        with open(path, "r+b"):
            return True
    except OSError:
        return False


def next_slot(game_dir: str, slots: Tuple[int, ...], wotr: bool = False, overlay: bool = True, order: Optional[Order] = (),
              failed: Mapping[int, Stamp] = {}, refused: Mapping[int, Optional[Stamp]] = {}) -> int:
    """The slot of SLOTS to write: the first with no save, or whose save is a FAILED one or isn't whole. While there is such
    a one that can be written, no good save is written over, so that one failure after another takes none. Else the one
    saved longest ago (_by_age), but not one that can't be read now, nor, with such a one, the newest of the others. One
    that can't be written, or that REFUSED the last time, is passed over (UNWRITABLE: they all are).
    UNKNOWN_AGE when no slot is free and a save's date, or the ORDER (None), couldn't be read (the oldest unknown: nothing
    written, Codex's #962).
    A save whose date couldn't be read is never taken for an empty slot."""
    try:
        saves = {save.slot: save for save in _all_saved(game_dir, slots, wotr, overlay, sure=True)}
        folder = namedsaves.saves_dir(game_dir, wotr, overlay, sure=True)
    except OSError:
        return UNKNOWN_AGE
    free = [slot for slot in slots if slot not in saves or saves[slot].whole is False or _still(saves[slot], failed)]
    noted = {tuple(entry) for entry in order or ()}
    dated = order is not None and all(save.stamp[0] is not None or (slot, save.stamp[1]) in noted for slot, save in saves.items())
    aged = [save.slot for save in _by_age(saves.values(), order or ()) if save.slot not in free and save.whole] * dated
    if any(save.whole is None for save in saves.values()):  # (only in the cloud, say: never over the newest of those here)
        aged = aged[:-1]
    for turn in (free, aged):
        for again in (False, True):
            for slot in turn:
                save = saves.get(slot)
                as_it_was = slot in refused and refused[slot] == (save and save.stamp)
                if (again or not as_it_was) and _writable(save and save.path, folder, slot_file(slot)):
                    return slot
    return UNWRITABLE if dated and len(free) + len(aged) == len(slots) else UNKNOWN_AGE


def _still(save: Saved, slots: Mapping[int, Stamp]) -> bool:
    """Whether SAVE is as it was when it was noted in SLOTS: one made there since is another."""
    return save.slot in slots and slots[save.slot] == save.stamp


def newest_slot(game_dir: str, wotr: bool = False, overlay: bool = True, order: Order = (),
                failed: Mapping[int, Stamp] = {}) -> Optional[int]:
    """The slot of the page saved last (quick or auto; _by_age), or None with none. One that isn't whole is left out, and
    a FAILED one comes after all the others."""
    saves = [save for save in _by_age(_all_saved(game_dir, QUICK_SLOTS + AUTO_SLOTS, wotr, overlay), order)
             if save.whole is not False]
    good = [save for save in saves if not _still(save, failed)]
    return (good or saves)[-1].slot if saves else None


def newest_place(game_dir: str, wotr: bool = False, overlay: bool = True, order: Order = (),
                 failed: Mapping[int, Stamp] = {}) -> Optional[Tuple[str, int]]:
    """(the page's letter, the row) of the save made last on any page of the save window, or None with none. The QUICK
    page's is newest_slot's; one made by hand is chosen before it only if its date is later. One that isn't whole is left
    out."""
    slot = newest_slot(game_dir, wotr, overlay, order, failed)
    found = []
    for letter in PAGE_LETTERS:
        for row in range(PAGE_ROWS):
            path = namedsaves.visible_save(game_dir, f"SAV{letter}{row + 1:02d}.SAV", wotr, overlay)
            with contextlib.suppress(OSError):
                if path and (letter != LETTER or slot == row + 1):
                    found.append((os.path.getmtime(path), letter == LETTER, letter, row, path))
    return next(((letter, row) for _, _, letter, row, path in sorted(found, reverse=True)
                 if _saved(row + 1, path).whole is not False), None)


def quick_name(clock: Optional[int], sequel: bool = False) -> str:
    """ "Quick - 16 Fortuary, 14:20" (SEQUEL: Wake of the Ravager's calendar day, journal.time_of)"""
    return " - ".join(part for part in (QUICK, journal.time_of(clock, sequel)) if part)[:NAME_MOST]


AFTER_FIGHT = "fight"
ROOM_LEAST = 8  # (auto_name: an area cut to fewer letters than this drops the time of day instead)


def auto_name(what: str, clock: Optional[int], most: int = NAME_MOST, dots: int = 0, sequel: bool = False) -> str:
    """ "Auto 16 Fortuary, 14:20 Slave pens": the time first, so that it is WHAT that is cut short, after a word, if the name would be longer
    than MOST letters or wider than DOTS (Layout.name_most, name_dots); SEQUEL: Wake of the Ravager's calendar day
    (journal.time_of)."""
    def fitted(when: str) -> str:
        head = " ".join(part for part in (AUTO, when) if part) + " "
        return next((what[:n] for n in range(len(what), 0, -1)
                     if len(head) + n <= most and (not dots or row_dots(head + what[:n].rstrip()) <= dots)), "")

    when = journal.time_of(clock, sequel)
    if when and len(fitted(when)) < len(what):  # (the day's number and the time, so that more of the area is there)
        day, hour = when.split(" ")[0], when.split(", ")[-1]
        short = f"{day}, {hour}" if day.isdigit() else hour  # ("Highest Sun, 14:20": the time alone)
        when = short if len(fitted(short)) >= min(len(what), ROOM_LEAST) else when
    if when and what and len(fitted(when)) < min(len(what), ROOM_LEAST):  # (too little of it: the day alone, so the area fits)
        when = when.split(",")[0]
    return " ".join(part for part in (AUTO, when, whole_words(what, len(fitted(when)))) if part)


def whole_words(what: str, letters: int) -> str:
    """Keep complete words only. If the first won't fit, leave the date and time alone."""
    words = what[:letters].split()
    if 0 < letters < len(what) and not what[letters - 1].isspace() and not what[letters].isspace():
        words.pop()
    while letters < len(what) and len(words) > 1 and words[-1].lower() in ("a", "an", "and", "in", "of", "on", "the", "to"):
        words.pop()
    return " ".join(words)


def disk_free(game_dir: str, wotr: bool = False, overlay: bool = True) -> Optional[int]:
    """Bytes free where the game writes its saves (None: unknown)."""
    try:
        return shutil.disk_usage(namedsaves.saves_dir(game_dir, wotr, overlay)).free
    except OSError:
        return None


class QuickSave:
    """The dice log's part: tick() each pass gives its lines. `keys` and `auto` are the switches."""

    def __init__(self, layout: Layout = SL_LAYOUT, wotr: bool = False):
        self.layout = layout
        self.wotr = wotr
        self.overlay = True  # (cloud_saves mounted: namedsaves.saves_dir; the dice log sets it at its first pass)
        self.keys = True
        self.auto = True
        self.label: Optional[str] = None  # a word to float over the leader (taken by the dice log)
        self._hdr: Optional[int] = None  # (the DSCLOG the rest is about)
        self._seq: Optional[Tuple[int, int]] = None  # QS_SEQ as last acted on
        self._held: Tuple[bool, bool] = (False, False)  # the keys pressed while something was under way, for after it
        self._keys_set: Optional[Tuple[int, int]] = None
        self._ticks: Optional[int] = None
        self._running = False  # the map's main loop ran between the last two passes
        self._asked: Optional[Tuple[int, float, str, int, str]] = None  # (request, when, kind, slot, name)
        self._taken: Optional[int] = None  # TSR_MAIN_TICKS as the save asked for was seen taken
        self._said_slow = False  # ... and the player told that it lasts
        self._asked_ticks: Tuple[int, float] = (0, 0.0)  # TSR_MAIN_TICKS as last seen while it is asked for, and since when
        self._done_at: Optional[float] = None  # when DSCLOG called it made (_made)
        self._before: Tuple[str, Optional[Stamp]] = ("", None)  # the game's folder, and what its slot had
        self._greq_before = 0  # Layout.greq_saves as it was asked for
        self._other: Optional[int] = None  # TSR_MAIN_TICKS as SAVE_REQ was given something that is no save (run)
        self._order: Dict[str, List[Sequence]] = {}  # {the game's folder: the order of its saves as last read or written}
        self._to_note: Dict[str, List[Tuple[Sequence, bool]]] = {}  # {...: the saves since that ORDER couldn't take, in
        #                                                               order, and whether this Loader saw it made last}
        self._unseen: Dict[Tuple[str, str], Tuple[int, Optional[Stamp]]] = {}  # {(..., kind): the slot of a save that the
        #                                                game called made and nobody found there, and what the slot has}
        self._failed: Dict[str, Dict[int, Stamp]] = {}  # {...: {slot: what a save that failed, or was never answered, left}}
        self._refused: Dict[str, Dict[int, Optional[Stamp]]] = {}  # {...: {slot: the save there that the game couldn't write over}}
        self._game_dir = ""
        self.load_up = False  # F9's LOAD window on its way or open: no combat log (Layout.hide_log)
        self._load_due = False  # ... and not asked for yet
        self._load_from: Optional[int] = None  # ... TSR_MAIN_TICKS as DSCLOG was told to take the log off
        self._region: Optional[int] = None  # the area last handled (or seen on the first look)
        self._arrival: Optional[Tuple[int, float]] = None  # (the new area, when its wait began)
        self._fought = False
        self._left_fight = False  # (the fight flag still up from a fight left by a load)
        self._loading = self._begun = False  # waiting for the map, round one since the last running map
        self._fight_over_at: Optional[float] = None
        self._auto_at: Optional[float] = None
        self._said_disk = False
        self._room_at: Optional[float] = None  # when the disk was last looked at for the game's own saves (_room_told)
        self._before_due: Tuple[Optional[int], bool] = (None, False)  # _region and _fought before the autosave due last
        self._said_off = False  # (NO_FOLDER)
        self._title_seen = False  # the title menu's LOAD window already has its page and row (_page_at_title)

    # ---- DSCLOG's side -----------------------------------------------------------------------

    def _word(self, gd, field: int) -> int:
        return struct.unpack("<H", gd.guest.read(self._hdr + field, 2))[0]

    def _tail(self, gd) -> int:
        """SAVE_TEXT's address."""
        return self._word(gd, self.layout.tail_seg) * 16 + self._word(gd, self.layout.save_off)

    def ranges(self, gd, tsr_hdr: int) -> List[Tuple[int, int]]:
        """(address, size) of every byte tick() writes: the helper's header fields, WAY_TEXT and SAVE_TEXT (a read-only
        view's writable list: ravlog)."""
        lay = self.layout
        fields = [lay.keys, lay.req] + ([lay.greq] if lay.greq is not None else [])
        out = [(tsr_hdr + f, 4 if f == lay.keys else 2) for f in fields]
        out += [(gd.ds * 16 + at, 1) for at in lay.page_letters] + [((gd.ds + lay.row_chosen[0]) * 16 + lay.row_chosen[1], 2),
                                                                           (gd.ds * 16 + lay.room_low, len(ROOM_LOW))]
        out.append((struct.unpack("<H", gd.guest.read(tsr_hdr + lay.tail_seg, 2))[0] * 16
                    + struct.unpack("<H", gd.guest.read(tsr_hdr + lay.save_off, 2))[0] - WAY_SIZE, WAY_SIZE + SAVE_FILE + SAVE_NAME))
        return out

    def banner(self, gd, text: str, area: int = 0) -> None:
        """TEXT for the game's own banner, as SAVING GAME, up for two seconds, the game standing still meanwhile (WAY_SAY):
        as a fight starts in AREA, before its first round, or at notice(), and once only. "": none any more."""
        gd.guest.write(self._tail(gd) - WAY_SIZE, text.encode("ascii").ljust(WAY_AREA, b"\0") + struct.pack("<H", area))

    def notice(self, gd) -> None:
        """banner()'s text up now."""
        self.run(gd, REQ_NOTICE)

    def run(self, gd, what: int) -> None:
        """WHAT asked for in SAVE_REQ, a script or REQ_NOTICE. DSCLOG's answer to it is waited for before a save is asked
        for: read as that one's, the player would be told of a save nobody made."""
        gd.guest.write(self._hdr + self.layout.req, struct.pack("<H", what))
        self._other = self._word(gd, self.layout.main_ticks)

    def take_back(self, gd) -> None:
        """run()'s, not taken yet, asked for no more."""
        gd.guest.write(self._hdr + self.layout.req, struct.pack("<H", 0))
        self._other = None

    def hold(self, gd) -> bool:
        """The game made to stand still in the map's main loop, its music playing on, until let_go(). False where it doesn't
        come there soon (a creature's turn), or has another request."""
        if self._hdr is None or self._asked or self._others_turn(gd) or gd._word(self.layout.screen_is) != ON_MAP:
            return False
        self.run(gd, REQ_HOLD)
        end = time.monotonic() + HOLD_WAIT
        while time.monotonic() < end:
            if self._word(gd, self.layout.req) != REQ_HOLD:
                return True
            time.sleep(0.005)
        self.let_go(gd)
        return False

    def let_go(self, gd) -> None:
        """The game goes on. (DONE, not 0: were the hold taken this very moment, a 0 would leave the game in it.)"""
        gd.guest.write(self._hdr + self.layout.req, struct.pack("<H", DONE))

    def _others_turn(self, gd) -> bool:
        """Whether run()'s has SAVE_REQ yet. It is over with DSCLOG's answer, or once it is seen taken back or lost: the
        map's main loop, which stands still under a banner, has gone on without one."""
        if self._other is None:
            return False
        got = self._word(gd, self.layout.req)
        if got == DONE or not got and (self._ticks - self._other) & 0xFFFF >= SAVING_PASSES:
            self._other = None
        return self._other is not None

    def _ask(self, gd, request: int) -> bool:
        """REQUEST in SAVE_REQ, with the map up. False where a window is there, or opens before DSCLOG has it: DSCLOG would
        save, or open the LOAD window, under that one, or once another game is loaded."""
        at = self._hdr + self.layout.req
        if gd._word(self.layout.screen_is) != ON_MAP:
            return False
        gd.guest.write(at, struct.pack("<H", request))
        end = time.monotonic() + TAKE_WATCH
        while time.monotonic() < end and self._word(gd, self.layout.req) == request:
            if gd._word(self.layout.screen_is) != ON_MAP and self._word(gd, self.layout.req) == request:  # (not DSCLOG's own)
                gd.guest.write(at, struct.pack("<H", 0))
                return False
            time.sleep(0.001)
        return True

    def _camping(self, gd) -> bool:
        if self.layout.camp is None:
            return False
        at, value = self.layout.camp
        try:
            return any(gd.creature(n)[at] == value for n in range(4))
        except IndexError:
            return False

    def _set_keys(self, gd) -> None:
        """The two keys DSCLOG's with the switch on, but the game's while the party camps (its F9
        breaks the camp, 810DCh)."""
        keys = (KEY_SAVE, KEY_LOAD) if self.keys and not self._camping(gd) else (NO_KEY, NO_KEY)
        if struct.unpack("<HH", gd.guest.read(self._hdr + self.layout.keys, 4)) != keys:
            gd.guest.write(self._hdr + self.layout.keys, struct.pack("<HH", *keys))
            if keys == self._keys_set:  # (another DSCLOG in the same place: a game started again in one DOSBox)
                self._seq = None
        self._keys_set = keys

    def _ask_save(self, gd, kind: str, slot: int, name: str, now: float) -> Optional[str]:
        """The request for a save written; a line if it can't be asked."""
        path = gd.guest.read(gd.ds * 16 + self.layout.save_path, SAVE_FILE).split(b"\0", 1)[0]
        file = path + slot_file(slot).encode("ascii")
        if len(file) >= SAVE_FILE:
            return f"{WHAT[kind]}: not made, the game's save folder has too long a name ({len(path)} letters)"
        text = file.ljust(SAVE_FILE, b"\0") + name.encode("cp437", "replace")[:NAME_MOST].ljust(SAVE_NAME, b"\0")
        gd.guest.write(self._tail(gd), text)
        if self.layout.greq is not None:
            gd.guest.write(self._hdr + self.layout.greq, struct.pack("<H", GREQ_QUICK + slot))
            self._greq_before = self._word(gd, self.layout.greq_saves)
        self._before = self._game_dir, self._stamp(slot)
        if not self._ask(gd, REQ_SAVE):
            return self._not_taken(kind)
        self._asked, self._taken, self._said_slow, self._done_at = (REQ_SAVE, now, kind, slot, name), None, False, None
        self._asked_ticks = self._ticks, now
        return None

    def _stamp(self, slot: int) -> Optional[Stamp]:
        saves = _all_saved(self._game_dir, (slot,), self.wotr, self.overlay)
        return saves[0].stamp if saves else None

    def _not_taken(self, kind: str) -> Optional[str]:
        """A save that a window, or an enemy's turn, came before: an autosave comes due again once the map is back."""
        if kind == QUICK:
            return BUSY
        self._region, self._fought = self._before_due  # (where a game is loading, _auto_due sees it next)
        return None

    def _known_order(self) -> Optional[Order]:
        """The order of the saves in the game's folder: the note's, or, where it can't be read, as it was last read or
        written, and the saves made since that it couldn't take. None where it can't be read and never was."""
        with contextlib.suppress(OSError):
            self._order[self._game_dir] = read_order(namedsaves.saves_dir(self._game_dir, self.wotr, self.overlay, sure=True))
        noted = self._order.get(self._game_dir)
        if noted is None:
            return None
        return [*noted, *(entry for entry, made in self._to_note.get(self._game_dir, ()) if made or entry not in noted)]

    def _note(self, slot: int) -> None:
        """The save just made in SLOT noted as the newest. In memory alone where the note can't be read or written, and in
        an area test, whose saves don't stay."""
        from . import areatest
        noted = self._known_order()
        last = dict(noted or ())  # (one that can't be read now, by a virus scanner perhaps, keeps its place ...
        saves = _all_saved(self._game_dir, QUICK_SLOTS + AUTO_SLOTS, self.wotr, self.overlay)
        there = {save.slot for save in saves}  # ... and so does one that is away: what keeps a folder in step may write it anew)
        saves = _by_age([*saves, *(Saved(away, "", (None, None), None) for away in last if away not in there)], noted or ())
        saves.sort(key=lambda save: save.slot == slot)
        order = [[save.slot, save.stamp[1] or last.get(save.slot)] for save in saves if save.stamp[1] or save.slot in last]
        try:
            if noted is None or areatest.CURRENT:
                raise OSError
            folder = namedsaves.saves_dir(self._game_dir, self.wotr, self.overlay, sure=True)
            with contextlib.suppress(Damaged):
                read_order(folder)  # (not over a note that can't be read: another Loader may have added to it)
            gff.write_atomic(os.path.join(folder, ORDER), json.dumps(order).encode())
            self._order[self._game_dir] = order
            self._to_note.pop(self._game_dir, None)
        except OSError:
            later = self._to_note.setdefault(self._game_dir, [])
            later += [(entry, entry[0] == slot) for entry in order if entry[0] == slot or entry not in (e for e, _ in later)]

    def _not_made(self, slot: int) -> None:
        """What SLOT has after a save that failed, or that nobody answered, noted: the save that was there, which the game
        couldn't write over, or something else. One that isn't whole is never kept for a good one."""
        game_dir, before = self._before
        save = next(iter(_all_saved(game_dir, (slot,), self.wotr, self.overlay)), None)
        now = save and save.stamp
        refused = now == before and (save is None or save.whole is not False)
        same, other = (self._refused, self._failed) if refused else (self._failed, self._refused)
        same.setdefault(game_dir, {})[slot] = now
        other.setdefault(game_dir, {}).pop(slot, None)
        if not refused and save and save.whole:  # (for a Loader started later too: F9 offered it as the newest)
            self._note_failed(save)

    def _note_failed(self, save: Saved) -> None:
        """SAVE, which can be read but the game said had failed, noted as the oldest. Not where the note can't be read or
        written, nor in an area test: then only this Loader knows of it."""
        from . import areatest
        with contextlib.suppress(OSError):
            path = os.path.join(namedsaves.saves_dir(self._before[0], self.wotr, self.overlay, sure=True), ORDER)
            order = [[save.slot, save.stamp[1]], *read_order(os.path.dirname(path))]
            if not areatest.CURRENT:
                gff.write_atomic(path, json.dumps(order).encode())

    def _made(self, slot: int) -> Optional[bool]:
        """Whether SLOT has another save than before, a whole one. None: it couldn't be read."""
        save = next(iter(_all_saved(self._game_dir, (slot,), self.wotr, self.overlay)), None)
        if save is None or save.stamp == self._before[1]:
            return False
        return save.whole

    def _save(self, gd, kind: str, slots: Tuple[int, ...], name: str, now: float) -> Optional[str]:
        """The next of SLOTS asked for, or why not."""
        slot, had = self._unseen.get((self._game_dir, kind), (0, None))
        if slot and self._stamp(slot) == had:  # (the same again: wherever the game saves, no second good save goes)
            # A new link to a player's save need not change the stamp.
            # Recheck the original slot without risking a second save.
            slots = (slot,)
        else:
            self._unseen.pop((self._game_dir, kind), None)
        order = self._known_order()
        slot = next_slot(self._game_dir, slots, self.wotr, self.overlay, order,
                         self._failed.get(self._game_dir, {}), self._refused.get(self._game_dir, {}))
        if slot in (UNWRITABLE, UNKNOWN_AGE):
            folder = namedsaves.saves_dir(self._game_dir, self.wotr, self.overlay)
            if gone := self._folder_gone(f"{WHAT[kind]}: not made", "save"):
                return gone
            if slot == UNWRITABLE:
                return NO_SLOT.format(WHAT[kind], folder)
            return (UNREAD_ORDER if order is None else UNREAD_DATE).format(WHAT[kind], os.path.join(folder, ORDER))
        return self._ask_save(gd, kind, slot, name, now)

    def _folder_gone(self, what: str, again: str) -> Optional[str]:
        """FOLDER_GONE of WHAT where the saves' folder isn't there, on a drive that is off, say; None where it is."""
        with contextlib.suppress(OSError):
            folder = namedsaves.saves_dir(self._game_dir, self.wotr, self.overlay)
            if look.found(folder) is None:
                return FOLDER_GONE.format(what, folder, again)
        return None

    def _ask_load(self, gd, game_dir: str, now: float) -> Optional[str]:
        slot = newest_slot(game_dir, self.wotr, self.overlay, self._known_order() or (),
                           self._failed.get(game_dir, {}))
        if slot is None:
            return self._folder_gone("Quick load: not done", "load") or "Quick load: no quick save or autosave yet"
        gd.guest.write(self._tail(gd), struct.pack("<H", slot - 1))
        self._asked = (REQ_LOAD, now, "", slot, "")
        if self.layout.hide_log:  # (the log off first: taken off with the window up, the map is drawn over it)
            gd.guest.write(self._hdr + self.layout.req, struct.pack("<H", 0))
            self.load_up, self._load_due, self._load_from = True, True, None
        elif not self._ask(gd, REQ_LOAD):
            self._asked = None
        return None

    @property
    def log_going(self) -> bool:
        """F9 pressed, and DSCLOG not told yet to take the combat log off."""
        return self._load_due and self._load_from is None

    def log_hidden(self, gd) -> None:
        """The dice log has told DSCLOG to take the combat log off for LOAD_UP: the window is asked for
        LOG_PASSES passes of the map's main loop from here."""
        if self.log_going:
            self._load_from = self._word(gd, self.layout.main_ticks)

    def _look_at_load(self, gd) -> None:
        """The window asked for once the combat log is off the picture; LOAD_UP over once it is shut (DSCLOG has
        answered)."""
        if not self.load_up:
            return
        if self._load_due:
            if gd._word(self.layout.screen_is) != ON_MAP:  # (a window the player opened since)
                self.load_up = self._load_due = False
                self._asked = None
            elif self._load_from is not None and (self._ticks - self._load_from) & 0xFFFF >= LOG_PASSES:
                self._load_due = False
                if not self._ask(gd, REQ_LOAD):
                    self.load_up, self._asked = False, None
        elif self._word(gd, self.layout.req) not in (0, REQ_LOAD):
            self.load_up = False

    def _in_the_way(self, gd, now: float, loading: bool) -> bool:
        """Whether a request not taken yet is given up: a window, a screen or an enemy's turn came first, or a game is
        LOADING. Taken later, it would be another moment's, or another game's."""
        ticks, since = self._asked_ticks
        if ticks != self._ticks:
            self._asked_ticks = self._ticks, now
        return (loading or gd._word(self.layout.screen_is) != ON_MAP or now - self._asked[1] >= ANSWER_WAIT
                or ticks == self._ticks and now - since >= STILL_WAIT)

    def _answer(self, gd, now: float, loading: bool) -> List[str]:
        """What came of the request, once DSCLOG says (or the wait is up)."""
        request, when, kind, slot, name = self._asked
        got = DONE if self._done_at is not None else self._word(gd, self.layout.req)
        if got == 0 and request == REQ_SAVE:  # (the game is saving: its answer may come late, and is this save's alone)
            if self._taken is None:
                self._taken = self._ticks
            if now - when < SAVING_WAIT:
                return []
            if (self._ticks - self._taken) & 0xFFFF >= SAVING_PASSES:
                self._asked = None
                self._not_made(slot)
            said, self._said_slow = self._said_slow, True
            return [] if said else [f"{WHAT[kind]}: the game hasn't finished it after a minute. Save again, in another slot, "
                                    "before you count on it"]
        if got == request:
            if not self._in_the_way(gd, now, loading):
                return []
            gd.guest.write(self._hdr + self.layout.req, struct.pack("<H", 0))
            self.load_up = False
            self._asked = None
            line = self._not_taken(kind) if request == REQ_SAVE else None
            return [line] if line else []
        if got == 0:  # (the LOAD window: open, or waiting for the combat log to be off)
            if now - when >= ANSWER_WAIT:
                if self._load_due:
                    self.load_up = self._load_due = False
                self._asked = None
            return []
        gd.guest.write(self._hdr + self.layout.req, struct.pack("<H", 0))
        if got == DONE and request == REQ_SAVE:
            made = self._made(slot)
            if not made:  # (the drive, or a virus scanner, may be slow with it)
                self._done_at = now if self._done_at is None else self._done_at
                if now - self._done_at < MADE_WAIT:
                    return []
            self._asked = self._done_at = None
            again = "Save again" if kind == QUICK else "Save by hand to be sure"
            if made is False:
                self._not_made(slot)
                if self._stamp(slot) != self._before[1]:  # (cut off)
                    return [f"{WHAT[kind]}: not made. {again}"]
                self._unseen[self._game_dir, kind] = slot, self._before[1]
                return [UNSEEN.format(WHAT[kind], namedsaves.saves_dir(self._game_dir, self.wotr, self.overlay))]
            if made is None:
                return [f"{WHAT[kind]}: {slot_file(slot)} can't be read, so the Loader can't tell if it was made. {again}"]
        self._asked = None
        if request == REQ_LOAD:
            self.load_up = False  # (shut since _look_at_load: with the answer taken here, it never learned)
            return []
        if got == IN_FIGHT:
            return [self._no_fight_save()] if kind == QUICK else []
        if got == DONE:
            self._note(slot)
            self._preferences_kept(gd)
            if kind == AUTO:
                self._auto_at = now
            self.label = WHAT[kind]
            return [f"{self.label}: \"{name}\" (the QUICK page, slot {slot})"] + self._edges_kept(gd, slot)
        self._not_made(slot)
        return [f"{WHAT[kind]}: not made, because the game could not write {slot_file(slot)}. Check that the disk "
                "isn't full and the file isn't read-only. Then save again"]

    def _no_fight_save(self) -> str:
        """F5 in a fight: a word over the leader, the log being shut as often as not, and the log's line."""
        self.label = NOT_IN_A_FIGHT
        return "Quick save: not made. The game can't save in a fight"

    def _preferences_kept(self, gd) -> None:
        """The game's difficulty, volumes and switches into its roster file, as its SAVE window writes them with a save:
        a load takes them from there. A roster that can't be read or written is left as it is, for the save is made."""
        base = gd.ds * 16
        now = b"".join(gd.guest.read(base + at, size) for at, size in self.layout.prefs)
        folder = namedsaves.saves_dir(self._game_dir, self.wotr, self.overlay)
        sfxvolume.keep_preferences(find_file(folder, ownsaves.CHARACTERS), now)

    def _edges_kept(self, gd, slot: int) -> List[str]:
        """A line where the sequel's roster hasn't got the map's limits that go with the save just made in SLOT."""
        lay = self.layout
        if lay.greq is None:
            return []
        try:
            folder = namedsaves.saves_dir(self._game_dir, self.wotr, self.overlay)
            with open(find_file(folder, ownsaves.CHARACTERS) or "", "rb") as f:
                kept = gff.read_gff(f.read()).get(("GREQ", GREQ_QUICK + slot), b"")[:LIMITS_SIZE]
        except (OSError, gff.GffError, struct.error):
            kept = b""
        if self._word(gd, lay.greq_saves) != self._greq_before and kept == gd.guest.read(gd.ds * 16 + lay.limits, LIMITS_SIZE):
            return []
        return [f"But the map's edges couldn't be saved with it in {ownsaves.CHARACTERS}. After you load it, the "
                "view may stop short of the edges or run past them until you go to another area"]

    # ---- the policy --------------------------------------------------------------------------

    def _disk_ok(self, game_dir: str, out: List[str], say: bool) -> bool:
        free = disk_free(game_dir, self.wotr, self.overlay)
        if free is None or free >= DISK_LEAST:
            self._said_disk = False
            return True
        if say or not self._said_disk:
            out.append(f"No quick save or autosave: the disk is nearly full ({free // 1024} KB free)")
        self._said_disk = True
        return False

    def _room_told(self, gd, now: float) -> None:
        """The game told whether its own saves (F1, SAVE in its menu) have room: DOSBox gives it a fixed 262 MB. A save
        that filled the disk cut its working file, DARKRUN.GFF, short, and the save after it ended the game."""
        if self._room_at is not None and 0 <= now - self._room_at < ROOM_EVERY:
            return
        self._room_at = now
        free = disk_free(self._game_dir, self.wotr, self.overlay)
        words = NO_ROOM if free is not None and free < DISK_LEAST else ROOM_LOW
        at = gd.ds * 16 + self.layout.room_low
        there = gd.guest.read(at, len(ROOM_LOW))
        if there != words and there in (ROOM_LOW, NO_ROOM):
            gd.guest.write(at, words)

    def _auto_due(self, gd, loading: bool, now: float, can_request: bool) -> Optional[str]:
        """Observe the game and return the reason for an autosave when the request slot is free."""
        region = gd.region()
        fighting = gd.fight_on()
        if loading:
            self.loaded()
        # The load signal can end before the map runs with the saved region. Take that
        # first running map as our starting point, even if a different region was visible.
        if self._loading:
            self._region, self._arrival = region, None
            screen = gd._word(self.layout.screen_is)
            # Initiative can arrive before the first loading check. Keep that round
            # even if the fight ends before the map runs. A flag alone may be stale.
            self._left_fight = fighting and not self._begun
            self._fought, self._fight_over_at = self._begun, None
            if not loading and self._running and screen == ON_MAP:
                self._loading = self._begun = False
            return None
        self._begun = False  # a later load must not inherit this fight's round one
        if self._region is None:
            self._region, self._arrival = region, None
            self._fought, self._fight_over_at = fighting, None
            return None
        if not fighting:
            self._left_fight = False
        elif self._left_fight:
            return None
        if region in self.layout.passing:
            self._arrival = None
            return None
        if self._arrival is not None and self._arrival[0] != region:
            self._arrival = None
        if fighting:
            self._fought, self._fight_over_at = True, None
            return None
        ready = self._running and gd._word(self.layout.screen_is) == ON_MAP and not self._camping(gd)
        spaced = self._auto_at is None or now - self._auto_at >= AUTO_GAP
        if region != self._region:
            if not ready:
                self._arrival = None  # (counted again from when the map is back)
                return None
            if self._arrival is None:
                self._arrival = (region, now)
            if can_request and now - self._arrival[1] >= AREA_WAIT:
                self._region, self._arrival = region, None
                self._fought, self._fight_over_at = False, None
                return self.layout.region_name(region)  # (always: coming in is worth its save)
            return None
        if self._fought:
            if not ready:
                self._fight_over_at = None
                return None
            if self._fight_over_at is None:
                self._fight_over_at = now
            # A fight that comes due during the cooldown is skipped, even if a request is active.
            if now - self._fight_over_at >= FIGHT_WAIT and (can_request or not spaced):
                self._fought, self._fight_over_at = False, None
                return AFTER_FIGHT if spaced else None
        return None

    def _pressed_again(self, pressed: Tuple[bool, bool], out: List[str]) -> Tuple[bool, bool]:
        """The keys of PRESSED, as a request is on its way, that still have something to do after it. The game stands still
        while it saves: a second F5 asks for the save that is being made. With F9's window on its way there is no saving."""
        if self._asked[0] == REQ_LOAD:
            out += [BUSY] * pressed[0]
            return False, False
        return pressed[0] and (self._asked[2] != QUICK or self._done_at is not None), pressed[1]

    def fight_begins(self) -> None:
        """A fight's first round is rolled: the flag is this fight's, whatever was up before it."""
        self._begun, self._left_fight = True, False

    def loaded(self) -> None:
        """A game is being loaded: where its party is, there is nothing to save."""
        self._loading = True
        self._region = None

    def _page_at_title(self, gd, game_dir: Optional[str]) -> None:
        """As the title menu comes up, once: its LOAD window will open on the save made last (on page 1 it did, though after a
        lost fight that save is mostly on the QUICK page). The player's own turns of the page there stay; on the map the
        helper puts the page of 1 to 4 last used back."""
        if gd._word(self.layout.screen_is) != AT_TITLE:
            self._title_seen = False
        elif game_dir and not self._title_seen:
            self._title_seen = True
            place = newest_place(game_dir, self.wotr, self.overlay, self._known_order() or (), self._failed.get(game_dir, {}))
            if place:
                for at in self.layout.page_letters:
                    gd.guest.write(gd.ds * 16 + at, place[0].encode())
                segment, at = self.layout.row_chosen
                gd.guest.write((gd.ds + segment) * 16 + at, struct.pack("<H", place[1]))

    def tick(self, gd, tsr_hdr: Optional[int], game_dir: Optional[str], loading: bool, now: float) -> List[str]:
        """One pass: the keys counted since the last, an autosave due, a request's answer. GAME_DIR None: it can't be told
        (or not yet), and nothing is saved or loaded; "": the same, and the player is told."""
        if tsr_hdr is None or gd is None:
            return []
        out: List[str] = []
        self._game_dir = game_dir or self._game_dir
        if tsr_hdr != self._hdr:  # (a new DSCLOG: nothing asked, nothing pressed yet)
            if self._asked is not None and self._asked[0] == REQ_SAVE:
                self._not_made(self._asked[3])
            self._other = self._done_at = None
            self._hdr, self._seq, self._keys_set, self._ticks, self._asked = tsr_hdr, None, None, None, None
            self._region, self._auto_at, self.load_up, self._load_due = None, None, False, False
            self._held = False, False
            if self._word(gd, self.layout.req) in (REQ_SAVE, REQ_LOAD):  # (of a Loader stopped before DSCLOG took it)
                gd.guest.write(self._hdr + self.layout.req, struct.pack("<H", 0))
        self._set_keys(gd)
        self._page_at_title(gd, game_dir)
        if game_dir:
            self._room_told(gd, now)
        ticks = self._word(gd, self.layout.main_ticks)
        self._running, self._ticks = self._ticks is not None and ticks != self._ticks, ticks
        # A defeat can return to the title while a banner owns SAVE_REQ.
        # Discard that fight's initiative even if _auto_due misses the title.
        if self._begun and gd._word(self.layout.screen_is) == AT_TITLE:
            self._begun = False
        if self._others_turn(gd):
            if loading:
                self.loaded()
            return out  # (a key pressed now is taken after it)
        seq = struct.unpack("<HH", gd.guest.read(self._hdr + self.layout.seq, 4))
        pressed = (False, False) if self._seq is None or not self.keys else (seq[0] != self._seq[0], seq[1] != self._seq[1])
        self._seq = seq
        self._look_at_load(gd)
        if self._asked is not None:
            pressed = self._pressed_again(pressed, out)
            out += self._answer(gd, now, loading)
        pressed = self._held = pressed[0] or self._held[0], pressed[1] or self._held[1]
        if any(pressed) and gd._word(self.layout.screen_is) != ON_MAP:  # (a window since: as a request not taken yet)
            out += [BUSY] * pressed[0]
            pressed = self._held = False, False
        can_request = self._asked is None and not any(pressed)
        if not game_dir:
            self.loaded()
            if game_dir == "" and self._asked is None:
                if not self._said_off and (self.keys or self.auto):
                    out.append(NO_FOLDER.format("Quick saves and autosaves are"))
                    self._said_off = True
                elif any(pressed):
                    out.append(NO_FOLDER.format("Quick save is" if pressed[0] else "Quick load is"))
                self._held = False, False
            return out
        self._said_off = False
        before = self._region, self._fought
        due = self._auto_due(gd, loading, now, can_request) if self.auto else None
        if due is not None:
            self._before_due = before
        if not self.auto:
            self._region = None  # (switched on later: from where the party is then)
        if self._asked is not None or loading:
            return out  # (one at a time; a key pressed meanwhile is held till this is over)
        line = None
        self._held = False, pressed[0] and pressed[1]
        if pressed[0]:
            if gd.fight_on():
                line = self._no_fight_save()
            elif self._disk_ok(game_dir, out, True):
                line = self._save(gd, QUICK, QUICK_SLOTS, quick_name(gd.game_time(), self.wotr), now)
        elif pressed[1]:
            line = self._ask_load(gd, game_dir, now)
        elif due is not None and self._disk_ok(game_dir, out, False):
            name = auto_name(due, gd.game_time(), self.layout.name_most, self.layout.name_dots, self.wotr)
            line = self._save(gd, AUTO, AUTO_SLOTS, name, now)
        if line:
            out.append(line)
        return out
