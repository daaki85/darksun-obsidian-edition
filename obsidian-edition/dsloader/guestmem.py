"""Locating and reading the emulated PC's RAM inside a DOSBox process.

DOSBox keeps guest RAM in one contiguous host allocation. Guest addresses used
throughout this tool are *linear* addresses inside that block: under DOS/4GW
(which Dark Sun uses) the game's flat 32-bit pointers are these same numbers,
as long as paging is off (the default).

To find the block we look for two things DOSBox always sets up:
  * the BIOS date string "01/01/92" at guest address 0xFFFF5
  * the real-mode interrupt vector table at guest address 0, most of whose
    entries point into the BIOS segment 0xF000
"""

import os
import re
from collections import deque
from typing import Deque, List, Optional

from . import values
from .process import ProcessError, ProcessMemory

BIOS_DATE_ADDR = 0xFFFF5
BIOS_DATE = b"01/01/92"
# Dark Sun Recompiled (the game translated to a native program) keeps the same
# memory and leaves its name at F000:FFC0; DSCLOG's ring sits over the date there.
RECOMPILED_ADDR = 0xFFFC0
RECOMPILED_MARK = b"DARKSUN-RECOMPILED"
_OVERLAP = max(len(BIOS_DATE), len(RECOMPILED_MARK))  # (a mark across two chunks found in the first)
MIN_GUEST_SIZE = 0x100000  # 1 MB: the date string alone lives just below this
_CHUNK = 4 * 1024 * 1024


def recompiled(guest) -> bool:
    """Whether the GUEST's program is Dark Sun Recompiled, not DOSBox."""
    return guest.read(RECOMPILED_ADDR, len(RECOMPILED_MARK)) == RECOMPILED_MARK


REFUSED_KEPT = 200  # (the refused writes noted: the newest, for a crash report's last 50)


class GuestMemoryError(Exception):
    pass


class WriteRefused(GuestMemoryError):
    """A write the guard refused (GuestMemory.guarded), noted in `refused`: raised, so that a
    change of two writes or more isn't left half made; the dice log's steps drop it whole (_step)."""


LOW_MEMORY = 0x600  # the interrupt vectors, the BIOS's data and DOS's own: never the Loader's to write


class GuestMemory:
    def __init__(self, proc: ProcessMemory, base: int, size: int):
        self.proc = proc
        self.base = base  # host address of guest address 0
        self.size = size
        # ranges no write of the Loader's may touch: {name: (start, end)}; the game's data
        # segment's first bytes are added once it is known (GameData). A write there could only
        # come from a pointer read while the game has it empty (0:offset): refused and noted
        self.guarded = {"low memory": (0, LOW_MEMORY)}
        self.refused: Deque[str] = deque(maxlen=REFUSED_KEPT)
        self.refused_total = 0  # (how many ever: the dice log tells those past the ones it has told)
        # the gate a write to the game's item lists goes through (itemgate.py; GameData sets it)
        self.item_gate = None
        self.writes = 0  # (every write counted: a copy of memory read before one is known stale, ring.Items)

    def read(self, addr: int, size: int) -> bytes:
        """Read guest memory, clipped to the guest RAM bounds."""
        start = max(addr, 0)
        end = min(addr + size, self.size)
        if end <= start:
            return b""
        return self.proc.read(self.base + start, end - start)

    def write(self, addr: int, data: bytes) -> None:
        if addr < 0 or addr + len(data) > self.size:
            raise GuestMemoryError(f"Write at guest {addr:#x} is outside guest RAM")
        for name, (start, end) in self.guarded.items():
            if addr < end and addr + len(data) > start:
                self.refused.append(f"{len(data)} bytes at {addr:#x} ({name}), from {_caller()}")
                self.refused_total += 1
                raise WriteRefused(f"write at guest {addr:#x} refused ({name})")
        if self.item_gate is not None and self.item_gate.covers(addr, len(data)):
            self.item_gate.open()  # (ItemsBusy: the game is changing them; nothing written)
        self.writes += 1  # (before the write: one that fails part-way leaves a copy stale all the same)
        self.proc.write(self.base + addr, data)

    def snapshot(self) -> bytes:
        return self.read(0, self.size)

    def value(self, addr: int, vtype: str, length: int = 16):
        return values.decode(self.read(addr, values.type_size(vtype, length)), 0, vtype, length)

    def find(self, pattern: bytes, ignore_case: bool = False, data: Optional[bytes] = None) -> List[int]:
        """Every guest address where `pattern` occurs; IGNORE_CASE: any case in the game's own letters
        (CP437's: É and é too, not only ASCII's, #759), each byte for one so an address stays the bytes'."""
        if not pattern:  # (an empty pattern is at every address: no match, #765)
            return []
        data = self.snapshot() if data is None else data
        if ignore_case:
            pattern, data = pattern.translate(CP437_FOLD), data.translate(CP437_FOLD)
        found, at = [], data.find(pattern)
        while at >= 0:  # (from each match's next byte: overlapping matches count too, ABA twice in ABABA, #768)
            found.append(at)
            at = data.find(pattern, at + 1)
        return found


def text_bytes(text: str) -> bytes:
    """TEXT in the game's letters (CP437) to search for; ValueError naming a letter CP437 has no code for: it
    can't be in the game's memory, and "?" in its place found every question mark there (#771)."""
    try:
        return text.encode("cp437")
    except UnicodeEncodeError as e:
        raise ValueError(f"{text[e.start]!r} isn't one of the game's letters (code page 437)") from None


def _cp437_fold() -> bytes:
    """A byte translation table: each CP437 letter to its small letter where CP437 has one, a byte for a byte."""
    table = bytearray(range(256))
    for byte in range(256):
        small = bytes([byte]).decode("cp437").lower()
        try:
            folded = small.encode("cp437")
        except UnicodeEncodeError:
            continue
        if len(folded) == 1:
            table[byte] = folded[0]
    return bytes(table)


CP437_FOLD = _cp437_fold()


def _caller() -> str:
    """Where in the Loader the write came from: its last few calls outside this file."""
    import traceback
    frames = [f for f in traceback.extract_stack()[:-2] if os.path.basename(f.filename) != "guestmem.py"]
    return " < ".join(f"{os.path.basename(f.filename)}:{f.lineno} {f.name}" for f in reversed(frames[-4:]))


def _looks_like_ivt(ivt: bytes) -> bool:
    if len(ivt) < 128:
        return False
    segments = [int.from_bytes(ivt[i * 4 + 2:i * 4 + 4], "little") for i in range(32)]
    return segments.count(0xF000) >= 8


def locate(proc: ProcessMemory, base: Optional[int] = None) -> GuestMemory:
    """Find guest RAM in a DOSBox process. `base` skips the search (host address)."""
    regions = sorted(proc.regions())
    if base is not None:
        for region in regions:
            if region.start <= base < region.end:
                return GuestMemory(proc, base, region.end - base)
        raise GuestMemoryError(f"Host address {base:#x} is not in a readable region")

    for region in regions:
        if region.size < MIN_GUEST_SIZE:
            continue
        for offset in range(0, region.size, _CHUNK):
            start = region.start + offset
            try:
                chunk = proc.read(start, min(_CHUNK + _OVERLAP, region.end - start))
            except ProcessError:
                continue
            for mark, at in ((BIOS_DATE, BIOS_DATE_ADDR), (RECOMPILED_MARK, RECOMPILED_ADDR)):
                for m in re.finditer(re.escape(mark), chunk):
                    candidate = start + m.start() - at
                    if candidate < region.start:
                        continue
                    try:
                        ivt = proc.read(candidate, 128)
                    except ProcessError:
                        continue
                    if _looks_like_ivt(ivt):
                        return GuestMemory(proc, candidate, region.end - candidate)
    raise GuestMemoryError(
        "Could not find DOSBox guest RAM (no BIOS signature found). "
        "Is this DOSBox (or Dark Sun Recompiled), and has it finished starting?")


class undone_on_error:
    """Within it, the guest's writes noted with the bytes they replaced; one that fails (refused by the
    guard, or the game busy with its items) has those written before it put back, last first, and the
    error goes on: a move from one list to another is never left half made, an item in no list or in
    two (#905: lifted from a pocket, the thief's backpack write refused, the bag gone and the retry paid
    in coins), a birthday never counted with no one older (#909). A write whose old bytes can't all be
    read is not made (and is an error); one that fails in the process's write is put back too, as it
    may have got part way (#1068). A put-back that fails as well is left as far as it got."""

    def __init__(self, guest):
        self.guest, self.done = guest, []

    def __enter__(self):
        guest, done = self.guest, self.done
        self._write = write = guest.write
        self._own = "write" in vars(guest)  # (a write set on the guest itself, a test's: put back after)

        def noted(addr: int, data: bytes) -> None:
            was = guest.read(addr, len(data))
            if len(was) != len(data):  # (a short read: no backup to put back, so nothing written, #1068)
                raise ProcessError(f"read at guest {addr:#x} gave {len(was)} of {len(data)} bytes")
            try:
                write(addr, data)
            except ProcessError:  # (it may have got part way: put back whole, #1068)
                done.append((addr, was))
                raise
            done.append((addr, was))  # (a refusal, before writing, changed nothing: not noted)

        guest.write = noted
        return self

    def __exit__(self, kind, error, trace):
        if self._own:
            self.guest.write = self._write
        else:
            del self.guest.write  # (the class's write again)
        if error is not None:
            for addr, was in reversed(self.done):
                try:
                    self._write(addr, was)
                except Exception:  # noqa: BLE001 (the refusal itself goes on)
                    break
        return False
