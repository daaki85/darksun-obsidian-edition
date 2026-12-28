"""What the game shows as text: dialogue and message boxes.

DSCLOG copies everything the game sends to its dialogue window, and every
message box, into a text buffer (see dos/dsclog.asm). A dialogue arrives in
pieces: the speaker's portrait, then the text a phrase at a time (names are
separate pieces), then "END" when the window's text is complete and "CLOSE"
when the window closes. Replies to choose from arrive one by one, the first
being the list's title ("Answer Yes or No"), then the window is told to show
them.
"""

import re
import struct
from dataclasses import dataclass, field
from typing import Callable, List, NamedTuple, Optional, Tuple

KIND_REPLY, KIND_PORTRAIT, KIND_TEXT, KIND_SHOW_REPLIES, KIND_CLEAR = 0, 1, 2, 3, 4  # the dialogue window's
KIND_MESSAGE = 16  # a message box
RECORD_MARK = 0xFE
HEADER = 10  # mark, kind, dword, word, length
LONGEST = 400  # the most text a helper puts in one record (dsclog.asm, dsclog2.asm)
# Wake of the Ravager's marks, sent like text and never shown: BOOK before a letter's or a book's words asks for the
# parchment, MAP and a number for a drawn map
WRITING, MAP_MARK = "BOOK", re.compile(r"MAP \d+")
BUTTONS = {"END", "CLOSE", "MORE"}  # the window's buttons, sent like text
IDLE_SECONDS = 1.5  # a dialogue without END is shown after this long

# DSCLOG header offsets (TSR_TBUF_SEG: the text buffer's segment, DSCLOG's far block; 0 in a DSCLOG
# from before it, whose buffer was in its own segment)
TSR_TPOS, TSR_TBUF_OFF, TSR_TSIZE, TSR_HDR_OFF, TSR_TBUF_SEG = 126, 128, 130, 20, 138


class TextRecord(NamedTuple):
    kind: int
    pointer: int  # the far pointer the game passed (for text: where it was)
    value: int  # the word the game passed (for a portrait: its number)
    text: str


def writing(text: str) -> Optional[str]:
    """A letter's or a book's words, from a TEXT that starts with the game's mark for one; None for any other."""
    return text[len(WRITING):].lstrip() if text.startswith(WRITING) else None


def shown(text: str) -> str:
    """TEXT as the player reads it, without the mark."""
    page = writing(text)
    return text if page is None else page


def parse_records(data: bytes, cut: bool = False) -> List[TextRecord]:
    """Records from a stretch of the text buffer that starts at a record; with CUT (an overrun: the
    stretch may start inside one), an FE whose length no helper writes is no record's mark, and the
    search goes on to the first real one (#1130)."""
    out = []
    i = 0
    while i + HEADER <= len(data):
        if data[i] != RECORD_MARK:
            i += 1  # not expected: skip to the next record
            continue
        kind = data[i + 1]
        pointer, value, length = struct.unpack_from("<IHH", data, i + 2)
        if cut and not out and length > LONGEST:
            i += 1
            continue
        text = data[i + HEADER:i + HEADER + length]
        if len(text) < length:
            break
        out.append(TextRecord(kind, pointer, value, text.decode("cp437", "replace")))
        i += HEADER + length
    return out


class TextBuffer:
    """Reads new records from DSCLOG's text buffer."""

    def __init__(self, read: Callable[[int, int], bytes], hdr: int):
        self.read = read
        self.hdr = hdr
        head = read(hdr, 140)
        self.size = struct.unpack_from("<H", head, TSR_TSIZE)[0]
        self.pos = struct.unpack_from("<H", head, TSR_TPOS)[0]
        self.missed = 0

    def _buffer(self) -> int:
        """Where the text buffer is: in the far block (TSR_TBUF_SEG), else in DSCLOG's segment."""
        head = self.read(self.hdr, 140)
        seg, = struct.unpack_from("<H", head, TSR_TBUF_SEG)
        off, = struct.unpack_from("<H", head, TSR_TBUF_OFF)
        if seg:
            return seg * 16 + off
        return self.hdr - struct.unpack_from("<H", head, TSR_HDR_OFF)[0] + off

    def poll(self) -> List[TextRecord]:
        pos = struct.unpack("<H", self.read(self.hdr + TSR_TPOS, 2))[0]
        new = (pos - self.pos) & 0xFFFF
        if not new:
            return []
        cut = new > self.size
        if cut:  # more than the buffer holds came in: keep what's left
            self.missed += new - self.size
            new = self.size
        start = (pos - new) % self.size
        ring = self.read(self._buffer(), self.size)
        data = ring[start:start + new] + (ring[:start + new - self.size] if start + new > self.size else b"")
        self.pos = pos
        return parse_records(data, cut)


@dataclass
class DialogueEntry:
    portrait: Optional[int]
    text: str = ""
    replies: List[str] = field(default_factory=list)
    title: str = ""  # of the replies, e.g. "Answer Yes or No"
    chosen: str = ""  # the reply the player picked (an entry of its own, after the replies)


class Dialogue:
    """Puts the pieces of the dialogue window back together."""

    def __init__(self):
        self.portrait: Optional[int] = None
        self.before: Optional[Tuple[Optional[int], int]] = None  # the waiting words' face and count, another face up since
        self.pieces: List[str] = []
        self.replies: List[str] = []
        self.last_at = 0.0

    def add(self, rec: TextRecord, now: float) -> List[DialogueEntry]:
        out: List[DialogueEntry] = []
        self.last_at = now
        if rec.kind == KIND_PORTRAIT:
            # Words without their END are shown under the face put up next: about thirty speeches of the two games'
            # scripts name the speaker after the words ("But, Romila....", Matthias to the Lord Warrior, played
            # 2026-12-27). What goes on in a new line parts them (add's text): they were the face's before. The
            # emblem, 0, is a new talk's start.
            if rec.value == 0 or self.replies:
                out += self.flush()
            elif self.pieces and self.before is None:
                self.before = (self.portrait, len(self.pieces))
            self.portrait = rec.value
        elif rec.kind == KIND_REPLY:
            self.replies.append(rec.text)
        elif rec.kind == KIND_SHOW_REPLIES:
            out += self.flush()
        elif rec.kind == KIND_TEXT:
            if rec.text in BUTTONS:
                out += self.flush()
            elif not MAP_MARK.fullmatch(rec.text):
                if self.before is not None and rec.text.strip():
                    face, (self.portrait, words) = self.portrait, self.before
                    if "".join(self.pieces[words:] + [rec.text]).startswith("\n"):
                        out += self.flush()
                    self.portrait, self.before = face, None
                if self.replies or rec.text == WRITING:  # after a list of replies, or a page of writing: a new message
                    out += self.flush()
                self.pieces.append(rec.text)
        return out

    def flush(self) -> List[DialogueEntry]:
        text = "".join(self.pieces).strip()
        title, replies = (self.replies[0], self.replies[1:]) if self.replies else ("", [])
        entry = DialogueEntry(self.portrait, text, replies, title) if text or self.replies else None
        self.pieces, self.replies, self.before = [], [], None
        return [entry] if entry else []

    def idle(self, now: float) -> List[DialogueEntry]:
        """What's waiting, if nothing has come for a while."""
        if (self.pieces or self.replies) and now - self.last_at >= IDLE_SECONDS:
            return self.flush()
        return []
