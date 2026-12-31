"""The game menu's Journal: the quests and the talks as a list beside a page, for the paused game.

make(log, folder, wide) reads the running game's quests and journal once and returns a View, which never changes:
its page(0) is the picture, its buttons(0) what can be clicked there, and a click whose target is 0x8000 + n is
answered by the View ask(n) returns. pagescreen.show puts them on the screen (a window over DOSBox, or Dark Sun
Recompiled's own), as calendarscreen does the calendar.

  * QUESTS: the Journal tab's own (quests.listing), the open ones first.
  * TALKS: the journal's entries put together in talks (talks), a line each under their day and place, the newest
    shown first. Rewards and message boxes aren't talk and are left to the Loader's Journal tab.

Only what shows is laid out and drawn, so a journal of thousands of entries opens as fast as a short one.
"""
import struct
from functools import lru_cache
from typing import Dict, List, NamedTuple, Optional, Sequence, Tuple

from . import art, journal, journalboard as board, pagescreen, quests, saidin, speakers, tyrcalendar
from .files import find_file
from .journalboard import DARK, GOLD, INK, SHADE, SHADOW, SMALL
from .pagescreen import ASK, CLOSE, Button

TITLE = "The Journal"
LEFT, RIGHT, HOME, UP, DOWN = pagescreen.KEYS[1:]
QUESTS, TALKS = 0, 1
TABS = ("QUESTS", "TALKS")
LAST = -1  # (Spot.page: the last page, for PREV into the item before)

NARRATION, UNKNOWN = speakers.NARRATION, "Someone"
NO_QUESTS, NO_TALKS = "No quests yet.", "No talks written down yet."
QUESTS_UNREAD = "The quests can't be read just now."
NOT_KEPT = "No journal is being kept. To start one, turn on Keep a journal in the Loader's Journal tab."
NO_PORTRAIT = "No portrait."
# a menu's heading that asks nothing the talk before it hasn't
_TITLES = ("what do you say", "answer yes or no")

# Game seconds from one entry to the next (journal entries don't say where a talk ends): the same person after a
# longer wait is another talk, and someone who speaks again this soon after another speaks in the same scene.
TALK_GAP, SCENE_GAP = journal.TALK_GAP, 5


class Words(NamedTuple):
    """A paragraph of a page: what kind of line it is, and its text."""
    kind: str  # "text", "narration", "chosen", "name" (another speaker's), "progress"
    text: str


class Item(NamedTuple):
    """A line of a list and what its page shows."""
    name: str
    heads: Tuple[str, ...]  # what stands over its group in the list (a talk's day and place, or "OPEN (3)")
    place: str
    group: int
    done: bool = False  # a finished quest
    portrait: Optional[int] = None
    when: str = ""
    entries: Tuple = ()  # a talk's journal entries, each with its speaker (None: narration)
    words: Tuple[Words, ...] = ()  # a quest's paragraphs


class Spot(NamedTuple):
    """Where the reader is in one list."""
    item: int = 0
    page: int = 0
    first: int = 0  # the list's first line shown


class Row(NamedTuple):
    """A line of the list as it shows."""
    y: int
    lines: Tuple[str, ...]
    item: int  # its number, or HEAD, PLACE or MORE


HEAD, PLACE, MORE = -1, -2, -3
MARK = 11  # the height of a "(3 more)" line, and of a list's line of one row
LINE = SMALL.height


# ---- what there is to show ----------------------------------------------------------

def _words(entry, who: Optional[str]) -> List[Words]:
    if entry.kind == journal.CHOSEN:
        return [Words("chosen", "> " + entry.text)]
    text = entry.text
    if not text.strip() and not entry.title.strip().casefold().startswith(_TITLES):
        text = entry.title
    return [Words("text" if who else "narration", line) for line in text.split("\n") if line.strip()]


def talks(entries: Sequence[journal.Entry], speaker) -> List[Tuple[Optional[str], List[Tuple]]]:
    """The talks among a journal's ENTRIES, oldest first, each (who, [(entry, who says it), ...]); who is SPEAKER's
    word, None for narration. A talk is what one person says and is told, with the narration round it; one who
    speaks again as a scene goes on makes the scene one talk, under the first one's name. Narration that the game's
    scripts have in another place (_elsewhere) is a talk of its own: the arena's vulture loses its feathers in the
    same game second as the prisoner beneath it dies."""
    out: List[Tuple[Optional[str], List[Tuple]]] = []
    scene = 0  # (the first of the talks in the scene now)
    for entry in entries:
        if entry.kind not in (journal.TALK, journal.CHOSEN):
            continue
        last = out[-1][1][-1][0] if out else None
        if entry.kind == journal.CHOSEN:
            if last is not None and journal.place(last) == journal.place(entry):
                out[-1][1].append((entry, out[-1][0]))  # (however long the player thought about it)
            else:
                out.append((None, [(entry, None)]))
            continue
        who = speaker(entry) if entry.portrait or entry.written else None
        if who == NARRATION:
            who = None
        if last is None or not journal.near(last, entry, SCENE_GAP):
            scene = len(out)
        if last is not None and journal.near(last, entry, TALK_GAP):
            if who is None and _elsewhere(entry, out[-1][1]):
                out.append((None, [(entry, None)]))
                continue
            if who is None or who == out[-1][0]:
                out[-1][1].append((entry, who))
                continue
            if out[-1][0] is None and journal.near(last, entry, SCENE_GAP) \
                    and not _elsewhere(entry, out[-1][1]):  # (the narration that led to them)
                out[-1] = (who, out[-1][1] + [(entry, who)])
                continue
            back = next((i for i in range(scene, len(out)) if out[i][0] == who), None)
            if back is not None:
                merged = [line for _, lines in out[back:] for line in lines]
                out[back:] = [(who, merged + [(entry, who)])]
                continue
        out.append((who, [(entry, who)]))
    return out


def _elsewhere(entry, lines: Sequence[Tuple]) -> bool:
    """ENTRY can't be of the talk LINES, one of them narration: the one's words come from scripts that have nothing
    to do with the other's (saidin.Scripts.apart). Not known: it can be."""
    scripts = saidin.scripts(entry.game == quests.WOTR)
    if scripts is None:
        return False
    # (what was said, not the narration round it, which can be another place's itself)
    said = [line for line, who in lines if who] or [line for line, _ in lines]
    return scripts.apart((entry.text, *entry.replies), [words for line in said for words in (line.text, *line.replies)])


def _talk_items(log, sequel: bool) -> List[Item]:
    entries = log.journal.own()
    named = journal.names(entries, log)

    def speaker(entry) -> str:
        name = named(entry)
        return UNKNOWN if not name or name.startswith(journal.UNNAMED) else name

    region = lru_cache(maxsize=None)(journal.region_name)
    out: List[Item] = []
    group, here = -1, None
    for who, lines in talks(entries, speaker):
        first = lines[0][0]
        place, name = journal.place(first), region(first.region, first.game)
        if place != here:
            group, here = group + 1, place
        day = tyrcalendar.today_name(tyrcalendar.date_of(first.clock, sequel)[1]) if first.clock is not None else ""
        portrait = next((e.portrait for e, says in lines if says and says == who and e.portrait), None)
        out.append(Item(who or NARRATION, (day, name), name, group, False, portrait,
                        journal.time_of(first.clock, sequel), tuple(lines)))
    return out


def _quest_items(log, sequel: bool) -> Tuple[List[Item], bool]:
    """(the quests, the game's flags could be read)."""
    try:
        state = quests.read_state(log.game) or log.quest_state
    except (OSError, struct.error, IndexError, ValueError):
        state = log.quest_state
    rewards = quests.rewards_of(log.journal.own()) if log.journal is not None else []
    open_, finished = quests.listing(state, rewards, quests.WOTR if sequel else quests.SL)
    out = []
    for group, (head, found) in enumerate((("OPEN", open_), ("FINISHED", finished))):
        for quest in found:
            words = [Words("text", quest.ended if group else quest.told)]
            steps = "" if group else quests.progress_line(quest, state)
            if steps:
                words.append(Words("progress", steps))
            out.append(Item(quest.name, (f"{head} ({len(found)})",), quest.area, group, bool(group), words=tuple(words)))
    return out, state is not None


# ---- laid out -----------------------------------------------------------------------

class Book:
    """The two lists as one size of the screen shows them: nothing of the game's is read after it is made."""

    def __init__(self, log, folder: str, wide: bool):
        self.folder, self.wide, self.sequel = folder, bool(wide), bool(log.game.sequel)
        self.layout = board.LAYOUTS[self.wide]
        self.font = board.Board(folder, self.wide).font
        found, read = _quest_items(log, self.sequel)
        kept = log.journal is not None
        self.items = (found, _talk_items(log, self.sequel) if kept else [])
        self.empty = (NO_QUESTS if read else QUESTS_UNREAD, NO_TALKS if kept else NOT_KEPT)
        self._names: Dict[Tuple[int, int], Tuple[str, ...]] = {}
        self._pages: Dict[Tuple[int, int], List[list]] = {}

    def start(self, tab: int) -> Spot:
        """The list as it opens: the first quest, or the newest talk."""
        return self.spot(tab, 0 if tab == QUESTS else len(self.items[tab]) - 1)

    # the list

    def _name(self, tab: int, i: int) -> Tuple[str, ...]:
        if (tab, i) not in self._names:
            room = self.layout.list.width - (11 if tab == QUESTS else 8)
            self._names[tab, i] = tuple(board.wrap(self.items[tab][i].name, room, SMALL, 3))
        return self._names[tab, i]

    def window(self, tab: int, first: int) -> Tuple[List[Row], int]:
        """The list's rows from item FIRST on, its day and place over it again, and the item after the last shown."""
        items, column = self.items[tab], self.layout.list
        rows: List[Row] = []
        y = column.top
        if first:
            rows.append(Row(y, (f"({first:,} more)",), MORE))
            y += MARK
        i = first
        while i < len(items):
            new, at = [], y
            before = items[i - 1] if i > first else None
            if before is None or before.group != items[i].group:
                at += 5 if before else 0
                heads = items[i].heads
                for n, head in enumerate(heads):
                    if not head or (n == 0 and before and before.heads[0] == head):  # (the same day, elsewhere)
                        continue
                    kind = PLACE if n else HEAD
                    lines = tuple(board.wrap(head, column.width, SMALL if n else self.font, 2))
                    new.append(Row(at, lines, kind))
                    at += (LINE * len(lines) + 3) if n else (self.font.height * len(lines) + (3 if tab == QUESTS else 2))
            new.append(Row(at, self._name(tab, i), i))
            at += LINE * len(self._name(tab, i)) + 3
            if i > first and at + (MARK if i + 1 < len(items) else 0) > column.bottom:
                break
            rows += new
            y, i = at, i + 1
        if i < len(items):
            rows.append(Row(y, (f"({len(items) - i:,} more)",), MORE))
        return rows, i

    def ending(self, tab: int, end: int) -> int:
        """The first item of the window that shows the most items up to END (not in it)."""
        first = max(0, end - 1)
        while first and self.window(tab, first - 1)[1] >= end:
            first -= 1
        return first

    def spot(self, tab: int, item: int, page: int = 0, first: Optional[int] = None) -> Spot:
        """ITEM picked, the list moved from FIRST only as far as shows it and, with room, its neighbours."""
        count = len(self.items[tab])
        if not count:
            return Spot()
        item = min(max(item, 0), count - 1)
        before, after = max(item - 1, 0), min(item + 2, count)
        first = before if first is None else min(first, before)
        if self.window(tab, first)[1] < after:
            first = min(self.ending(tab, after), before)
            if self.window(tab, first)[1] <= item:
                first = item
        return Spot(item, page, min(first, self.ending(tab, count)))

    # the page

    def _portrait(self, number: int) -> Optional[art.Pixels]:
        if (number >= speakers.RAV_PORTRAITS) != self.sequel:
            return None
        if not self.sequel:
            return art.GameArt.of(self.folder).portrait(number)
        face = art.sequel_portrait(find_file(self.folder, "RESOURCE.GFF"), speakers.number(number))
        return face if self.wide or not face else board.halved(face)

    def _talk_words(self, item: Item) -> List[Words]:
        out: List[Words] = []
        says = item.name
        for entry, who in item.entries:
            words = _words(entry, who)
            if words and who and entry.kind != journal.CHOSEN and who != says:
                out.append(Words("name", who))
                says = who
            out += words
        return out

    def _header(self, item: Item, talk: bool, again: bool) -> Tuple[list, int]:
        """The marks over a page's text, and where the text begins. AGAIN: a talk's page after its first."""
        x, width, y, _ = self.layout.page
        marks: list = []
        if not talk or again:
            for line in board.wrap(item.name, width, self.font, 2):
                marks.append(("left", x, y, line, SHADE))
                y += self.font.height + 2
            if not again:
                for line in board.wrap(item.place, width, SMALL, 2):
                    marks.append(("left", x, y, line, DARK, SMALL))
                    y += LINE + 3
            marks.append(("rule", x, x + width, y))
            return marks, y + 7
        face = self._portrait(item.portrait) if item.portrait else None
        side, bottom = x, y
        if face:
            marks.append(("face", x + 1, y + 1, face))
            side, bottom = x + len(face[0]) + 9, y + len(face) + 2
            y += 2
        room = x + width - side
        for line in board.wrap(item.name, room, self.font, 2):
            marks.append(("left", side, y, line, SHADE))
            y += self.font.height + 1
        y += 2
        for text, color in ((item.place, DARK), (item.when, INK),
                            (NO_PORTRAIT if item.portrait and not face else "", INK)):
            for line in board.wrap(text, room, SMALL, 2) if text else ():
                marks.append(("left", side, y, line, color, SMALL))
                y += LINE + 2
        return marks, max(y, bottom) + 5

    def pages(self, tab: int, i: int) -> List[list]:
        """Item I's pages, each its marks."""
        if (tab, i) in self._pages:
            return self._pages[tab, i]
        item, talk = self.items[tab][i], tab == TALKS
        x, width, _, bottom = self.layout.page
        font = SMALL if talk and not self.wide else self.font
        step = font.height + (1 if talk else 2)
        marks, y = self._header(item, talk, False)
        out, fresh = [marks], True
        who = named = item.name  # who says the words, and the name that stands over them on this page

        def name(y: int) -> int:
            for line in board.wrap(who, width, font, 2):
                marks.append(("left", x, y, line, SHADE, font))
                y += step
            return y + 3
        for kind, text in self._talk_words(item) if talk else item.words:
            if kind == "name":  # (put with the first words under it)
                who = text
                continue
            color = {"chosen": board.CHOSEN, "narration": DARK, "progress": DARK}.get(kind, INK)
            inset = board.width_of("> ", font) if kind == "chosen" else 0
            lines = board.wrap(text[2:] if inset else text, width - inset, font)
            y += 0 if fresh else 3
            if kind == "text" and who != named:
                # (a name goes over to the next page with the words under it)
                if y + step * len(board.wrap(who, width, font, 2)) + 3 + font.height > bottom:
                    y = bottom
                else:
                    y, named = name(y), who
            for n, line in enumerate(lines):
                if y + font.height > bottom:
                    marks, y = self._header(item, talk, True)
                    out.append(marks)
                    named = item.name
                    if kind == "text" and who != named:  # (over words that go on from the page before, too)
                        y, named = name(y), who
                if inset and not n:
                    marks.append(("left", x, y, ">", color, font))
                marks.append(("left", x + inset, y, line, color, font))
                y += step
            fresh = False
        self._pages[tab, i] = out
        return out


# ---- what is shown ------------------------------------------------------------------

class View(pagescreen.Pages):
    """One picture of the Journal and its buttons: TAB's list and page at its of SPOTS, one Spot a tab."""

    def __init__(self, book: Book, tab: int, spots: Tuple[Spot, Spot]):
        self.book, self.tab, self.spots = book, tab, spots
        items = book.items[tab]
        spot = spots[tab]
        self.length = len(book.pages(tab, spot.item)) if items else 1
        self.page_shown = self.length - 1 if spot.page == LAST else min(spot.page, self.length - 1)
        self.rows, self.end = book.window(tab, spot.first) if items else ([], 0)
        self._asks: List[Tuple[int, Tuple[Spot, Spot]]] = []
        self._buttons = self._made()

    @property
    def wide(self) -> bool:
        return self.book.wide

    def _to(self, spot: Spot, tab: Optional[int] = None) -> int:
        """The target that asks for SPOT in TAB (None: this one)."""
        tab = self.tab if tab is None else tab
        spots = (spot, self.spots[1]) if tab == QUESTS else (self.spots[0], spot)
        self._asks.append((tab, spots))
        return ASK + len(self._asks) - 1

    def _turned(self, step: int) -> Optional[Spot]:
        """The page before or after this one, on into the next item; None past the last."""
        spot, count = self.spots[self.tab], len(self.book.items[self.tab])
        if 0 <= self.page_shown + step < self.length:
            return self.book.spot(self.tab, spot.item, self.page_shown + step, spot.first)
        if not 0 <= spot.item + step < count:
            return None
        return self.book.spot(self.tab, spot.item + step, LAST if step < 0 else 0, spot.first)

    def _made(self) -> List[Button]:
        book, tab, spot, layout = self.book, self.tab, self.spots[self.tab], self.book.layout
        out = []
        for i, rect in enumerate(layout.tabs):  # (the one shown: back to how it opens)
            out.append(Button(*rect, self._to(book.start(i), i) if i == tab else self._to(self.spots[i], i), HOME if i == tab else None))
        self.turns = tuple(self._turned(step) for step in (-1, 1))
        for rect, turned, key in zip(layout.foot, self.turns, (LEFT, RIGHT)):
            if turned:
                out.append(Button(*rect, self._to(turned), key))
        out.append(Button(*layout.foot[2], CLOSE))
        up, down = (spot.first <= spot.item + step < self.end for step in (-1, 1))
        for n, row in enumerate(self.rows):
            left, right = layout.list.x - 3, layout.list.x + layout.list.width + 2
            rect = left, row.y - 1, right, row.y + LINE * len(row.lines) + 1
            if row.item == MORE:
                if n == 0:
                    first, key = book.ending(tab, spot.first), None if up else UP
                else:
                    first, key = min(self.end, book.ending(tab, len(book.items[tab]))), None if down else DOWN
                out.append(Button(*rect, self._to(spot._replace(first=first)), key))
            elif row.item >= 0 and row.item != spot.item:
                key = {spot.item - 1: UP, spot.item + 1: DOWN}.get(row.item)
                out.append(Button(*rect, self._to(book.spot(tab, row.item, 0, spot.first)), key))
        return out

    def buttons(self, i: int = 0) -> List[Button]:
        return list(self._buttons)

    def ask(self, n: int) -> "View":
        """The view button target ASK + N asks for (a number this view has no button of: this view)."""
        return View(self.book, *self._asks[n]) if 0 <= n < len(self._asks) else self

    def marks(self) -> list:
        """What is drawn on the board."""
        book, tab, spot, layout = self.book, self.tab, self.spots[self.tab], self.book.layout
        items = book.items[tab]
        out: list = [("tab", rect, label, i == tab) for i, (rect, label) in enumerate(zip(layout.tabs, TABS))]
        label = f"Page {self.page_shown + 1}/{self.length}"
        right, top = layout.counter
        out.append(("left", right - board.width_of(label, book.font), top, label, GOLD, None, board.STONE_SHADOW))
        out += [("stone", rect, label, on) for rect, label, on in
                zip(layout.foot, ("< PREV", "NEXT >", "DONE"), (*map(bool, self.turns), True))]
        if not items:
            x, width, y, _ = layout.page
            for line in board.wrap(book.empty[tab], width, book.font):
                out.append(("left", x, y, line, INK))
                y += book.font.height + 2
            return out
        x, inset = layout.list.x, 11 if tab == QUESTS else 8
        for y, lines, item in self.rows:
            on, done = item == spot.item, item >= 0 and items[item].done
            if on:
                out.append(("strip", x - 3, y - 1, x + layout.list.width + 2, y + LINE * len(lines) + 1))
            if item >= 0 and tab == QUESTS:
                out.append(("tick" if done else "spot", x, y))
            font = None if item == HEAD else SMALL
            color = (GOLD if on else DARK if item == HEAD or tab == QUESTS and item >= 0 and not done
                     else SHADE if item == MORE else INK)
            for n, line in enumerate(lines):
                out.append(("left", x + (inset if item >= 0 or item == MORE else 0), y + n * (font or book.font).height, line,
                            color, font, DARK if on else SHADOW))
        return out + book.pages(tab, spot.item)[self.page_shown]

    def page(self, i: int = 0) -> bytes:
        """The picture: RGB, 3 bytes a pixel, 320 by 200 or 480 by 270."""
        drawn = board.Board(self.book.folder, self.wide)
        drawn.draw(self.marks())
        return drawn.data()


def make(log, folder: str, wide: bool) -> View:
    """The Journal of the game LOG (dicelog.DiceLog, ravlog.RavDiceLog) is attached to, its quests first. FOLDER:
    that game's own, for the board, the font and the faces. WIDE: 480 by 270, else 320 by 200."""
    book = Book(log, folder, wide)
    return View(book, QUESTS, (book.start(QUESTS), book.start(TALKS)))


def show(log):
    return pagescreen.show(log, TITLE, lambda folder, wide: make(log, folder, wide), key="j")
