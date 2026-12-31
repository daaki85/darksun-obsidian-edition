"""Names floating over figures on the map (DSCLOG's LABELS): a spell's name over its caster as it
is cast (DSCLOG's CAST_SITE, the dice log's KIND_CAST), "Miss" over whom an attack missed, and
"Armor: 7 left" over a creature whose spell has used a charge (the dice log's charge lines).

The Loader draws each in the game's font, its ink with a dark edge round it, as a one-bit mask of the
ink (ROW bytes a row, bit 0 of the first byte the leftmost pixel) into one of DSCLOG's SLOTS in its
tail; the helper puts the edge on every pixel off the ink next to one of it (masks' edge: DSCLOG's
LP_VROW, which took the edge's mask's 176 bytes a slot out of upper memory, 2026-11-28). The tail's
segment is the header's TSR_TAIL_SEG, the slots' offset there TSR_LABELS. DSCLOG places it over the figure's feet and puts it on the screen again as
the game draws there. A label stays SHOW_FOR seconds; a new one takes the slot of one over the same
figure, else a free one, else the oldest; but a charge used (PRIORITY, CHARGE_FOR seconds) is
never replaced by a "Miss" or a spell's name while it shows. A slot is written with its number 0 first, so DSCLOG
never puts a half-written one, then a new number for the new label.

The same slots carry the names of things that can be used while Alt is held (usable.py; Labels.names):
standing labels of the lowest priority, which take free slots only, and which a click acts on as on
their things (CLICK: DSCLOG's NAME_HIT); and, in a fight, the chance to
hit over the enemy under the pointer (hover.py; Labels.hover), one standing label lower still.

Dark Sun Recompiled draws the labels itself (its runtime/fight_text.c), and keeps those that pass (moving, 2026-12-30):
each rises over its figure, older ones pushed up, and fades. Such a label has a mark in its mask's last row, which never
has ink: its KIND and its time in tenths of a second. The program sets TAKEN there once it has it, and the slot is free
for the next (_pump), so every miss is seen and four slots do for any number. A program that doesn't (an older one, or
one with another screen up) leaves the mark alone, and the labels stand in their slots as in DOSBox.
"""

import struct
from typing import Dict, List, Optional, Tuple

from . import combatlog

TSR_TAIL_SEG, TSR_LABELS = 1834, 1838  # DSCLOG's header: its tail's segment, LBL_SLOTS's offset there
SLOTS = 4               # (DSCLOG's LBL_SLOTS)
ROW = 16                # (LBL_ROW) bytes a mask's row
WIDTH_MOST = ROW * 8
HEIGHT_MOST = 11        # (LBL_H_MOST)
MASK = ROW * HEIGHT_MOST
SIZE = 8 + MASK         # (LBL_SIZE: the header and the ink's mask)
CLICK = SLOTS * SIZE    # (LBL_CLICK, after the slots: a bit for each slot whose label is a thing's name, to be clicked)
SCREEN_W, SCREEN_H, TOP = 320, 200, 40  # (LBL_TOP: a label that would start above it goes under the feet)
SHOW_FOR = 1.5          # seconds a label stays
NAME, NAME_FOR = -1, 1.0  # a usable thing's name (usable.py): its priority, the least; seconds it outlasts its last asking
HOVER, HOVER_FOR = -2, 1.0  # the chance to hit over the enemy under the pointer (hover.py): less; seconds it outlasts its last asking
COVER, COVER_FOR = -3, 1.0  # an empty label, for a click on what somebody stands in front of (covered.py): less still
CHARGE_FOR = 3.0        # ... a charge used ("Armor: 7 left"), which no "Miss" or spell's name replaces
UP = 34                 # its bottom row this far above the figure's feet: over a man's head
SPELL_INK = (255, 220, 90)
MISS_INK = (225, 225, 225)
CHARGE_INK = (150, 200, 255)  # (an effect's charge used: "Armor: 7 left")
DAMAGE_INK = (255, 96, 72)
HEAL_INK = (120, 230, 90)
RESULT_INK = (200, 170, 255)  # (what came of a spell: "Slow: saved", "Paralyzed")
# (each as Shattered Lands' palette shows it: Recompiled draws a passing label in this full color, so both games match)
FULL = {SPELL_INK: (255, 203, 81), MISS_INK: (215, 215, 227), CHARGE_INK: (158, 199, 255), DAMAGE_INK: (255, 85, 85),
        HEAL_INK: (85, 255, 85), RESULT_INK: (195, 195, 219)}
EDGE = (12, 8, 4)
MARK = 8 + ROW * (HEIGHT_MOST - 1) + 14  # a passing label's mark in its slot, for Recompiled: its kind, its tenths of a second
MARK_FULL = MARK - 2 * ROW  # ... its ink in full color, in the two rows above: red and green, then blue and a 1
STANDS = 8              # a standing label's ink in the ink mask's first row, which never has any: a 1, its full color, the palette's nearest
MARKED_MOST = (ROW - 2) * 8  # (its width at most: the mark is past it)
WORD, NUMBER, COUNT, NONE = 1, 2, 3, 255  # (its kinds; a COUNT takes the last one's place over its figure, NONE takes all of them off)
TAKEN = 0x80            # (in the tenths: Recompiled has it, and the slot is free)
TAKEN_WITHIN = 0.5      # seconds a marked label waits to be taken: past it, the program doesn't
NUMBER_LATE = 0.3       # ... a number starts after its blow there (NUMBER_AFTER_US)
MOVING_FOR = {"number": 1.2, "miss": 1.2, "word": 2.0, "charge": 3.0}  # seconds
WAIT_MOST = 1.0         # seconds a passing label waits for a free slot, at most
MISS = "Miss"
# (words shortened, in turn, until a spell's name fits WIDTH_MOST)
SHORTER = (("Conjure ", ""), ("Elemental", "Elem."), ("Protection", "Prot."), ("Prot'n", "Prot."),
           ("Blindness or Deafness", "Blind/Deaf"), ("Resistance", "Resist."), ("Invulnerability", "Invuln."),
           ("Normal ", ""), ("Paralysis", "Paral."), ("Lightning", "Lightn."))

Masks = Tuple[int, int, bytes, bytes]   # width, height, the ink's mask, the edge's


def ink(dac: bytes, colour, first: int) -> int:
    """COLOUR's nearest index in DAC from FIRST; healing's among its greens, if it has any (the sequel's nearest is grey)."""
    if colour == HEAL_INK:
        rgb = {n: combatlog.dac_rgb(dac, n) for n in range(first, combatlog.LAST + 1)}
        greens = [n for n, (r, g, b) in rgb.items() if g >= 96 and g > 1.5 * max(r, b)]
        if greens:
            return min(greens, key=lambda n: sum((v - w) ** 2 for v, w in zip(rgb[n], FULL[colour])))
    return combatlog.nearest(dac, colour, first)


def width(font, text: str) -> int:
    return sum(font.glyph(c)[0] for c in text) + 2


def fit(font, text: str, most: int = WIDTH_MOST) -> str:
    """TEXT, shortened if need be to fit MOST dots: words first, then letters off its end."""
    for old, new in SHORTER:
        if width(font, text) <= most:
            break
        text = text.replace(old, new)
    while width(font, text) > most and len(text) > 1:
        text = text[:-2].rstrip() + "."
    return text


def about(font, name: str, what: str) -> str:
    """"Slow: saved": NAME shortened as need be, and never WHAT came of it."""
    what = f": {what}"
    return fit(font, name, MARKED_MOST - (width(font, what) - 2)) + what


def masks(font, text: str) -> Masks:
    """TEXT in FONT's ink, a pixel's border round it, a dark edge on the border next to the ink."""
    text = fit(font, text)
    w, h = width(font, text), min(font.height + 2, HEIGHT_MOST)
    ink = [[False] * w for _ in range(h)]
    x = 1
    for c in text:
        gw, data = font.glyph(c)
        for gy in range(min(font.height, h - 2)):
            for gx in range(gw):
                if data[gy * gw + gx] == combatlog.FONT_INK:
                    ink[gy + 1][x + gx] = True
        x += gw
    edge = [[not ink[y][x] and any(ink[y + dy][x + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1)
                                   if 0 <= y + dy < h and 0 <= x + dx < w)
             for x in range(w)] for y in range(h)]
    return w, h, _bits(ink), _bits(edge)


def box(font, text: str) -> Tuple[int, int]:
    """The width and height of TEXT's label."""
    return width(font, fit(font, text)), min(font.height + 2, HEIGHT_MOST)


def place(feet: Tuple[int, int], size: Tuple[int, int], up: int) -> Optional[Tuple[int, int]]:
    """The top left on the screen of a label of SIZE, UP rows over FEET (on the screen), as DSCLOG places it
    (LABEL_WHERE); None: not shown."""
    (fx, fy), (w, h) = feet, size
    y = fy - up - h
    if y < TOP:
        y = fy + 2
        if y < 0:
            return None
    return min(max(fx - w // 2, 0), SCREEN_W - w), min(y, SCREEN_H - h)


def _bits(rows: List[List[bool]]) -> bytes:
    out = bytearray(MASK)
    for y, row in enumerate(rows):
        for x, on in enumerate(row):
            if on:
                out[y * ROW + x // 8] |= 1 << (x % 8)
    return bytes(out)


def slot_bytes(number: int, thing: int, m: Masks, ink: int, edge: int, up: int = UP) -> bytes:
    w, h, ink_mask, _ = m  # (the edge's mask is the helper's to work out: LP_VROW)
    return struct.pack("<BBBBBBH", number, w, h, up, ink, edge, thing) + ink_mask


class Labels:
    ink_first = combatlog.FIRST  # (the first colour a label's inks may take: the sequel's combatlog.SEQUEL_FIRST)

    def __init__(self):
        self.on = True
        self.font = None
        self._number = 0
        # (until, thing, text, priority)
        self._slots: List[Optional[Tuple[float, int, str, int]]] = [None] * SLOTS
        self._clicks = 0  # LBL_CLICK as last written
        self._ups = {}  # {slot: how far over its thing's feet its name is}
        self._stale = False  # a label was taken off or changed since took_off() was last asked
        self._swept = False  # the slots another Loader left filled have been emptied (tick)
        self.recompiled = False  # the program is Dark Sun Recompiled: passing labels are marked for it
        self.moves: Optional[bool] = None  # ... and takes them (None: none sent yet)
        self._marked: Dict[int, float] = {}  # {slot: when it was written} for the marked ones not yet taken
        self._waiting: List[tuple] = []  # (since, thing, text, colour, kind, seconds, priority) for want of a slot
        self._over: Dict[int, float] = {}  # {thing: until when its taken ones show}

    def attached(self) -> None:
        """A game newly attached: none of its slots is this Loader's yet."""
        self._slots = [None] * SLOTS
        self._swept = False
        self._clicks = 0
        self._ups = {}
        self.moves = None
        self._marked, self._waiting, self._over = {}, [], {}

    def took_off(self) -> bool:
        """Whether a label has been taken off, moved or reworded since the last asking. DSCLOG has
        the game draw the label's old place again, but in a still scene (a fight, nobody moving)
        that showed for one frame and the label was back on the screen until something else drew
        the view (seen with "Miss" and the pointer's chance alike, 2026-11-18), so the dice log
        then has the whole view drawn again (shadows.redraw)."""
        stale, self._stale = self._stale, False
        return stale

    def _clickable(self, guest, tsr_hdr: int, n: int, on: bool) -> None:
        """Slot N's bit of LBL_CLICK: its label is a name a click acts on."""
        clicks = self._clicks | 1 << n if on else self._clicks & ~(1 << n)
        if clicks != self._clicks:
            guest.write(slots_at(guest, tsr_hdr) + CLICK, bytes([clicks]))
            self._clicks = clicks

    def _clear(self, guest, tsr_hdr: int, n: int) -> None:
        self._clickable(guest, tsr_hdr, n, False)
        guest.write(slots_at(guest, tsr_hdr) + n * SIZE, b"\0")
        self._slots[n] = None
        self._marked.pop(n, None)
        self._stale = True

    def clear(self, guest, tsr_hdr: Optional[int]) -> None:
        """All of them taken off, before a window that they would show through."""
        for n, s in enumerate(self._slots):
            if s is not None and tsr_hdr is not None:
                self._clear(guest, tsr_hdr, n)
        self._waiting.clear()
        if self._over and tsr_hdr is not None:  # (those Recompiled keeps)
            self._over.clear()
            self._put(guest, tsr_hdr, 0, 0, "", None, 0.0, 0, UP, (1, HEIGHT_MOST), (NONE, 0.1))

    def show(self, guest, tsr_hdr: Optional[int], thing: Optional[int], text: str, colour, now: float,
             priority: int = 0, number: bool = False) -> None:
        """TEXT over map thing THING (a combatant) for SHOW_FOR seconds (CHARGE_FOR with PRIORITY 1),
        in COLOUR (0-255 a channel). A label of lower priority than one showing over the same figure,
        or than both shown when no slot is free, is left out. NUMBER: hit points. Where Recompiled takes
        them, each has its place and time there, whatever else shows (MOVING_FOR)."""
        if not self.on or self.font is None or tsr_hdr is None or thing is None or thing < 0 or not text:
            return
        seconds = MOVING_FOR["charge" if priority else "number" if number else "miss" if text == MISS else "word"]
        mark = (NUMBER if number else COUNT if priority else WORD, seconds) if self.recompiled else None
        if self.recompiled and self.moves is not False:
            self._waiting.append((now, thing, text, colour, mark[0], seconds, priority))
            self._pump(guest, tsr_hdr, now)
            return
        hold = CHARGE_FOR if priority else SHOW_FOR
        same = next((n for n, s in enumerate(self._slots) if s and s[1] == thing), None)
        if same is not None and self._slots[same][2] == text:
            self._slots[same] = (now + hold, thing, text, priority)  # (shown already: kept longer)
            return
        if same is not None and self._slots[same][3] > priority:
            return  # (a charge used still showing over this figure)
        free = next((n for n, s in enumerate(self._slots) if s is None), None)
        if same is None and free is None:
            n = min(range(SLOTS), key=lambda k: (self._slots[k][3], self._slots[k][0]))
            if self._slots[n][3] > priority:
                return
        n = same if same is not None else free if free is not None else n
        self._put(guest, tsr_hdr, n, thing, text, colour, now + hold, priority, UP, mark=mark)
        if mark:
            self._marked[n] = now

    def _pump(self, guest, tsr_hdr: int, now: float) -> None:
        """Recompiled's: the slots of the marked labels it has taken freed, and those waiting put in the free ones
        (or a name's, the pointer's chance's or an empty one's). One not taken stands as in DOSBox."""
        for n, since in list(self._marked.items()):
            if guest.read(slots_at(guest, tsr_hdr) + n * SIZE + MARK + 1, 1)[0] & TAKEN:
                self.moves = True
                self._clear(guest, tsr_hdr, n)
            elif now - since > TAKEN_WITHIN:
                del self._marked[n]
                self.moves = False
        if self.moves is False:
            self._waiting.clear()
        self._waiting = [w for w in self._waiting if now - w[0] <= WAIT_MOST]
        while self._waiting:
            n = min(range(SLOTS), key=lambda k: self._slots[k][3] if self._slots[k] else COVER - 1)
            if self._slots[n] is not None and self._slots[n][3] >= 0:
                return
            _, thing, text, colour, kind, seconds, priority = self._waiting.pop(0)
            self._put(guest, tsr_hdr, n, thing, text, colour, now + (CHARGE_FOR if priority else SHOW_FOR), priority, UP,
                      mark=(kind, seconds))
            self._marked[n] = now
            self._over[thing] = max(self._over.get(thing, 0.0), now + seconds + (NUMBER_LATE if kind == NUMBER else 0.0))

    def _put(self, guest, tsr_hdr: int, n: int, thing: int, text: str, colour, until: float, priority: int,
             up: int, blank: Optional[Tuple[int, int]] = None, mark: Optional[Tuple[int, float]] = None) -> None:
        """Slot N written: its number 0 first, the new one last. BLANK: nothing in it, this wide and high.
        MARK: Recompiled's, (kind, seconds)."""
        self._number = self._number % 255 + 1
        at = slots_at(guest, tsr_hdr) + n * SIZE
        self._stale = self._stale or self._slots[n] is not None
        self._marked.pop(n, None)
        self._clickable(guest, tsr_hdr, n, False)
        guest.write(at, b"\0")
        if blank is not None:
            data = slot_bytes(self._number, thing, blank + (bytes(MASK), bytes(MASK)), 0, 0, up)
        else:
            dac = _dac(guest, tsr_hdr)
            data = slot_bytes(self._number, thing, masks(self.font, fit(self.font, text, MARKED_MOST) if mark else text),
                              ink(dac, colour, self.ink_first),
                              combatlog.nearest(dac, EDGE, self.ink_first), up)
        if mark is not None:
            data = data[:MARK] + bytes((mark[0], round(mark[1] * 10))) + data[MARK + 2:]
            if colour is not None:
                r, g, b = FULL.get(colour, colour)
                for at_mask, pair in ((MARK_FULL, (r, g)), (MARK_FULL + ROW, (b, 1))):
                    data = data[:at_mask] + bytes(pair) + data[at_mask + 2:]
        elif blank is None and data[2] == HEIGHT_MOST and combatlog.takes_colors(guest):
            stands = bytes((1, *colour, *combatlog.dac_rgb(dac, data[4])))
            data = data[:STANDS] + stands + data[STANDS + len(stands):]
        guest.write(at + 1, data[1:])
        guest.write(at, data[:1])
        self._slots[n] = (until, thing, text, priority)
        self._ups[n] = up
        self._clickable(guest, tsr_hdr, n, priority in (NAME, COVER))

    def named(self) -> Dict[int, int]:
        """{thing: how far over its feet} for each name up (names())."""
        return {s[1]: self._ups[n] for n, s in enumerate(self._slots) if s is not None and s[3] == NAME}

    def names(self, guest, tsr_hdr: Optional[int], wanted, now: float) -> None:
        """The standing names of things that can be used (usable.py): WANTED, (thing, text, colour,
        how far above its feet) each, the first the most wanted, kept up while asked for (NAME_FOR
        seconds past the last asking) and taken off when no longer among them. They are the least of
        the labels (priority NAME): one takes a free slot only, never another label's nor another
        name's (but for an empty one's: covers), and gives its own up to any "Miss", spell's name or charge. Shown whether or not
        the floating names are switched on (ON is theirs)."""
        if tsr_hdr is None:
            return
        keep = {(thing, text) for thing, text, _, _ in wanted}
        for n, s in enumerate(self._slots):
            if s is not None and (s[3] == NAME and (s[1], s[2]) not in keep or s[3] == COVER and wanted):
                self._clear(guest, tsr_hdr, n)
        if self.font is None:
            return
        for thing, text, colour, up in wanted:
            same = next((n for n, s in enumerate(self._slots) if s and s[1] == thing), None)
            if same is not None:
                if self._slots[same][3] == NAME and self._ups[same] != up:  # (moved clear of another's)
                    self._put(guest, tsr_hdr, same, thing, text, colour, now + NAME_FOR, NAME, up)
                elif self._slots[same][3] == NAME:
                    self._slots[same] = (now + NAME_FOR, thing, text, NAME)
                continue  # (or another label over it: left)
            free = next((n for n, s in enumerate(self._slots) if s is None), None)
            if free is not None and text:
                self._put(guest, tsr_hdr, free, thing, text, colour, now + NAME_FOR, NAME, up)

    def hover(self, guest, tsr_hdr: Optional[int], thing: Optional[int], text: str, colour, now: float,
              up: int = UP) -> None:
        """The chance to hit over the enemy under the pointer (hover.py): TEXT over map thing THING
        while asked for (HOVER_FOR seconds past the last asking), one label at most; THING None
        takes it off. It is the least of the labels (priority HOVER): it takes a free slot only
        and waits while anything else shows over its figure, and show() gives its slot to a
        "Miss", a spell's name or a charge over that figure, or to any of them when no slot is
        free. The same text asked for again only keeps it up (nothing written: no flicker). Shown
        whether or not the floating names are switched on."""
        if tsr_hdr is None:
            return
        mine = next((n for n, s in enumerate(self._slots) if s is not None and s[3] == HOVER), None)
        other = thing is not None and (any(s is not None and s[1] == thing and s[3] != HOVER for s in self._slots)
                                           or now < self._over.get(thing, 0.0))
        if thing is None or not text or self.font is None or other:
            if mine is not None:
                self._clear(guest, tsr_hdr, mine)
            return
        if mine is not None and self._slots[mine][1:3] == (thing, text):
            self._slots[mine] = (now + HOVER_FOR, thing, text, HOVER)
            return
        n = mine if mine is not None else next((k for k, s in enumerate(self._slots) if s is None), None)
        if n is not None:
            self._put(guest, tsr_hdr, n, thing, text, colour, now + HOVER_FOR, HOVER, up)

    def covers(self, guest, tsr_hdr: int, wanted, now: float) -> None:
        """The empty labels (covered.py): WANTED, a covered.Cover each, kept up while asked for (COVER_FOR seconds past
        the last asking) and taken off when no longer among them. One takes a free slot only, and gives it up to any
        "Miss", spell's name or charge; one is also left out while another label is over its thing."""
        def key(c) -> str:
            return "%d %d %d" % c[1:]
        keep = {(c.thing, key(c)) for c in wanted}
        for n, s in enumerate(self._slots):
            if s is not None and s[3] == COVER and (s[1], s[2]) not in keep:
                self._clear(guest, tsr_hdr, n)
        for c in wanted:
            until = now + COVER_FOR
            same = next((n for n, s in enumerate(self._slots) if s and s[1] == c.thing), None)
            if same is not None:
                if self._slots[same][3] == COVER:
                    self._slots[same] = (until, c.thing, key(c), COVER)
                continue
            free = next((n for n, s in enumerate(self._slots) if s is None), None)
            if free is not None:
                self._put(guest, tsr_hdr, free, c.thing, key(c), None, until, COVER, c.up, (c.width, c.height))

    def tick(self, guest, tsr_hdr: Optional[int], now: float) -> None:
        """Labels whose time is up taken off (all of them but usable things' names and the
        pointer's chance to hit, switched off)."""
        if tsr_hdr is None:
            return
        if not self._swept:
            # (a Loader stopped with a label up left it in its slot for good: the pointer's chance
            # stands as long as the pointer rests, so a restarted dice log met one, 2026-11-18)
            self._swept = True
            if guest.read(slots_at(guest, tsr_hdr) + CLICK, 1)[0] != self._clicks:
                guest.write(slots_at(guest, tsr_hdr) + CLICK, bytes([self._clicks]))
            for n, s in enumerate(self._slots):
                if s is None and guest.read(slots_at(guest, tsr_hdr) + n * SIZE, 1)[0]:
                    self._clear(guest, tsr_hdr, n)
        if self.recompiled:
            self._over = {thing: until for thing, until in self._over.items() if now < until}
            if not self.on:
                self._waiting.clear()
            self._pump(guest, tsr_hdr, now)
        for n, s in enumerate(self._slots):
            if s is not None and (now >= s[0] or (not self.on and s[3] >= 0)):
                self._clear(guest, tsr_hdr, n)


def slots_at(guest, tsr_hdr: int) -> int:
    """Where DSCLOG's LBL_SLOTS are (a linear address): in its tail, TSR_TAIL_SEG:TSR_LABELS."""
    seg, _, off = struct.unpack("<HHH", guest.read(tsr_hdr + TSR_TAIL_SEG, 6))
    return seg * 16 + off


def _dac(guest, tsr_hdr: int) -> bytes:
    return combatlog.tsr_dac(guest, tsr_hdr)
