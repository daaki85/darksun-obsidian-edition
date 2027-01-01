"""The combat log's panel in the game (DSCLOG's PANEL), drawn and kept up by the Loader.

The Loader draws the panel, a picture of PANEL_W x PANEL_H palette indices (render), and puts it (planar)
in the memory DSCLOG keeps for it (TSR_PANEL_SEG, TSR_PANEL_OFF: its far block); DSCLOG puts the picture over the map,
bottom right, from the game's main loop and after each rectangle of the view the game draws again
(the map is drawn straight into the screen on show, a rectangle at a time). The Loader turns it on
in a fight (TSR_PANEL_ON) and off after, when DSCLOG has the view drawn again without it.

The picture is in the area's own colours: the game's stone (palette.py) matched to the nearest of
the area's palette (its file's, areapalette.py, or what DSCLOG last read off the screen), among the colours the
game doesn't animate, and drawn again when that palette changes or the log has new lines. Dark Sun
Recompiled shows it in full color, the same in both games: there the picture's numbers are COLORS_FILE's. The
frame is the stone of the game's status box, speckled; the well, where the log's lines go,
mottled like the game's dialogue window, in darker shades.

The lines are the dice log's own (DiceLog.lines), from the fight (Log): in detail all of them (an XP bonus without its reason), in
short a line for each attack, saving throw and spell's damage with its dice, at the least what came
of them. They are in a small font (smallfont: 8 pixels a line, 7 lines docked), the header and
buttons in the game's (art.Font), in the Loader's colours for their kind
(palette.LOG_COLOURS) with the names in the party's and the monsters' colours, a filled pip before
a party member's line and a hollow one before a monster's, long lines wrapped with a hanging
indent. Above them the round, who is acting and who is next. See the repository's
reports/archive/combat-log-design-handoff.md (outside the release).
"""

import os
import re
import struct
from collections import deque
from typing import Deque, Dict, List, NamedTuple, Optional, Sequence, Tuple, Union

from . import files, gff, journal, ledger, palette, prismatic, smallfont

TSR_HDR_OFF = 20  # DSCLOG's header: where it is in DSCLOG's segment
TSR_DAC = 238  # ... the offset of DAC in its far block, the palette as DSCLOG last read it (768 values, 0-63)
TSR_FAR_SEG = 142  # ... its far block's segment (FAR_SEG: FFFFh, the HMA, as DOSBox has it)
TSR_PANEL_ON, TSR_PANEL_SEG, TSR_PANEL_NEW = 326, 328, 330  # ... the panel shown; its picture; a new one
TSR_PANEL_OFF = 140  # the picture's offset in TSR_PANEL_SEG's segment (DSCLOG's far block)
PANEL_W, PANEL_H = 180, 78  # (DSCLOG's PANEL_W, PANEL_H)
PANEL_X0, PANEL_Y0 = 136, 120  # (DSCLOG's: where on the screen)
FIRST, LAST = 16, 223  # the palette's colours the game doesn't animate (DSCLOG's DARK_FIRST, DARK_LAST)
SEQUEL_FIRST = 32  # (the sequel cycles 1-31: ravlog.RED_FIRST; inks there shimmered fire's colours)
FONT_INK, FONT_SHADOW = 254, 20  # (art.FONT_INK, FONT_SHADOW: the font's pixels)

# the detail levels (the Options tab's combat_log_level)
MINIMAL, SHORT, DETAIL = "minimal", "short", "detail"
HISTORY = 200  # lines kept

RGB = Tuple[int, int, int]
# the picture's colours
COLOURS = {
    "outline": palette.SHADOW, "light": palette.EDGE_LIT, "stone": palette.BUTTON, "dark": palette.STONE,
    "grain_hi": "#8A8AA2", "grain_lo": "#5F5F78",  # the stone's speckles, as the status box's
    "handle": palette.EDGE_LIT,
    # the well: four shades of the deep blue-grey, mottled (palette.DEEP the most of it)
    "well0": "#262640", "well1": "#2C2C48", "well2": palette.DEEP, "well3": "#3A3A5A",
    "shadow": "#101018",  # the letters' shadow
    "text": palette.PALE, "monster": palette.MONSTER_COLOUR,
    **{f"log {k}": v for k, v in palette.LOG_COLOURS.items()},
    **{f"member{n}": c for n, c in enumerate(palette.PARTY_COLOURS)},
}
WELL = (4, 15, PANEL_W - 5, PANEL_H - 5)  # x0, y0, x1, y1 (inclusive), in the picture
GRAIN_HI_N, GRAIN_LO_N = 32, 32  # (of 256: the stone's pixels speckled lighter, darker)
LINES_FONT = smallfont.SmallFont()  # the lines' font (the header's and the buttons' are the game's)
LINE_H = LINES_FONT.height  # a line's height, its shadow in it
FILTER_H = 9  # the filters' row: its chips in the game's font
ROWS = 7  # lines in the well
TEXT_X = WELL[0] + 7  # where the lines start (after the pip)
INDENT = 8  # a wrapped line's rows after its first, and each level of a detail line
HEADER_X, HEADER_Y = 4, 2
TSR_MOUSE = 332  # DSCLOG's header: the pointer (x, y), the left button held after a press on the
#   panel, the presses on it counted and where the last was (x, y): six words, game pixels
TRACK = (WELL[2] - 6, WELL[1] + 1, WELL[2] - 1, WELL[3] - 1)  # the scrollbar: x0, y0, x1, y1
TRACK_H = TRACK[3] - TRACK[1] - 1  # (the handle's room, a pixel in from each end)
HANDLE_MIN = 8
WHEEL_ROWS = 3  # rows a notch of the mouse wheel scrolls
# Recompiled's word (its runtime/wide_view.h, a free one of the BIOS's; 0 in DOSBox): what the game's pointer is in
# the wide picture, where the panel is drawn at the corner and the hand may be on ground the game can't be given.
POINTER_PLACE = 0x4FC
OFF_LOG, STANDS_IN = 1, 2  # on the map, though the panel is there in the game's screen; standing in for the hand's point
TSR_PANEL_TOP = 344  # DSCLOG's header: the panel's top on the screen and its height (two words)
TSR_KEYS = 348  # ... L pressed on the map with the panel shown, counted


# Recompiled's word (its runtime/panel_colors.h; the DOSBox BIOS has other bytes there): COLORS_READ once it has read COLORS_FILE,
# then a byte of the Loader's: whether the panel's picture has the file's numbers (else the palette's).
COLORS_AT, COLORS_READ = 0xFFF08, b"LOG1"
COLORS_FILE, COLORS_MAGIC = "LOGCOLOR.DAT", b"LOGCOL1\0"
NUMBERS = {c: n for n, c in enumerate(dict.fromkeys(COLOURS.values()))}  # ({colour: its number in the file})
FULL_INKS = {name: NUMBERS[c] for name, c in COLOURS.items()}


def write_colors(folder: str) -> None:
    """COLORS_FILE in FOLDER, the game's drive D: red, green and blue for each of NUMBERS."""
    try:
        gff.write_atomic(os.path.join(folder, COLORS_FILE), COLORS_MAGIC + b"".join(bytes(palette.hex_rgb(c)) for c in NUMBERS))
    except OSError as e:  # (without it the log has the palette's colors, as in DOSBox)
        files.without(e)


def takes_colors(guest) -> bool:
    """Whether the program is a Dark Sun Recompiled that shows the log and the standing names in full color."""
    return guest.read(COLORS_AT, len(COLORS_READ)) == COLORS_READ


class Line(NamedTuple):
    kind: str  # palette.LOG_COLOURS's
    side: Optional[str]  # "party", "monster": whose line (its pip), or None
    text: str
    depth: int = 0  # a detail line's indent (the log's leading spaces, in twos)



def pointer_place(guest) -> int:
    """What the game's pointer is in Recompiled's wide picture: OFF_LOG and STANDS_IN, or 0."""
    return struct.unpack("<H", guest.read(POINTER_PLACE, 2))[0]


def far_block(guest, tsr_hdr: int) -> int:
    """Where DSCLOG's far block is (its FAR_SEG, the header's +142, as a linear address): its
    offsets from 10h on (DAC, RING_TAB, RED) are from here."""
    return struct.unpack("<H", guest.read(tsr_hdr + TSR_FAR_SEG, 2))[0] * 16


def tsr_dac(guest, tsr_hdr: int) -> bytes:
    """DSCLOG's DAC: the palette as it last read it (768 values, 0-63), in its far block."""
    off, = struct.unpack("<H", guest.read(tsr_hdr + TSR_DAC, 2))
    return guest.read(far_block(guest, tsr_hdr) + off, 768)

def line_kind(line: str) -> str:
    """A dice log line's kind, for its colour (as the Loader's log shows it): a weapon's or a
    spell's attack roll a hit or a miss ("-> HIT", "-> miss", a spell's "-> MISS: ..."), Turn
    Undead's a hit when it works (TURN_WORKS) and a miss when not (TURN_FAILS); HP back at a rest,
    Cell Adjustment's and a shadow's drain damage; a cast at a rest and the rest of the manual's
    monsters' and spells' lines other."""
    return ("round" if line.startswith(("Round ", "Initiative: ")) or ROUND_PASSED.match(line) else
            "turn" if line.endswith("'s turn") else
            "save" if "'s saving throw vs " in line or " magic resistance " in line else
            "hit" if "-> HIT" in line else
            "miss" if "-> miss" in line or "-> MISS" in line else
            "detail" if line.startswith("    ") else
            "other" if ledger.XP_ROW.match(line) else
            "damage" if line.startswith("  ") or " damage: " in line else
            "hit" if TURN_WORKS.match(line) else
            "miss" if TURN_FAILS.match(line) else
            "damage" if REST_HP.match(line) or HP_MANUAL.match(line) else "other")


# Turn Undead's lines (dicelog's _turn_manual, _turn_undead): what came of it
TURN_WORKS = re.compile(r".+? turns .+?: (?:.*-> (?:turned|destroyed)|destroyed(?: automatically|,)|turned: flees)")
TURN_FAILS = re.compile(r".+? (?:turns .+?: (?:.*-> not turned|no chance)|can't turn .+ again: )")
REST_HP = re.compile(r".+? rests 8 hours: .*now -?\d+/\d+ HP$")  # (natural healing at a rest: dicelog's _rest)
HP_MANUAL = re.compile(r"(?:Cell Adjustment: .+ healed \d+ HP|.+ drains \d+ STR from |Cloudkill: .+ dies )")


# The dice log's lines, as they are
ATTACK = re.compile(r"(?P<who>.+?) attacks (?P<target>.+?)(?: with .+?)?: d20 = (?P<d20>\d+)(?: \(natural \d+\))?, "
                    r"(?:needs (?P<need>-?\d+)\+|only a 20 hits|(?P<any>hits on anything but a 1))(?: \([^)]*\))?.*-> (?P<result>HIT|miss)(?: \((?P<why>[^()]+)\))?$")  # (why: what settled it whatever the roll)
# (the working opens with a bracket when the whole is multiplied: a backstab's, a helpless target's x2)
HIT_FOR = re.compile(r"(?P<who>.+?) hits (?P<target>.+?) for (?P<n>\d+): (?P<dice>\(*[0-9d+\-]+)")
SAVE = re.compile(r"(?P<who>.+?)'s saving throw vs (?P<what>.+?): d20 = (?P<d20>\d+)"
                  r"(?: \(natural \d+\))?(?:,? [^>]*? = (?P<total>-?\d+))?"  # (its modifiers, then the total)
                  r"(?:, needs (?P<need>-?\d+))?(?: \([^)]*\))? -> (?P<result>\w+)")
RESIST = re.compile(r"(?P<who>.+?) magic resistance (?P<pct>\d+)% vs (?P<what>.+?): d100 = (?P<roll>\d+) -> "
                    r"(?P<result>.+)")
DAMAGE_ROLL = re.compile(r"(?P<what>.+?) damage: (?P<dice>\S+) = (?:\[[^\]]*\][^=]*= )?(?P<total>\d+)")
PERCENT = re.compile(r"(?P<what>.+?): (?:d100|(?<=uses Night Vision: )d20) = (?P<roll>\d+), needs (?P<need>-?\d+) or less.*-> (?P<result>.+)")
ROUND = re.compile(r"Round (?P<n>\d+)")
ROUND_PASSED = re.compile(r"(?P<rounds>Rounds? \d+(?:-\d+)?) (?:go|goes) by at once: (?P<reason>.+)")
# a spell's attack roll (dicelog's _spell_to_hit: SPELL_HIT's missile and hostile touch spells)
SPELL_ATTACK = re.compile(r"(?P<who>.+?)'s (?P<spell>.+?) at (?P<target>.+?): (?:touch )?attack d20 = (?P<d20>\d+)"
                          r"(?: \(natural \d+\))?, (?:needs (?P<need>-?\d+)\+|only a 20 hits|"
                          r"(?P<any>hits on anything but a 1))(?: \(\d+%\))?.* -> (?P<result>HIT|MISS)(?::.*)?$")
TAKES = re.compile(r"(?P<who>.+?) takes (?P<n>\d+) from (?P<what>.+?)(?P<rest>(?: \(.*?\))?(?:,.*)?)$")
NOT_THE_FIGHT = ("Message: ", "Dice: ", "Look: ", "Chosen with Tab", "(")
A_ROLL = re.compile(r"\bd\d+ = |\b\d+d\d+\b")  # (a line with a die cast in it)
BIRTHDAY = re.compile(r"\d+ \w+ is .+'s birthday: ")  # (aging.birthdays: kept out of a fight too, with no roll)
FESTIVAL = re.compile(r"Today is .+, the (?:\w+ day of the festival|first day of the Year of .+|middle of the Year of .+)\.$")  # (tyrcalendar.festival_line: kept too)
HOURS = re.compile(r"The party (?:traveled|waited|rested) \d+ (?:minute|hour|day)s?\b.*\.$")  # (camp.py: kept too)
RAISED = re.compile(r".+ is (?:raised with 1 less CON\b.*|gone for good)$")  # (deathrules.py: kept too)
SALE = re.compile(r".+ (?:sells|buys) .+ for [\d,]+ ceramic pieces?\b")  # (itemwatch.py, sell.py, purchases.py: kept too)
KEPT = (BIRTHDAY, FESTIVAL, HOURS, RAISED, SALE)
NOT_A_FIGHT_ROLL = ("Character creation",)  # (rolls out of the game: not the panel's)


def shorten(line: str, level: str) -> Optional[str]:
    """A dice log line as the panel shows it at a level (None: not at that level). In detail,
    the line itself; in short, what came of it first and its roll after ("Rampager hits Defiler
    (20 vs 16+)", the readable layout's grammar, its damage put in by Log.at: "for 11"), no
    working; at the least, only what came of it ("Rampager hits Defiler")."""
    text = line.strip()
    m = ledger.XP_ROW.match(line)
    if m:  # (one row a member, under a head that says XP: what earned the bonus is in the Loader's log, whose lines have the room)
        bonus = m.group("bonus") if level != MINIMAL else None
        said = (bonus or "").split(":")[0]  # (", Fighter" after it: the class that earned it, where another didn't)
        said = said if level == DETAIL else re.sub(r"( bonus),.*", r"\1", said)
        return f"{m.group('who')} {m.group('n')}" + (f" ({said})" if said else "")
    if level == DETAIL:
        return text
    if line.startswith("    ") or text.startswith("Initiative") or text.endswith(" is already dead -> unaffected"):
        return None  # (the last a save rolled for the dead: nothing came of it)
    spray = prismatic.short(text)
    if spray:
        return spray
    m = ROUND_PASSED.match(text)
    if m:
        return m.group("rounds").upper() + " SKIPPED"
    m = ROUND.match(text)
    if m:
        return f"ROUND {m.group('n')}"
    m = ATTACK.match(text)
    if m:
        need = m.group("need") or ("2" if m.group("any") else "20")
        verb = 'hits' if m.group('result') == 'HIT' else 'misses'
        target, how = m.group('target'), ""
        for mark, said in ((" BACKSTAB", "backstab"), (" from behind", "from behind"), (" unseen", "unseen")):
            if target.endswith(mark):
                target, how = target[:-len(mark)], f", {said}"
        if level == MINIMAL:
            return f"{m.group('who')} {verb} {target}"
        if m.group("why"):  # (a miss whatever the roll, a natural 20's too; or a helpless target's hit)
            return f"{m.group('who')} {verb} {target} ({m.group('why')}{how})"
        return f"{m.group('who')} {verb} {target} ({m.group('d20')} vs {need}+{how})"
    m = SPELL_ATTACK.match(text)
    if m:
        need = m.group("need") or ("2" if m.group("any") else "20")
        head = f"{m.group('who')}'s {m.group('spell')} {'hits' if m.group('result') == 'HIT' else 'misses'} " \
               f"{m.group('target')}"
        return head if level == MINIMAL else f"{head} ({m.group('d20')} vs {need}+)"
    m = HIT_FOR.match(text)
    if m:
        return f"for {m.group('n')}"
    m = SAVE.match(text)
    if m:
        saved = m.group("result") == "saved"
        what = ledger.save_source(m.group("what"))[0]  # (its caster and kind dropped; "Protection from Evil" kept)
        if level == MINIMAL:
            return f"{m.group('who')} {'saves' if saved else 'fails to save'} vs {what}"
        need = f", needed {m.group('need')}+" if m.group("need") else ""
        return f"{m.group('who')} {'saves' if saved else 'fails to save'} vs {what} " \
               f"(rolled {m.group('total') or m.group('d20')}{need})"
    m = RESIST.match(text)
    if m:
        resisted = m.group("result").startswith("resisted")
        if level == MINIMAL:
            return f"{m.group('who')} resists {m.group('what')}" if resisted else None
        return f"{m.group('who')} {'resists' if resisted else 'fails to resist'} {m.group('what')} " \
               f"(MR {m.group('pct')}%: {m.group('roll')})"
    m = PERCENT.match(text)  # (a thief's skills, a scroll learnt, Night Vision's d20)
    if m:
        result = m.group("result").split(":")[0]  # (what it means: the log has it)
        if level == MINIMAL:
            return f"{m.group('what')}: {result}"
        return f"{m.group('what')}: {result} (rolled {m.group('roll')}, needed {m.group('need')} or less)"
    m = DAMAGE_ROLL.match(text)
    if m:
        return None if level == MINIMAL else f"{m.group('what')} damage: {m.group('dice')} = {m.group('total')}"
    if level == MINIMAL and (text.endswith("'s turn") or " now " in text and text.endswith(")")):
        return None  # (who acts: the header says; HP left: the "takes" lines say)
    return text


class Log:
    """The fight's lines, kept for the panel at all three levels (so a change of level shows the
    fight so far)."""

    def __init__(self):
        self.lines: Deque[Tuple[str, str]] = deque(maxlen=HISTORY)  # (kind, the log's line)
        self.version = 0  # counts changes
        # (the lines HISTORY pushed out at the front, oldest first, and how many in all: the panel, scrolled
        # back, takes their rows off its place so the line it shows stays in view, #870)
        self.evicted: Deque[Tuple[str, str]] = deque(maxlen=HISTORY)
        self.dropped = 0
        self._keep = True  # (out of a fight: whether the last line not indented was kept, its lines under it with it)

    def clear(self) -> None:
        """No lines: another game is loaded."""
        if self.lines:
            self.lines.clear()
            self.version += 1
        self._keep = True

    def add(self, lines: Sequence[str], rolls_only: bool = False) -> None:
        """LINES into the log; ROLLS_ONLY (out of a fight), only those with a roll in them (a
        thief's skill, a save, a scroll learned), a birthday, a festival's day, what came
        of a Raise Dead, a sale, and the lines under them."""
        keep = self._keep  # (lines under a line in an earlier batch go with it)
        for line in lines:
            if not line.strip() or line.startswith(NOT_THE_FIGHT):
                continue
            if rolls_only:
                if not line.startswith(" "):
                    keep = bool(A_ROLL.search(line) or any(kept.match(line) for kept in KEPT)) and not line.startswith(NOT_A_FIGHT_ROLL)
                if not keep:
                    continue
            if len(self.lines) == self.lines.maxlen:
                self.evicted.append(self.lines[0])
                self.dropped += 1
            self.lines.append((line_kind(line), line))
            self.version += 1
        self._keep = keep if rolls_only else True

    def at(self, level: str, names: Dict[str, str], entries=None) -> List[Line]:
        """The lines at a level, `names` the colours' keys of the names to know (whose line it is); ENTRIES in
        place of the log's own (kind, line) pairs if given."""
        out: List[Line] = []
        for kind, line in (self.lines if entries is None else entries):
            text = shorten(line, level)
            if text is None:
                continue
            depth = (len(line) - len(line.lstrip(" "))) // 2 if level == DETAIL or ledger.XP_ROW.match(line) else 0
            hit = HIT_FOR.match(line.strip()) if level != DETAIL else None
            if hit and out and out[-1].kind == "hit" and out[-1].text.startswith(hit.group("who")):
                prev = out[-1].text  # an attack's damage on its line: "X hits Y for 11 (15 vs 4+)"
                at = prev.rfind(" (") if level != MINIMAL and prev.endswith(")") else len(prev)
                out[-1] = out[-1]._replace(text=f"{prev[:at]} {text}{prev[at:]}")
                continue
            if hit:
                text = f"{hit.group('who')} hits {hit.group('target')} {text}"
            takes = TAKES.match(line.strip()) if level != DETAIL and line.startswith("  ") else None
            if takes and out and out[-1].kind == "hit":
                # a spell's damage on its attack's line: "Lex's Acid Arrow hits Templar for 3 (12 vs 4+)"
                head = f"'s {takes.group('what')} hits {takes.group('who')}"
                prev = out[-1].text
                at = prev.rfind(" (") if level != MINIMAL and prev.endswith(")") else len(prev)
                if prev[:at].endswith(head):
                    out[-1] = out[-1]._replace(text=f"{prev[:at]} for {takes.group('n')}{prev[at:]}")
                    rest = takes.group("rest").lstrip(", ")
                    if rest and level != MINIMAL:  # (the HP it is left with, as a weapon's "now" line)
                        out.append(Line("damage", _side(takes.group("who"), names), f"{takes.group('who')} {rest}"))
                    continue
            if kind == "round":  # a rule, "ROUND 3", and in detail the order after it
                skipped = ROUND_PASSED.match(line)
                if skipped:
                    out.append(Line("round", None, skipped.group("rounds").upper() + " SKIPPED"))
                    if level == DETAIL:
                        out.append(Line("detail", None, skipped.group("reason"), 1))
                    continue
                m = ROUND.match(line)
                if m is None:
                    kind = "detail"
                else:
                    out.append(Line("round", None, f"ROUND {m.group('n')}", 0))
                    rest = line[m.end():].lstrip(": ") if level == DETAIL else ""
                    if rest:
                        out.append(Line("detail", None, rest, 1))
                    continue
            out.append(Line(kind, _side(text, names) if kind not in ("round", "detail") else None, text, depth))
        return out


def _side(text: str, names: Dict[str, str]) -> Optional[str]:
    """Whose line: the name it starts with."""
    for name in sorted(names, key=len, reverse=True):
        if text.startswith(name) and text[len(name):len(name) + 1] in ("", " ", "'"):
            return "monster" if names[name] == "monster" else "party"
    return None


def header(status: Optional[dict], chance: str = "") -> str:
    """The panel's top line from DiceLog.round_status: "Round 2: Gerakis, then Cermak, Cilla" (who
    is acting, then who is still to). CHANCE: what the one acting needs to hit the enemy chosen
    with Tab (hitchance.brief, "Needs 14+ (35%)"), the whole line while one is chosen: the header
    has no room for both (the round's line is back when the turn passes)."""
    if not status:
        return ""
    if chance and status.get("now"):
        return chance
    now = status["now"][0] if status.get("now") else ""
    nxt = ", ".join(name for name, _ in status.get("next", []))
    who = f"{now}, then {nxt}" if now and nxt else now or (f"then {nxt}" if nxt else "")
    top = f"Round {status['round']}" if status.get("round") else ""
    return f"{top}: {who}" if top and who else top or who


rgb = palette.hex_rgb
dac_rgb = palette.dac_rgb


def nearest(dac: bytes, colour: RGB, first: int = FIRST) -> int:
    """The palette index (FIRST to LAST) nearest to COLOUR (0-255 a channel) in DAC (0-63 a
    channel, as the VGA's); in the sequel FIRST is SEQUEL_FIRST (it cycles 16-31 too)."""
    def distance(index: int) -> int:
        return sum((v - w) ** 2 for v, w in zip(dac_rgb(dac, index), colour))
    return min(range(first, LAST + 1), key=distance)


def _speckle(x: int, y: int) -> int:
    """A pattern fixed by x and y, 0-255 (the stone's grain, the well's dither)."""
    v = (x * 29 + y * 71) & 0xFFFF
    v ^= v >> 4
    return (v * 0x6D) & 0xFF


def _lattice(i: int, j: int) -> int:
    v = (i * 113 + j * 197 + 0x55) & 0xFFFF
    v ^= v >> 5
    return ((v * 0x9D) & 0xFFFF) >> 3 & 0xFF


def _smooth(x: int, y: int, shift: int) -> int:
    """Value noise, cells of 1 << SHIFT pixels: 0-255."""
    size = 1 << shift
    i, j, fx, fy = x >> shift, y >> shift, x & (size - 1), y & (size - 1)
    top = _lattice(i, j) * (size - fx) + _lattice(i + 1, j) * fx
    bottom = _lattice(i, j + 1) * (size - fx) + _lattice(i + 1, j + 1) * fx
    return (top * (size - fy) + bottom * fy) >> (2 * shift)


def mottle(x: int, y: int) -> int:
    """The well's shade at x, y (0 darkest to 3): blotches of 4 and 8 pixels, their edges
    dithered, as the game's dialogue window's stone."""
    v = (_smooth(x, y, 3) * 2 + _smooth(x + 37, y + 11, 2)) // 3 + (_speckle(x, y) & 31) - 16
    return 0 if v < 92 else 1 if v < 118 else 2 if v < 160 else 3


# The well in the sequel: its palette has the panel's blue-greys (232-239) but not the well's own
# shades, which fell on its lighter #38384D and a purple, and the inks on it read at 4.6:1 at worst
# (Daaki's AODA check, 2026-12-08). Its darkest blue-grey (#1C1C28) and greys instead.
SEQUEL_WELL = {"well0": "#101018", "well1": "#1C1C28", "well2": "#1C1C28", "well3": "#222222"}
# The lines' inks, readable and told apart (WCAG AA, the AODA's standard): each the nearest (CIE
# Lab) of the palette's colours that is at least READABLE to 1 on every shade of the well and at
# least APART from every other kind's that the design keeps that far apart (the greys of the text,
# the details and the misses are near by design); the first kinds here choose first.
READABLE = 4.5
SEQUEL_READABLE = 5.0  # (the sequel's palette has few of the design's colours: a margin over AA's)
APART = 18.0
TEXT_INKS = ("text", "log round", "log detail", "monster", "member0", "member1", "member2", "member3",
             "log hit", "log damage", "log save", "log miss", "log turn", "log other")


contrast = palette.rgb_contrast
_apart = palette.lab_distance


def readable(dac: bytes, ink: Dict[str, int], first: int = FIRST, least: float = READABLE,
             only: Optional[Sequence[str]] = None) -> Dict[str, int]:
    """INK with each of TEXT_INKS (or of ONLY: the others kept as they are, and kept apart from) the
    nearest (Lab) of DAC's colours FIRST to LAST that reads on the well's shades (LEAST to 1) and is
    told apart from the kinds chosen before it (APART); one with none keeps its own. Kinds that are one
    colour by design (text, round) stay one."""
    ink = dict(ink)
    wells = [dac_rgb(dac, ink[k]) for k in ("well0", "well1", "well2", "well3")]
    reads = {i: min(contrast(dac_rgb(dac, i), w) for w in wells) >= least for i in range(first, LAST + 1)}
    chosen = {} if only is None else {n: ink[n] for n in TEXT_INKS if n not in only}
    for name in TEXT_INKS:
        if name in chosen:
            continue
        target = rgb(COLOURS[name])
        same = [k for k in chosen if rgb(COLOURS[k]) == target]
        if same:
            ink[name] = chosen[name] = chosen[same[0]]
            continue
        others = [dac_rgb(dac, i) for k, i in chosen.items() if _apart(rgb(COLOURS[k]), target) >= APART]

        def fits(i: int) -> bool:
            return reads[i] and all(_apart(dac_rgb(dac, i), o) >= APART for o in others)
        fitting = [i for i in range(first, LAST + 1) if fits(i)]
        if fitting:
            ink[name] = min(fitting, key=lambda i: _apart(dac_rgb(dac, i), target))
        chosen[name] = ink[name]
    return ink


def inks(dac: bytes, first: int = FIRST) -> Dict[str, int]:
    """Each of COLOURS as its nearest index in DAC, from FIRST (nearest). In the sequel (FIRST
    SEQUEL_FIRST) the well is SEQUEL_WELL's and the lines' inks are made readable (readable,
    SEQUEL_READABLE). In Shattered Lands a line keeps its nearest colour where that reads (READABLE)
    on the well's shades, and only one that falls short takes readable's: the area's palette is not
    always the design's (Legcrusher's red was #EB6D61, 3.7:1 on the well's #383855, 2026-12-08)."""
    if first != SEQUEL_FIRST:
        ink = {name: nearest(dac, rgb(c), first) for name, c in COLOURS.items()}
        wells = [dac_rgb(dac, ink[k]) for k in ("well0", "well1", "well2", "well3")]
        short = [n for n in TEXT_INKS if min(contrast(dac_rgb(dac, ink[n]), w) for w in wells) < READABLE]
        return readable(dac, ink, first, READABLE, only=short) if short else ink
    ink = {name: nearest(dac, rgb(c), first) for name, c in dict(COLOURS, **SEQUEL_WELL).items()}
    return readable(dac, ink, first, SEQUEL_READABLE)


class Geometry(NamedTuple):
    """A size of the panel: its height (its foot stays at PANEL_Y0 + PANEL_H), the rows of lines
    in its well (none: collapsed, the newest line in its header), and the filters' row."""
    height: int
    rows: int
    filters: bool = False
    width: int = PANEL_W
    x0: int = PANEL_X0
    foot: int = PANEL_Y0 + PANEL_H

    @property
    def top(self) -> int:
        return self.foot - self.height

    @property
    def well(self) -> Tuple[int, int, int, int]:
        return 4, 15, self.width - 5, self.height - 5

    @property
    def header_y(self) -> int:
        return HEADER_Y

    @property
    def plus_x0(self) -> int:
        return self.width - 5 - BUTTON_W

    @property
    def minus_x0(self) -> int:
        return self.plus_x0 - 1 - BUTTON_W

    @property
    def text_right(self) -> int:
        return self.well[2] - 9

    @property
    def track(self) -> Tuple[int, int, int, int]:
        x0, y0, x1, y1 = self.well
        return x1 - 6, y0 + 1, x1 - 1, y1 - 1

    @property
    def track_h(self) -> int:
        _, y0, _, y1 = self.track
        return y1 - y0 - 1

    @property
    def text_y(self) -> int:
        return self.well[1] + 2 + (FILTER_H if self.filters else 0)


COLLAPSED, DOCKED, EXPANDED = "collapsed", "docked", "expanded"
SIZES = {COLLAPSED: Geometry(15, 0), DOCKED: Geometry(PANEL_H, ROWS), EXPANDED: Geometry(130, 12, True)}
SIZE_ORDER = (COLLAPSED, DOCKED, EXPANDED)
LEVEL_ORDER = (MINIMAL, SHORT, DETAIL)
LEVEL_NAMES = {MINIMAL: "Least", SHORT: "Short", DETAIL: "Detail"}
FILTERS = (("all", "All"), ("party", "Party"), ("damage", "Damage"), ("saves", "Saves"))
BUTTON_W = 9  # the header's + and - buttons, at its right; the level chip before them
PLUS_X0 = PANEL_W - 5 - BUTTON_W
MINUS_X0 = PLUS_X0 - 1 - BUTTON_W
HEADER_Y0, HEADER_Y1 = 2, 11  # (the buttons' rows)


def planar(picture: bytes, width: int) -> bytes:
    """PICTURE (rows of WIDTH palette indices) as DSCLOG copies it to the screen (PANEL_BLIT): each
    row its four planes' bytes in turn (the 1st, 5th, 9th ... pixels, then the 2nd, 6th ...), so a
    plane's part of a row is a run of bytes, copied whole."""
    out = bytearray()
    for y in range(0, len(picture), width):
        row = picture[y:y + width]
        for plane in range(4):
            out += row[plane::4]
    return bytes(out)


def render(dac: bytes, ink: Optional[Dict[str, int]] = None, g: Geometry = SIZES[DOCKED]) -> bytes:
    """The panel's frame and well, PANEL_W x G.height palette indices row by row, in the colours
    of DAC (no lines)."""
    ink = ink or inks(dac)
    w, h = g.width, g.height
    rows: List[bytearray] = [bytearray(w) for _ in range(h)]

    def fill(x0: int, y0: int, x1: int, y1: int, colour: int) -> None:
        for y in range(y0, y1 + 1):
            rows[y][x0:x1 + 1] = bytes((colour,)) * (x1 - x0 + 1)

    shades = [ink["well0"], ink["well1"], ink["well2"], ink["well3"]]
    fill(0, 0, w - 1, h - 1, ink["outline"])
    for y in range(1, h - 1):  # the stone, speckled (as the screen's, wherever it is)
        for x in range(1, w - 1):
            n = _speckle(x + g.x0, y + g.top)
            rows[y][x] = ink["grain_hi"] if n < GRAIN_HI_N else ink["grain_lo"] if n < GRAIN_HI_N + GRAIN_LO_N \
                else ink["stone"]
    fill(1, 1, w - 2, 1, ink["light"])  # the bevel, lit from the upper left
    fill(1, 1, 1, h - 2, ink["light"])
    fill(2, h - 2, w - 2, h - 2, ink["dark"])
    fill(w - 2, 2, w - 2, h - 2, ink["dark"])
    if g.rows:
        fill(3, 12, w - 4, 12, ink["dark"])  # the header's groove
        fill(3, 13, w - 4, 13, ink["light"])
        x0, y0, x1, y1 = g.well
        for y in range(y0, y1 + 1):  # the well, mottled
            for x in range(x0, x1 + 1):
                rows[y][x] = shades[mottle(x, y)]
        t = g.track
        fill(t[0], t[1], t[2], t[3], ink["dark"])  # the scrollbar (its handle: draw)
    return b"".join(bytes(r) for r in rows)


Run = Tuple[str, str]  # (text, the colour's key)


def coloured(text: str, colour: str, names: Dict[str, str]) -> List[Run]:
    """TEXT in runs of colour: the names (longest first) in theirs, the rest in COLOUR."""
    keys = [colour] * len(text)
    taken = [False] * len(text)
    for name in sorted(names, key=len, reverse=True):
        for found in re.finditer(r"(?<!\w)" + re.escape(name) + r"(?!\w)", text):
            start, end = found.span()
            if any(taken[start:end]):
                continue
            for i in range(start, end):
                keys[i], taken[i] = names[name], True
    runs: List[Run] = []
    for ch, key in zip(text, keys):
        if runs and runs[-1][1] == key:
            runs[-1] = (runs[-1][0] + ch, key)
        else:
            runs.append((ch, key))
    return runs


def _width(font, text: str) -> int:
    return sum(font.glyph(ch)[0] for ch in text)


def fit(font, text: str, room: int) -> str:
    """TEXT, or as much of it as fits in ROOM pixels with "..." after, cut after a name."""
    if _width(font, text) <= room:
        return text
    while text and _width(font, text + "...") > room:
        cut = text.rfind(", ")
        text = text[:cut] if cut > 0 else text[:-1]
    return text + "..."


def wrap(font, runs: List[Run], first: int, rest: int) -> List[List[Run]]:
    """RUNS in rows of at most FIRST pixels, then REST, broken at spaces (a word wider than a
    row, where it must)."""
    chars = [(ch, key) for text, key in runs for ch in text]
    rows: List[List[Tuple[str, str]]] = []
    while chars:
        room = first if not rows else rest
        width, cut, space = 0, len(chars), None
        for i, (ch, _) in enumerate(chars):
            width += font.glyph(ch)[0]
            if width > room:
                cut = i
                break
            if ch == " ":
                space = i
        if cut < len(chars) and space is not None:
            cut = space + 1
        cut = max(cut, 1)
        rows.append(chars[:cut])
        chars = chars[cut:]
        while chars and chars[0][0] == " ":
            chars = chars[1:]
    out = []
    for row in rows:
        while row and row[-1][0] == " ":
            row = row[:-1]
        merged: List[Run] = []
        for ch, key in row:
            if merged and merged[-1][1] == key:
                merged[-1] = (merged[-1][0] + ch, key)
            else:
                merged.append((ch, key))
        out.append(merged)
    return out


_picture_w = PANEL_W  # the width of the picture being drawn (draw: its geometry's)


def _text(picture: bytearray, font, x: int, y: int, runs: List[Run], ink: Dict[str, int], right: int,
          shadow_key: str = "shadow") -> None:
    """RUNS into PICTURE (_PICTURE_W wide) at x, y, cut at x RIGHT, the letters' shadow in
    SHADOW_KEY's colour."""
    shadow = ink[shadow_key]
    for text, key in runs:
        colour = ink.get(key, ink["text"])
        for ch in text:
            width, data = font.glyph(ch)
            for gy in range(font.height):
                row = (y + gy) * _picture_w
                for gx in range(width):
                    if x + gx > right:
                        break
                    b = data[gy * width + gx]
                    if b == FONT_INK:
                        picture[row + x + gx] = colour
                    elif b == FONT_SHADOW:
                        picture[row + x + gx] = shadow
            x += width
            if x > right:
                return


def _pip(picture: bytearray, x: int, y: int, filled: bool, colour: int) -> None:
    """A 3 x 3 pip, hollow for a monster's line."""
    for dy in range(3):
        for dx in range(3):
            if filled or dx != 1 or dy != 1:
                picture[(y + dy) * _picture_w + x + dx] = colour


def rows_of(font, lines: List[Line], names: Dict[str, str],
            g: Geometry = SIZES[DOCKED]) -> List[Tuple[Optional[Line], int, List[Run]]]:
    """Every line's rows as the well (of G's width) shows them: (the line, on its first row, else
    None; the row's x; its runs)."""
    out: List[Tuple[Optional[Line], int, List[Run]]] = []
    width = g.text_right - TEXT_X
    for line in lines:
        indent = INDENT * line.depth
        if line.kind == "round":  # a rule across, the round in the middle
            out.append((line, TEXT_X, [(line.text, "log round")]))
            continue
        rows = wrap(LINES_FONT, coloured(line.text, f"log {line.kind}", names), width - indent, width - indent - INDENT)
        for n, row in enumerate(rows):
            out.append((line if n == 0 else None, TEXT_X + indent + (INDENT if n else 0), row))
    return out


def visible(first: Optional[int], g: Geometry = SIZES[DOCKED]) -> int:
    """Rows of lines the well shows: one fewer when scrolled back, for the "Latest" chip."""
    return g.rows if first is None else g.rows - 1


def scroll_to(first: Optional[int], total: int, g: Geometry = SIZES[DOCKED]) -> Optional[int]:
    """FIRST (the top row shown, None following the newest) kept within TOTAL rows: None once it
    shows the last of them."""
    if first is None:
        return None
    first = max(0, first)
    return None if first >= total - visible(first, g) else first


def top_row(first: Optional[int], total: int, g: Geometry = SIZES[DOCKED]) -> int:
    """The top row shown."""
    return max(0, total - g.rows) if first is None else first


def handle(first: Optional[int], total: int, g: Geometry = SIZES[DOCKED]) -> Tuple[int, int]:
    """The scrollbar's handle: its top (in the panel) and height."""
    if total <= g.rows:
        return g.track[1] + 1, g.track_h
    height = min(g.track_h, max(HANDLE_MIN, g.track_h * visible(first, g) // total))
    room = total - visible(first, g)
    return g.track[1] + 1 + (g.track_h - height) * min(top_row(first, total, g), room) // room, height


def chip_rect(g: Geometry = SIZES[DOCKED]) -> Tuple[int, int, int, int]:
    """The "Latest" chip, at the well's foot when scrolled back: x0, y0, x1, y1 in the panel."""
    y = g.text_y + (g.rows - 1) * LINE_H
    return g.well[0] + 1, y - 1, g.track[0] - 2, y + LINE_H - 1


def level_rect(font, g: Geometry = SIZES[DOCKED]) -> Tuple[int, int, int, int]:
    """The header's level chip, before the - and + buttons."""
    width = max(_width(font, name) for name in LEVEL_NAMES.values()) + 6 if font is not None else 34
    return g.minus_x0 - 2 - width, HEADER_Y0, g.minus_x0 - 2, HEADER_Y1


def key_rect(font, g: Geometry = SIZES[DOCKED]) -> Tuple[int, int, int, int]:
    """The header's L (the key that folds the panel away and back; a click does the same), before
    the level chip."""
    x1 = level_rect(font, g)[0] - 2
    return x1 - BUTTON_W, HEADER_Y0, x1, HEADER_Y1


ARENA_REGIONS = (0x29, 0x2A)  # the slave pens and the arena: where the count of arena fights is read
ARENA_REGION = 0x2A  # the arena: where the header says it (anywhere else out of a fight, the game's time)


def clock_line(seconds: int, sequel: bool = False) -> str:
    """The header out of a fight, but in the arena: the game's day on the Merchants' Calendar and time of day,
    "16 Fortuary, 14:20", as the light shows it (journal.time_of: the journal and the save names say it the same way)."""
    return journal.time_of(seconds, sequel)  # (SEQUEL: Wake of the Ravager's calendar day)


def arena_line(count: Optional[int]) -> str:
    """The header between fights in the arena: the party's arena fights, as the
    game counts them (one a trip into the arena, however many waves; game.ARENA_FIGHTS)."""
    return "Arena fights: ?" if count is None else f"Arena fights: {count}"


def filter_rects(font, g: Geometry) -> List[Tuple[str, Tuple[int, int, int, int]]]:
    """The filters' chips along the top of the well (expanded): (the filter, its x0, y0, x1, y1)."""
    if not g.filters or font is None:
        return []
    out, x = [], g.well[0] + 2
    y = g.well[1] + 1
    for key, label in FILTERS:
        x1 = x + _width(font, label) + 5
        out.append((key, (x, y, x1, y + FILTER_H - 1)))
        x = x1 + 3
    return out


def filtered(lines: List[Line], filt: str) -> List[Line]:
    """The lines a filter keeps: a party member's, the hits and damage (and deaths), the saving
    throws and magic resistance; the rounds' rules with them."""
    if filt == "party":
        return [ln for ln in lines if ln.side == "party" or ln.kind == "round" or ledger.XP_HEAD.match(ln.text)]
    if filt == "damage":
        return [ln for ln in lines if ln.kind in ("hit", "damage", "round") or ln.text.endswith((" is killed", " is dying", " has died"))]
    if filt == "saves":
        return [ln for ln in lines if ln.kind in ("save", "round")]
    return lines


def _box(picture: bytearray, rect: Tuple[int, int, int, int], ink: Dict[str, int], fill: str) -> None:
    x0, y0, x1, y1 = rect
    for cy in range(y0, y1 + 1):
        for cx in range(x0, x1 + 1):
            edge = cy in (y0, y1) or cx in (x0, x1)
            picture[cy * _picture_w + cx] = ink["outline"] if edge else ink[fill]


def _button(picture: bytearray, font, rect, label: str, ink: Dict[str, int], on: bool = False) -> None:
    """A chip or button: stone (light when ON), its label in the middle."""
    _box(picture, rect, ink, "light" if on else "stone")
    x0, y0, x1, _ = rect
    _text(picture, font, (x0 + x1 + 1 - _width(font, label)) // 2, y0 + 1,
          [(label, "outline" if on else "text")], ink, x1 - 1, "light" if on else "shadow")


def draw(background: bytes, font, ink: Dict[str, int], top: str, lines: List[Line], names: Dict[str, str],
         first_row: Optional[int] = None, new: int = 0, g: Geometry = SIZES[DOCKED], level: Optional[str] = None,
         filt: str = "all") -> bytes:
    """The panel with its lines: the header TOP, and the well's rows from FIRST_ROW (None: the
    last ones; else with a chip to go back to them, saying how many rows came since, NEW). With
    LEVEL, the header's level chip and size buttons; G its size (collapsed: TOP is the newest
    line); FILT the filter chosen, when it has the filters' row."""
    global _picture_w
    _picture_w = w = g.width
    picture = bytearray(background)
    rows = rows_of(font, lines, names, g) if font is not None and g.rows else []
    if g.rows:
        hy, hh = handle(first_row, len(rows), g)
        x0, x1 = g.track[0] + 1, g.track[2] - 1
        for y in range(hy, hy + hh):
            picture[y * w + x0:y * w + x1 + 1] = bytes((ink["handle"],)) * (x1 - x0 + 1)
    if font is None:
        return bytes(picture)
    room = (key_rect(font, g)[0] if level else w - 4) - 2
    chip = f"Latest: {new} new" if new else "Latest"
    start = top_row(first_row, len(rows), g)
    shown = [(row, g.text_y + i * LINE_H, g.track[0] - 3) for i, row in enumerate(rows[start:start + visible(first_row, g)])]
    _text(picture, font, HEADER_X, g.header_y, coloured(fit(font, top, room - HEADER_X), "log round", names),
          ink, room)
    if level:
        _button(picture, font, key_rect(font, g), "L", ink)
        _button(picture, font, level_rect(font, g), LEVEL_NAMES.get(level, level), ink)
        if g != SIZES[COLLAPSED]:
            _button(picture, font, (g.minus_x0, HEADER_Y0, g.minus_x0 + BUTTON_W - 1, HEADER_Y1), "-", ink)
        if g != SIZES[EXPANDED]:
            _button(picture, font, (g.plus_x0, HEADER_Y0, g.plus_x0 + BUTTON_W - 1, HEADER_Y1), "+", ink)
    for key, rect in filter_rects(font, g):
        _button(picture, font, rect, dict(FILTERS)[key], ink, on=key == filt)
    for (line, x, runs), y, right in shown:
        if line is not None and line.kind == "round":
            label = _width(LINES_FONT, line.text)
            mid = (TEXT_X + right) // 2
            for rx in list(range(TEXT_X, mid - label // 2 - 3)) + list(range(mid + label // 2 + 3, right)):
                picture[(y + 3) * w + rx] = ink["log round"]
            _text(picture, LINES_FONT, mid - label // 2, y, runs, ink, right)
        else:
            if line is not None and line.side is not None:
                _pip(picture, g.well[0] + 2, y + 2, line.side == "party",
                     ink["member0"] if line.side == "party" else ink["monster"])
            _text(picture, LINES_FONT, x, y, runs, ink, right)
    if first_row is not None and g.rows:  # the chip: "Latest" and the rows since
        _button(picture, LINES_FONT, chip_rect(g), chip, ink)
    return bytes(picture)


class Panel:
    ink_first = FIRST  # (the first colour its inks may take: the sequel's SEQUEL_FIRST)

    def __init__(self):
        self._on: Optional[bool] = None
        self._palettes: Union[int, bytes] = 0  # (the palette its colours are for: update's SOURCE)
        self._ink: Optional[Dict[str, int]] = None
        self._full = False  # its numbers are COLORS_FILE's
        self._backgrounds: Dict[str, bytes] = {}  # each size's frame, in the palette last read
        self._shown: Optional[tuple] = None  # what's in the picture now
        self.log = Log()
        self.font = None  # art.Font: no font, no lines
        self.level = SHORT
        self.size = DOCKED
        self.filter = "all"
        self.first: Optional[int] = None  # the top row shown when scrolled back (None: the newest)
        self._back_rows = 0  # ... the rows there were then (the chip's "new")
        self._rows = 0  # the rows at the last drawing
        self._dropped = 0  # the log's lines pushed out by HISTORY, as at the last drawing
        self.date_end = 0
        self.calendar_requested = False
        self._date_held = False
        self._hits: Optional[int] = None  # DSCLOG's count of presses on the panel, as last seen
        self._keys: Optional[int] = None  # ... and of L
        self._grab: Optional[int] = None  # dragging the handle: the press's distance below its top
        self.pointer = (-1, -1)  # where the game's pointer is (DSCLOG's), on the screen
        self.open = True  # the panel over the map shown, at first (L hides and shows it, in fights and out)

    def reattached(self) -> None:
        """A new DSCLOG (the game started again in the same DOSBox): what was last written to the old one and its
        counts as last seen forgotten, so the new one is drawn and shown, and its presses and L counted from its
        own start (a count from the old one read as L, hiding the panel). The lines, the level, the size, the
        filter and whether it is open stay the player's."""
        self._on, self._palettes, self._ink, self._backgrounds, self._shown = None, 0, None, {}, None
        self._full = False
        self.date_end = 0
        self.calendar_requested = False
        self._date_held = False
        self._hits = self._keys = self._grab = None
        self.first, self._back_rows, self._rows = None, 0, 0

    @property
    def g(self) -> Geometry:
        return SIZES[self.size]

    @property
    def shown(self) -> bool:
        return bool(self._on)

    def over(self) -> bool:
        """The game's pointer is over the panel."""
        x, y = self.pointer
        return 0 <= x - PANEL_X0 < PANEL_W and 0 <= y - self.g.top < self.g.height

    def _scroll(self, first: Optional[int]) -> None:
        if first is not None and self.first is None:
            self._back_rows = self._rows
        self.first = scroll_to(first, self._rows, self.g)

    def resize(self, size: str) -> None:
        if size != self.size:
            self.size = size
            if size != EXPANDED:
                self.filter = "all"
            self.first, self._grab = None, None

    def _evicted_rows(self, lines: List[Line], names: Dict[str, str], g: Geometry) -> int:
        """The rows, as the well shows them, of the log's lines HISTORY pushed out since the last drawing (LINES the
        lines shown now): the first line in view, as the rows are counted from the front, moves up by these."""
        n, self._dropped = self.log.dropped - self._dropped, self.log.dropped
        if n <= 0 or self.font is None:
            return 0
        gone = list(self.log.evicted)[-n:]
        before = filtered(self.log.at(self.level, names, gone + list(self.log.lines)), self.filter)
        return max(0, len(rows_of(self.font, before, names, g)) - len(rows_of(self.font, lines, names, g)))

    def wheel(self, notches: int) -> None:
        """The mouse wheel turned over the panel: NOTCHES up (back) or, below 0, down."""
        if notches and self.g.rows:
            self._scroll(top_row(self.first, self._rows, self.g) - notches * WHEEL_ROWS)

    def _key_l(self) -> None:
        """L (or a click on the header's L) with the panel shown: hidden (L shows it again)."""
        self.open = False

    def keys(self, gd, tsr_hdr: int) -> int:
        """L pressed since the last look (DSCLOG's count, TSR_KEYS): on the panel, or out of a fight
        with the panel off (to open it)."""
        keys, = struct.unpack("<H", gd.guest.read(tsr_hdr + TSR_KEYS, 2))
        if self._keys is None:
            self._keys = keys
        new = (keys - self._keys) & 0xFFFF
        self._keys = keys
        return new

    def mouse(self, gd, tsr_hdr: int) -> None:
        """The left button on the panel (DSCLOG's TSR_MOUSE): on the scrollbar's handle, dragging
        it; on the bar above or below it, a page back or on; on the "Latest" chip, the newest; on
        the header's level chip, the next level; on + or -, a size bigger or smaller; on a filter,
        that filter. L
        (TSR_KEYS), or a click on the header's L, hides the panel."""
        mx, my, held, hits, hx, hy = struct.unpack("<hhHHhh", gd.guest.read(tsr_hdr + TSR_MOUSE, 12))
        self.pointer = (-1, -1) if pointer_place(gd.guest) & OFF_LOG else (mx, my)  # (the map under it is not the log's)
        if self.keys(gd, tsr_hdr):
            self._key_l()
        if self._hits is None:
            self._hits = hits
        g = self.g
        # The DOS helper must see the release before Tk takes focus, or it
        # keeps panel_held set and eats the first click after Done.
        if self._date_held and not held:
            self._date_held = False
            self.calendar_requested = bool(self.date_end)
        if hits != self._hits:  # a press
            self._hits = hits
            self._grab = None
            px, py = hx - g.x0, hy - g.top
            if HEADER_Y0 <= py <= HEADER_Y1 and HEADER_X <= px < self.date_end:
                self._date_held = bool(held)
                self.calendar_requested = not held
                return
            filters = filter_rects(self.font, g)
            if HEADER_Y0 <= py <= HEADER_Y1 and px >= g.minus_x0:  # - and +
                order = SIZE_ORDER.index(self.size)
                self.resize(SIZE_ORDER[max(0, order - 1)] if px < g.plus_x0 else SIZE_ORDER[min(2, order + 1)])
                return
            kx0, ky0, kx1, ky1 = key_rect(self.font, g)
            if ky0 <= py <= ky1 and kx0 <= px <= kx1:
                self._key_l()
                return
            lx0, ly0, lx1, ly1 = level_rect(self.font, g)
            if ly0 <= py <= ly1 and lx0 <= px <= lx1:
                self.level = LEVEL_ORDER[(LEVEL_ORDER.index(self.level) + 1) % len(LEVEL_ORDER)] \
                    if self.level in LEVEL_ORDER else SHORT
                self.first = None
                return
            for key, (fx0, fy0, fx1, fy1) in filters:
                if fx0 <= px <= fx1 and fy0 <= py <= fy1:
                    self.filter, self.first = key, None
                    return
            if not g.rows:
                return
            top, height = handle(self.first, self._rows, g)
            x0, y0, x1, y1 = chip_rect(g)
            t = g.track
            if self.first is not None and x0 <= px <= x1 and y0 <= py <= y1:
                self.first = None
            elif t[0] - 1 <= px <= t[2] + 1 and t[1] <= py <= t[3]:
                shown = top_row(self.first, self._rows, g)
                if top <= py < top + height:
                    self._grab = py - top
                elif py < top:
                    self._scroll(shown - (g.rows - 1))
                else:
                    self._scroll(shown + g.rows - 1)
        if not held:
            self._grab = None
        elif self._grab is not None and self._rows > g.rows:
            _, height = handle(0, self._rows, g)  # (the height while scrolled back)
            room = g.track_h - height
            if room > 0:
                pos = my - g.top - self._grab - (g.track[1] + 1)
                self._scroll(round(max(0, min(room, pos)) * (self._rows - visible(0, g)) / room))

    def stale(self, area: Optional[bytes]) -> bool:
        """The picture DSCLOG has is in the last area's colours, AREA the palette of the one the party is on its way
        into."""
        return bool(area and self._palettes and area != self._palettes)

    def update(self, gd, tsr_hdr: int, on: bool, palettes: int, top: str = "",
               names: Optional[Dict[str, str]] = None, arena_count: Optional[int] = None,
               in_arena: bool = False, dated: bool = False, area: Optional[bytes] = None) -> None:
        """ON: the panel shown (once it is drawn in a palette DSCLOG has read: PALETTES counts the
        reads), with the header TOP and the log's lines, NAMES their colours' keys. IN_ARENA (between
        fights in the arena): the header the count of arena fights instead,
        ARENA_COUNT (None: not known yet, '?'), while the panel has a header of its own (not
        collapsed). AREA: the area's own palette (areapalette.py), used before DSCLOG has read it off the screen:
        the picture is drawn in a new one while the panel is hidden too (stale), since DSCLOG puts the one it has
        back on the new area's first view if it never got to take the panel off."""
        guest = gd.guest
        seg, = struct.unpack("<H", guest.read(tsr_hdr + TSR_PANEL_SEG, 2))
        if not seg:  # (no memory for it: no panel)
            on = False
        names = names or {}
        source = area or palettes  # (the palette itself, else how many DSCLOG has read)
        stale = self.stale(area)
        full = takes_colors(guest) if on or stale else self._full
        if (on or stale) and source and (source != self._palettes or full != self._full):
            self._dac = area or tsr_dac(guest, tsr_hdr)
            if full:
                guest.write(COLORS_AT + len(COLORS_READ), b"\1")
            self._ink = FULL_INKS if full else inks(self._dac, self.ink_first)
            self._full = full
            self._backgrounds = {}
            self._palettes = source
            self._shown = None
        if not on:
            self._shown = None
            self.date_end = 0
            self._date_held = False
            self.first, self._grab = None, None  # (the next fight: its newest lines)
        if (on or stale) and self._ink is not None:
            arena = in_arena and self.size != COLLAPSED
            if arena:
                top = arena_line(arena_count)
            now = (self._palettes, top, self.log.version, self.level, tuple(sorted(names.items())), self.first,
                   self.size, self.filter, arena, dated)
            if now != self._shown:
                g, size = self.g, now[6]
                if size not in self._backgrounds:
                    self._backgrounds[size] = render(self._dac, self._ink, g)
                lines = filtered(self.log.at(self.level, names), self.filter)
                if g.rows:
                    gone = self._evicted_rows(lines, names, g)
                    if gone and self.first is not None:  # (the same line kept in view, the new rows still counted)
                        self.first = max(0, self.first - gone)
                        self._back_rows = max(0, self._back_rows - gone)
                    self._rows = len(rows_of(self.font, lines, names, g)) if self.font is not None else 0
                    self.first = scroll_to(self.first, self._rows, g)
                elif not arena:  # collapsed: the newest line in the header
                    top = lines[-1].text if lines else top
                # Only the date actually painted, never a fight, arena count or newest line.
                self.date_end = 0
                if dated and self.font and not arena and (g.rows or not lines):
                    date = top.partition(",")[0]
                    self.date_end = min(HEADER_X + _width(self.font, date), key_rect(self.font, g)[0] - 2)
                picture = draw(self._backgrounds[size], self.font, self._ink, top, lines, names, self.first,
                               max(0, self._rows - self._back_rows), g, self.level, self.filter)
                off, = struct.unpack("<H", guest.read(tsr_hdr + TSR_PANEL_OFF, 2))
                guest.write(seg * 16 + off, planar(picture, g.width))
                guest.write(tsr_hdr + TSR_PANEL_TOP, struct.pack("<HH", g.top, g.height))
                guest.write(tsr_hdr + TSR_PANEL_NEW, struct.pack("<H", 1))
                self._shown = now[:5] + (self.first,) + now[6:]
        want = on and bool(self._palettes)
        if want != self._on:
            guest.write(tsr_hdr + TSR_PANEL_ON, struct.pack("<H", int(want)))
            self._on = want
