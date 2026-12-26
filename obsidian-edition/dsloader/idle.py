"""Figures that move while they stand, in Dark Sun Recompiled (held: in DOSBox they stand still, as in the games).

A figure's animation is a script (SCMD): 36 slots, each naming the 8-byte step its sequence starts at. A standing figure
is held on one step with flag 2, which also clears the "animating" bit of its map thing. The games' own sleepers loop
(flag 1, back to a step), but a loop keeps that bit set, and a blow waits for the attacker's script to end: a looping
stance would stop the fight for good.

So both programs' step routine is written shorter in its own place (playtest/idle/stepper.asm), with room for one thing
more: a figure at rest on a step with flag 8, a bit neither game uses, goes on to the next step once its wait is over.
Such a step is an end step too, so the bit stays clear and every wait in the game sees a figure at rest. It moves only
in view or nearly (no picture is loaded for a figure nobody sees) and not with the animations turned off (the A key).

FIGURES names what moves, and how. The stance slots go to the loops, added past the script's own steps; the held step
at the end of a blow becomes a jump there, and a walk's last stride a short rest before it (a foe's walk ends on that
stride, not on the stance). The steps' own numbers stay, so a saved game's fit either script.

A game saved here can go on in DOSBox. A step past a script's end is no trouble there: both programs take the script's
first for it, and it is only asked for once the figure is told to move. A frame past a picture's end is drawn as nobody,
so the Loader puts such a figure on its feet (Waker.settle). Those frames can't be there as the standing one's place in
the picture again: a fight in Shattered Lands stopped the game on places that don't rise."""

import struct
import time
from functools import partial
from typing import Callable, Dict, List, NamedTuple, Optional, Sequence, Tuple, Union

from . import art, gff, idlepeople, idlerounds
from .idlerounds import Loop, Rounds

SKIP = "idle"  # (the switch: in a set of what is left out, or Shattered Lands' dictionary of what is on)
SLOTS, STEP = 36, 8
JUMP, END, MIRROR, FIGHTING, FOOT, IDLE = 0x01, 0x02, 0x04, 0x20, 0x40, 0x08
AWAY, EAST, TOWARD, WEST = 0, 8, 16, 24  # the four stances' slots
FALLEN = 32  # (this slot and those past it aren't stances)
SETTLE = 12  # 96ths of a second on a walk's last stride before the stance
Point = Tuple[int, int]
Rows = List[List[Optional[int]]]
Loops = Dict[int, Union[Loop, Rounds]]  # (a stance's slot: what is played there)

# (file offset, the games' bytes, ours: made by playtest/idle/build.py from stepper.asm)
SL_STEPPER = (
    (0x25723, "807c1463761d8a4414b4006bc00a660fbfc0668b541c6603d0663b16d611761de91b028a4414b400660fbfc0668b541c6603d0663b16d6117603e90102",
     "660fb644143c637604666bc00a6603441c663b06d6110f872402eb218b44032b460605e0003d0003770c8b44052b46080590003de801c3909090909090"),
    (0x2576F, "e9ef01",
     "e9b600"),
    (0x257EF, "8a4c178ac1b400c1e0038b5c156bdb098b9755648b9f536403d88956fa895ef88ac1b4008b5c156bdb093b8757647c178b5e0e6bdb03b872398ec0268a87360cb0008024feb1008ac1b400c1e0038b5c156bdb098b9755648b9f536403d88956fa895ef8",
     "e80e007c078024fec6441700e8d800eb530fb644176b5c15093b875764c3807c140a723cff760e0ee8aff459837c15007d19e9ca0090907239833eac11007420e80dff771b837c15007cd3e8c3ff7d10e8940026f64702087406e87a00e923ffe90f0190"),
    (0x258B2, "c45ef8268a4702b400a9020075278a4417fec08844178ac88ac1b400c1e0038b5c156bdb098b9755648b9f536403d88956fa895ef8c45ef826f6470201740b268a07884417eb03",
     "c45ef826f64702027505e80700eb3be80800eb36fe4417e80a0026f64702010f857800c30fb64417c1e0036b5c1509c49f536401c3895ef88c46fac3c6441400eb6d9090909090"),
    (0x258FC, "8b4401c1e003c41e906603d826806705bf8b053b460a7f180345043b46067c108b45023b460c7f080345063b46087d2c8b44033b460a7f298a4412988b540303d03b56067c1b8b44053b460c7f138a4413988b540503d03b56087c05c746f60200834ef601",
     "6b440108c41e906601c326806705bf8b058b55028b4d048b5d06e817008b44038b54050fbe4c120fbe5c13e80600804ef601eb313b460a7f1701c83b46067c103b560c7f0b01da3b56087c04c646f602c389f00faf06d61126226707260227886417c39090"),
)
WAKE_STEPPER = (
    (0x29884, "807d1563761d8a4515b4006bc00a660fbfc0668b551d6603d0663b165e14761de94d028a4515b400660fbfc0668b551d6603d0663b165e147603e93302",
     "660fb645153c637604666bc00a6603451d663b065e140f875602eb218b45032b460605e0003d0003770c8b45052b46080590003de801c3909090909090"),
    (0x298D0, "e92102",
     "e9d200"),
    (0x2996C, "8a4d188ac1b400c1e0038b5d166bdb098b977c658b9f7a6503d88956fa895ef88ac1b4008b5d166bdb093b877e657c178b5e0e6bdb03b8493f8ec0268a87330cb0008025feb1008ac1b400c1e0038b5d166bdb098b977c658b9f7a6503d88956fa895ef8",
     "e80e007c078025fec6451800e8dd00eb530fb645186b5d16093b877e65c3807d150a723cff760e0ee871ee59837d16007d19e9cf009090493f803e3714007420e8f1fe771b837d16007cd3e8c3ff7d10e8990026f64702087406e87f00e907ffe9250190"),
    (0x29A34, "c45ef8268a4702b400a9020075278a4518fec08845188ac88ac1b400c1e0038b5d166bdb098b977c658b9f7a6503d88956fa895ef8c45ef826f6470201740b268a07884518eb03",
     "c45ef826f64702027505e80700eb3be80800eb36fe4518e80a0026f64702010f857f00c30fb64518c1e0036b5d1609c49f7a6501c3895ef88c46fac3c6451500eb7e9090909090"),
    (0x29A7E, "8b4501c1e003c41eb76703d826806705bfc45ef4268b073b460a7f23068b76f407260347043b46067c158e46f6268b47023b460c7f09260347063b46087d2e8b45033b460a7f2b8a4513b4008b550303d03b56067c1c8b45053b460c7f148a4514b4008b550503d03b56087c05c746f20200834ef201",
     "6b450108c41eb76701c326806705bfc45ef4268b07268b5702268b4f04268b5f06e817008b45038b55050fb64d130fb65d14e80600804ef201eb3b3b460a7f1701c83b46067c103b560c7f0b01da3b56087c04c646f202c389f80faf065e1426226707260227886518c3909090909090909090909090"),
)


PATCH_NAMES = frozenset(f"idle_{at:x}" for at, _, _ in SL_STEPPER + WAKE_STEPPER)


def steps(script: bytes) -> List[bytes]:
    return [script[at:at + STEP] for at in range(2 * SLOTS, len(script) - STEP + 1, STEP)]


def sequence(slots: Sequence[int], made: Sequence[bytes], slot: int) -> List[int]:
    """The steps SLOT plays, by number, to the one that ends it."""
    at, out = slots[slot], []
    while at < len(made) and at not in out:
        out.append(at)
        if made[at][2] & (END | JUMP):
            break
        at += 1
    return out


def frame_count(picture: bytes) -> int:
    return struct.unpack_from("<H", picture, 4)[0]


def with_frames(picture: bytes, rows: Sequence[Rows]) -> bytes:
    """PICTURE with frames of ROWS after its own."""
    from .icons import encode
    count = frame_count(picture)
    offsets = struct.unpack_from(f"<{count}I", picture, 6)
    start, shift = 6 + 4 * count, 4 * len(rows)
    body, more = bytearray(picture[start:]), []
    for frame in rows:
        more.append(start + shift + len(body))
        body += encode(frame)[10:]
    places = [offset + shift for offset in offsets] + more
    return struct.pack(f"<IH{len(places)}I", start + shift + len(body), len(places), *places) + bytes(body)


def feet(script: bytes, picture: bytes) -> Dict[int, Point]:
    """Where each frame of the walking PICTURE stands on the ground, as SCRIPT places it."""
    places: Dict[int, Point] = {}
    for step in steps(script):
        if step[0] != 0xFF and step[2] & FOOT and not step[2] & (FIGHTING | JUMP):
            places.setdefault(step[0], (step[5], step[6]))
    for frame in range(frame_count(picture)):
        width, height = struct.unpack_from("<HH", picture, struct.unpack_from("<I", picture, 6 + 4 * frame)[0])
        places.setdefault(frame, (width // 2, height))
    return places


class TooLong(ValueError):
    """A script of more steps than a figure's step, one byte, can count."""


def idling(script: bytes, places: Dict[int, Point], loops: Loops) -> bytes:
    """SCRIPT with its stances in LOOPS ({slot: frames and their waits, or several rounds of them}) going on while the figure
    stands, each frame on the ground at its point in PLACES. What comes next is picked by chance as it goes (idlerounds.py), of
    fewer rounds in a script without the room for all, and in one with less still it is always the same."""
    for most in (4, 2):
        try:
            return stances(script, places, loops, most)
        except TooLong:
            pass
    return stances(script, places, loops, 0)


def stances(script: bytes, places: Dict[int, Point], loops: Loops, most: int) -> bytes:
    """idling with MOST rounds a stance (0: one, over and over)."""
    slots, made = list(struct.unpack_from(f"<{SLOTS}H", script)), steps(script)
    stance = {slot: made[slots[slot]] for slot in loops}
    if any(not s[2] & END or s[3] or s[4] for s in stance.values()):
        raise ValueError("a stance that isn't one held step")
    seen = {}  # (which way a walk's frame looks: a walk aslant is drawn from the side)
    for facing in loops:
        for n in sequence(slots, made, facing + 1) if slots[facing + 1] < len(made) else ():
            seen.setdefault((made[n][0], made[n][2] & MIRROR), facing)
    out, added = list(made), {}
    for slot, loop in sorted(loops.items()):  # (in this order: facing)
        added[slot] = len(out)
        flags = stance[slot][2] & (MIRROR | FOOT) | END | IDLE

        def step(frame: int, wait: int) -> bytes:
            return bytes((frame, wait, flags, 0, 0, *places[frame], 0))
        if most:
            out += idlerounds.laid(loop, added[slot], step, jump, most)
        else:
            out += [*(step(*one) for one in idlerounds.plain(loop)), jump(added[slot])]
    starts, ends = set(slots), {}  # (ends: each step that ends a walk or a blow, by the side it is played on)
    for slot in range(FALLEN):
        facing = slot // 8 * 8
        if slot % 8 == 7 and slots[slot] < len(made):
            first = made[slots[slot]]
            facing = seen.get((first[0], first[2] & MIRROR), facing)
        if facing not in loops or slots[slot] >= len(made) or slot != facing and not slots[slot]:
            continue
        played = sequence(slots, made, slot)
        last = played[-1]
        if not made[last][2] & END:
            continue
        held = made[last][0] == stance[facing][0] and not made[last][3] and not made[last][4]
        if held and len(played) == 1:
            slots[slot] = added[facing]
            continue
        if held:
            goes = added[facing]
        else:  # a walk's last stride is its end too: a moment on it, for the next square's walk to begin, then the stance
            goes = ends.get((last, facing)) or len(out)
            if goes == len(out):
                out += [made[last][:1] + bytes((SETTLE, made[last][2] | IDLE)) + made[last][3:], jump(added[facing])]
                ends[last, facing] = goes
        if last not in starts and ends.setdefault(last, facing) == facing:
            out[last] = jump(goes, made[last])
        else:  # (a step two sides end on, or one that a slot starts at: a copy of the way to it)
            slots[slot] = len(out)
            out += [made[n] for n in played[:-1]] + [jump(goes)]
    if len(out) > 256:
        raise TooLong(f"{len(out)} steps")
    return struct.pack(f"<{SLOTS}H", *slots) + b"".join(out)


def facing(made: Sequence[bytes], step: int) -> Optional[int]:
    """Which way a figure at rest on STEP of the steps MADE looks: 0 away, 1 east, 2 toward, 3 west (None: its script has
    no stances that go on)."""
    def rest(at: int) -> int:  # (the first step of the loop it goes on in)
        seen: List[int] = []
        while at < len(made) and at not in seen:
            seen.append(at)
            at = made[at][0] if made[at][2] & JUMP else at + 1
        return min(seen[seen.index(at):]) if at in seen else at
    loops = sorted({rest(n) for n, s in enumerate(made) if s[2] & IDLE})
    at = rest(step)
    return loops.index(at) if len(loops) == 4 and at in loops else None


def jump(to: int, instead: bytes = bytes(STEP)) -> bytes:
    """The record that goes to step TO (INSTEAD: the step in whose place it is, for a figure a saved game left on it)."""
    if to > 255:
        raise TooLong(f"a jump to step {to}")
    return bytes((to, instead[1], instead[2] & ~(END | IDLE) | JUMP)) + instead[3:]


def stood(made: Sequence[bytes]) -> Dict[int, int]:
    """Where a figure at rest on a step of the game's own script goes on in ours, whose steps are MADE: the same steps at
    the same numbers, those of ours after them. {the step a saved game has it on: ours}."""
    moving = [n for n, s in enumerate(made) if s[2] & IDLE]
    if not moving:
        return {}
    loops = {}  # (what a stance's first step shows: that step)
    for n in moving:
        if n - 1 not in moving:
            loops.setdefault((made[n][0], made[n][2] & MIRROR), n)
    out = {}
    for n, s in enumerate(made[:moving[0]]):
        if s[2] & JUMP:
            if s[0] >= moving[0]:
                out[n] = s[0]
        elif s[2] & END and not s[2] & FIGHTING and (s[0], s[2] & MIRROR) in loops:
            out[n] = loops[s[0], s[2] & MIRROR]
    return out


class Waker:
    """Has the figures of a game saved without all this move where they stand: such a save keeps each on a step of the
    game's own script (and in Shattered Lands under that script's number), and one at rest is never looked at again.
    And the other way round, in DOSBox: a figure saved while it showed one of the new frames is there again (settle)."""
    PLACES = {False: (0x6694, 32, 0x15, 0x18, 0x6450), True: (0x67BB, 37, 0x16, 0x19, 0x6577)}  # DS: the map's
    # things, their size, a thing's script (its number less, or the slot it is loaded in; then its step) and picture; the slots
    FRAME = 0x11  # (the frame a thing shows; the sequel's a byte on)
    MOST, SLOTS, SHOWN, RUNNING, EVERY = 0x140, 64, 0x10, 0x01, 1.0

    def __init__(self, gd, wake: bool):
        self.gd, self.wake, self.next = gd, wake, 0.0
        self.scripts: Dict[int, Dict[int, int]] = {}  # a script that moves: stood's
        self.own: Dict[Tuple[int, int], int] = {}  # Shattered Lands' (picture, the game's script): ours
        self.still: gff.Chunks = {}  # a copy whose figures stand still
        self.moves: Dict[int, Callable] = {}  # how its figures would move, by their pictures

    def learn(self, objects: gff.Chunks) -> None:
        """The figures of the copy the game reads (OBJECTS)."""
        self.scripts = {n: goes for (kind, n), data in objects.items() if kind == "SCMD" and (goes := stood(steps(data)))}
        self.own, self.still = {}, {} if self.scripts else objects
        self.moves = {figure.wake if self.wake else figure.sl: figure.move
                      for figure in (*people(self.still, self.wake), *beasts(self.still, self.wake))}
        if self.wake or not self.scripts:
            return
        game = {n: steps(data) for (kind, n), data in objects.items() if kind == "SCMD" and n < SCRIPTS}
        ours = {n: steps(objects["SCMD", n]) for n in self.scripts if n >= SCRIPTS}
        for script, picture in {(struct.unpack_from("<H", data, 14)[0], struct.unpack_from("<H", data, 12)[0])
                                for (kind, _), data in objects.items() if kind == "OJFF" and len(data) >= 16}:
            if script in ours:
                self.own.update({(picture, n): script for n, theirs in game.items() if alike(theirs, ours[script])})

    def writable(self) -> List[Tuple[int, int]]:
        things, size, _, _, slots = self.PLACES[self.wake]
        return [(self.gd.ds * 16 + things, self.MOST * size), (self.gd.ds * 16 + slots, self.SLOTS * 9)]

    def settle(self, picture: int, script: int, step: int, frame: int) -> Optional[int]:
        """The step on which the game's own SCRIPT has a figure drawn with PICTURE stand as it does on our STEP (None: the
        FRAME it shows is one of the picture's)."""
        drawn, game = self.still.get(("BMP ", picture)), self.still.get(("SCMD", script))
        if drawn is None or game is None or frame < frame_count(drawn):
            return None
        try:
            _, places, loops = self.moves.get(picture, PARTY)(drawn, game)
            looks = facing(steps(idling(game, places, loops)), step)
        except (ValueError, IndexError, struct.error):  # (not a figure that moves)
            return None
        return struct.unpack_from(f"<{SLOTS}H", game)[TOWARD if looks is None else 8 * looks]

    def update(self) -> int:
        """Each such figure at rest put on our step for the same stance, or on the game's own, its script to be run. How
        many."""
        now = time.monotonic()
        if not self.scripts and not self.still or now < self.next:
            return 0
        self.next = now + self.EVERY
        things, size, at, picture_at, slots = self.PLACES[self.wake]
        guest, base = self.gd.guest, self.gd.ds * 16
        table, used, done = guest.read(base + things, self.MOST * size), guest.read(base + slots, self.SLOTS * 9), 0
        for n in range(self.MOST):
            thing = table[n * size:(n + 1) * size]
            script, step = struct.unpack_from("<hB", thing, at)
            if thing[0] == 0xFF or thing[0] & (self.SHOWN | self.RUNNING) != self.SHOWN or not script or script >= self.SLOTS:
                continue
            number = -script if script < 0 else struct.unpack_from("<H", used, 9 * script + 1)[0]
            picture, = struct.unpack_from("<H", thing, picture_at)
            if self.still:
                ours, goes = number, self.settle(picture, number, step, thing[self.FRAME + self.wake])
            else:
                ours = self.own.get((picture, number), number)
                goes = self.scripts.get(ours, {}).get(step)
            where = base + things + n * size
            if goes is None or guest.read(where, size) != thing:  # (it has begun to walk meanwhile)
                continue
            if ours != number:
                if script > 0 and used[9 * script]:  # (the slot has a user less)
                    guest.write(base + slots + 9 * script, bytes((guest.read(base + slots + 9 * script, 1)[0] - 1,)))
                guest.write(where + at, struct.pack("<h", -ours))
            guest.write(where + at + 2, bytes((goes,)))
            guest.write(where, bytes((thing[0] | self.RUNNING,)))
            done += 1
        return done


def alike(theirs: Sequence[bytes], made: Sequence[bytes]) -> bool:
    """Whether MADE is THEIRS with stances that go on: the same steps but those that are now a jump."""
    return bool(theirs) and len(theirs) < len(made) and all(a == b or b[2] & JUMP for a, b in zip(theirs, made))


def held(settings: dict) -> bool:
    """Whether the start SETTINGS ask for leaves the figures as the game has them: DOSBox's and DOSBox-X's do, and only
    Dark Sun Recompiled's moves them (Daaki, 2026-12-26). Then neither the program nor the objects have any of this."""
    from . import launch
    return launch.recompiled_now(settings) is None


def patches(wake: bool) -> tuple:
    from .gamepatch import Patch
    return tuple(Patch(f"idle_{at:x}", at, bytes.fromhex(old), bytes.fromhex(new))
                 for at, old, new in (WAKE_STEPPER if wake else SL_STEPPER))


def around(away: Loop, toward: Loop, side: Loop) -> Loops:
    return {AWAY: away, EAST: side, TOWARD: toward, WEST: side}


def frames(*numbers: int, wait: int) -> Loop:
    return [(n, wait) for n in numbers]


# ---- new frames, made from the player's own pictures -----------------------------------------------------------------
def risen(rows: Rows, row: int, neck: int = 0) -> Rows:
    """ROWS with everything above ROW a dot higher (ROW is drawn twice), or, with a NECK, only what is below that."""
    if neck:
        return rows[:neck] + rows[neck + 1:row + 1] + rows[row:]
    return rows[:row + 1] + rows[row:]


NECK, KNEES = .30, .62  # how far down a standing person's neck and the top of the legs are
SIDES = (AWAY, EAST, TOWARD)  # (the stances with pictures of their own, in the order of the new frames)


def breath(rows: Rows, body: int) -> List[Rows]:
    """The two new frames of a person standing in ROWS, their BODY rows tall (a raised weapon stands over it): the
    chest risen, and the head after it."""
    top = len(rows) - body
    knees = top + round(body * KNEES)
    return [risen(rows, knees, top + round(body * NECK)), risen(rows, knees)]


def standing(sides: Sequence[Rows], bodies: Sequence[int], stirs: bool = True) -> List[Rows]:
    """The new frames of a person who stands as in SIDES (in the order of SIDES, their BODIES' rows tall), side by side: the breath's,
    and, where the figure STIRS, those it looks about in and shifts its weight (idlepeople.py)."""
    more = idlepeople.stirring(sides, SIDES.index(EAST)) if stirs else [()] * len(sides)
    return [frame for rows, body, poses in zip(sides, bodies, more) for frame in (*breath(rows, body), *poses)]


def stirred(places: Dict[int, Point], stand: Sequence[int], first: int, own: int, pace: idlepeople.Pace, stirs: bool) -> Loops:
    """What a person does while they stand (in the frames STAND, by SIDES), with standing's frames in their picture from FIRST on,
    whose PLACES on the ground this adds. OWN: a number for a pace of their own, a crowd that breathes as one looks wrong."""
    loops: Loops = {}
    each = 2 + (idlepeople.POSES if stirs else 0)
    for n, (slot, frame) in enumerate(zip(SIDES, stand)):
        (x, y), half = places[frame], first + each * n
        full, poses = half + 1, range(half + 2, half + each)
        places[half], places[full] = (x, y), (x, y + 1)
        places.update({pose: (x + idlepeople.MARGIN, y) for pose in poses})
        loops[slot] = idlepeople.rounds(frame, half, full, poses, own, pace) if stirs else [
            *idlerounds.held(frame, pace.rest + own % 14), (half, pace.rise), (full, pace.full + own % 17), (half, pace.rise)]
    loops[WEST] = loops[EAST]
    return loops


def breathing(picture: bytes, script: bytes, pace: idlepeople.Pace = idlepeople.ALERT, stirs: bool = False
              ) -> Tuple[bytes, Dict[int, Point], Loops]:
    """A person: the chest rises, the head follows, and both sink again, and now and then they look about or shift their weight
    (one who doesn't STIR only breathes)."""
    slots, made = struct.unpack_from(f"<{SLOTS}H", script), steps(script)
    stand = [made[slots[slot]][0] for slot in SIDES]
    drawn = [art.decode_frame(picture, frame) for frame in stand]
    places = feet(script, picture)
    loops = stirred(places, stand, frame_count(picture), len(picture) // 2, pace, stirs)
    return with_frames(picture, standing([rows for _, _, rows in drawn], [height for _, height, _ in drawn], stirs)), places, loops


def dressed(picture: bytes, script: bytes, pace: idlepeople.Pace = idlepeople.ALERT) -> Tuple[bytes, Dict[int, Point], Loops]:
    """One of the party, whose picture has the new frames already, at its end (sprites.Pictures, as they dress)."""
    slots, made = struct.unpack_from(f"<{SLOTS}H", script), steps(script)
    stand = [made[slots[slot]][0] for slot in SIDES]
    first = frame_count(picture) - (2 + idlepeople.POSES) * len(SIDES)
    if max(stand) >= first:
        raise ValueError("a party picture without the frames that breathe")
    places = feet(script, picture)
    return picture, places, stirred(places, stand, first, sum(picture[:400]), pace, True)


PARTY = partial(breathing, stirs=True)  # (one of the party in a copy without their new frames: the same steps as dressed's)


def breathes(objects: gff.Chunks) -> bool:
    """Whether a copy's OBJECTS have figures that move: its party pictures then need the new frames as they dress."""
    return any(kind == "SCMD" and any(step[2] & IDLE for step in steps(script))
               for (kind, _), script in objects.items())


def flying(picture: bytes, script: bytes) -> Tuple[bytes, Dict[int, Point], Loops]:
    """One whose moving frames are its flight: they go on, a little slower than on the move (7)."""
    return picture, feet(script, picture), around(frames(7, 8, 9, 10, wait=10), frames(3, 4, 5, 6, wait=10),
                                                  frames(11, 12, 13, 14, wait=10))


def moved(rows: Rows, part: Callable[[int, int], bool], by: Callable[[int, int], Point]) -> Rows:
    """ROWS with the dots of PART (x, y) moved, each BY (x, y) -> (right, down); a gap opened in the figure is filled."""
    height, width = len(rows), len(rows[0])
    out = [[None if part(x, y) else p for x, p in enumerate(row)] for y, row in enumerate(rows)]
    for y in range(height):
        for x in range(width):
            if rows[y][x] is not None and part(x, y):
                right, down = by(x, y)
                if 0 <= x + right < width and 0 <= y + down < height:
                    out[y + down][x + right] = rows[y][x]
    solid = [[p is not None for p in row] for row in out]
    for y in range(1, height - 1):
        for x in range(1, width - 1):
            if not solid[y][x] and rows[y][x] is not None and (
                    solid[y - 1][x] and solid[y + 1][x] or solid[y][x - 1] and solid[y][x + 1]):
                out[y][x] = rows[y][x]
    return out


def room(rows: Rows, dots: int) -> Rows:
    """ROWS with DOTS empty at the left, the right and the top."""
    width = len(rows[0]) + 2 * dots
    return [[None] * width for _ in range(dots)] + [[None] * dots + list(row) + [None] * dots for row in rows]


def scorpion(picture: bytes, script: bytes) -> Tuple[bytes, Dict[int, Point], Loops]:
    """The mastyrial: the tail leans over, one way and the other, and the claws work. (Its standing frames: 0 toward,
    1 away, 2 from the side, 49x53, 49x52 and 58x54 in both games.)"""
    sizes = [struct.unpack_from("<HH", picture, struct.unpack_from("<I", picture, 6 + 4 * n)[0]) for n in range(3)]
    if sizes != [(49, 53), (49, 52), (58, 54)]:
        raise ValueError("not the mastyrial's own frames")
    e = 2  # the room round them
    toward, away, side = (room(art.decode_frame(picture, n)[2], e) for n in range(3))
    made = []
    for way in (-1, 1):  # the tail back and the claws open, the tail over and the claws shut
        rows = moved(toward, lambda x, y: y < 20 + e and x < 38 + e, lambda x, y: (way * (2 if y < 9 + e else 1), 0))
        rows = moved(rows, lambda x, y: x < 13 + e and y > 40 + e, lambda x, y: (0, -1) if way < 0 else (-1, 0))
        made.append(moved(rows, lambda x, y: x > 35 + e and y > 40 + e, lambda x, y: (1, 0) if way < 0 else (0, -1)))
    for way in (-1, 1):
        rows = moved(away, lambda x, y: y < 10 + e, lambda x, y: (way, 0))
        rows = moved(rows, lambda x, y: x < 14 + e and y > 8 + e and y < 24 + e, lambda x, y: (-1, 0) if way < 0 else (0, -1))
        made.append(moved(rows, lambda x, y: x > 34 + e and y > 8 + e and y < 24 + e,
                          lambda x, y: (0, -1) if way < 0 else (1, 0)))
    for way in (-1, 1):
        rows = moved(side, lambda x, y: y < 24 + e and x < 24 + e or y < 6 + e and x < 41 + e,
                     lambda x, y: (way * (2 if y < 9 + e else 1), 0))
        rows = moved(rows, lambda x, y: x > 45 + e and 11 + e < y < 19 + e, lambda x, y: (0, 1 if way < 0 else 0))
        made.append(moved(rows, lambda x, y: x > 38 + e and y > 40 + e, lambda x, y: (0, 1 if way < 0 else -1)))
    places, first = feet(script, picture), frame_count(picture)
    loops = {}
    for i, (slot, frame) in enumerate(((TOWARD, 0), (AWAY, 1), (EAST, 2))):
        back, over = first + 2 * i, first + 2 * i + 1
        x, y = places[frame]
        places[back] = places[over] = (x + e, y + e)
        loops[slot] = [(frame, 24), (back, 40), (frame, 24), (over, 40)]
    loops[WEST] = loops[EAST]
    return with_frames(picture, made), places, loops


def jaguar(picture: bytes, script: bytes) -> Tuple[bytes, Dict[int, Point], Loops]:
    """Draj's jaguar, ours: the tail sways and the ribs rise (art/grey-isles/sl/jaguar/idle.chunk)."""
    from . import isles
    wake = picture != isles.picture("jaguar", "base", False)
    more, first, places = isles.picture("jaguar", "idle", wake), frame_count(picture), feet(script, picture)
    for n, point in enumerate(isles.bank("jaguar", wake)["idle"]):
        places[first + n] = tuple(point)
    away, side, toward = ([first + n for n in numbers] for numbers in ((0, 1), (2, 3, 4), (5, 6, 7)))
    return (with_frames(picture, [art.decode_frame(more, n)[2] for n in range(frame_count(more))]), places, around(
        [(1, 70), (away[1], 60), (1, 40), (away[0], 50)],
        [(0, 90), (toward[0], 10), (toward[1], 14), (toward[2], 30), (toward[1], 14), (toward[0], 10)],
        [(2, 60), (side[0], 12), (side[1], 40), (side[0], 12), (2, 24), (side[2], 40)]))


class Figure(NamedTuple):
    sl: int  # the walking picture's number (0: not in this game)
    wake: int
    move: Callable[[bytes, bytes], Tuple[bytes, Dict[int, Point], Loops]]


FIGURES = (
    Figure(1204, 8602, flying),  # the wyvern
    Figure(2159, 8604, scorpion),  # the mastyrial
    Figure(8600, 8600, jaguar),
)


def beasts(objects: gff.Chunks, wake: bool) -> List[Figure]:
    """The figures that move in a way of their own: FIGURES, and idlebeasts.py's and idlecrowds.py's."""
    from . import idlebeasts, idlecrowds
    return [*FIGURES, *idlebeasts.figures(objects, wake), *idlecrowds.figures(objects, wake)]


SCRIPTS = 20000  # (Shattered Lands' scripts are shared by many figures: a moving one gets its own, this and its picture's
# number, which a saved game keeps: the same whatever else moves)


# Everyone else's breath: the size of a person, whose three standing pictures and walk the rule needs. STILL: those that
# don't breathe, by their pictures (Shattered Lands', Wake's): the outlines of the unseen, the dead, the golems and the
# earth elementals.
STILL = (frozenset((2195, 2197, 2199, 2206, 1131)),
         frozenset((693, 1753, 1754, 1881, 2022, 2536, 2539)))
PERSON = ((36, 36), (52, 62))  # (Shattered Lands, Wake: the widest and the tallest)
# The larger ones who breathe (a size that beasts have too): half-giants, giants, slaadi, braxat, erdlus, and people whose
# weapon makes their picture wide.
LARGE = (frozenset((48, 719, 1691, 2076, 2081, 2331, 3166, 3174, 5152, 5156, 5160, 5312, 5314, 7400, 7402, 7462, 7470, 7536,
                    7538, 7568, 7572)),
         frozenset((914, 1412, 2414, 2419, 2429, 2436, 2469, 2470, 2472, 7404, 7418, 7420, 7422, 7424, 7426, 7428, 7436,
                    7572)))


def party_pictures(objects: gff.Chunks, wake: bool) -> List[int]:
    from . import ravdress, sprites
    if wake:
        return [*ravdress.party_pictures(objects).values(), *ravdress.SPARES]
    return [sprites.picture_ids(obj)[0] for obj in sprites.PARTY_OBJECTS]


def people(objects: gff.Chunks, wake: bool) -> List[Figure]:
    """The figures the breathing rule fits."""
    widest, tallest = PERSON[wake]
    pictures: Dict[int, int] = {}
    for (kind, _), data in objects.items():
        if kind == "OJFF" and len(data) >= 16:
            picture, script = struct.unpack_from("<HH", data, 12)
            pictures.setdefault(picture, picture if wake else script)
    found, party = [], set(party_pictures(objects, wake))
    for number, script in sorted(pictures.items()):
        if number in party or number in STILL[wake] or ("BMP ", number) not in objects or ("SCMD", script) not in objects:
            continue
        slots, made = struct.unpack_from(f"<{SLOTS}H", objects["SCMD", script]), steps(objects["SCMD", script])
        picture = objects["BMP ", number]
        count = frame_count(picture)
        if max(slots[TOWARD], slots[AWAY], slots[EAST], slots[TOWARD + 1]) >= len(made) or not slots[TOWARD + 1]:
            continue
        standing = {made[slots[slot]][0] for slot in (TOWARD, AWAY, EAST)}
        if len(standing) < 3 or max(standing) >= count or count < 8:
            continue
        sizes = [struct.unpack_from("<HH", picture, struct.unpack_from("<I", picture, 6 + 4 * n)[0]) for n in standing]
        if number in LARGE[wake] or all(w <= widest and h <= tallest for w, h in sizes):
            pace, stirs = idlepeople.manner(number, wake)
            move = partial(breathing, pace=pace, stirs=stirs)
            found.append(Figure(0, number, move) if wake else Figure(number, 0, move))
    return found


def chunks(objects: gff.Chunks, wake: bool, held: bool = False) -> gff.Chunks:
    """For the Loader's copy of the objects' file (OBJECTS: the copy so far; done again when the maps have added theirs).
    HELD: for DOSBox, where the figures stand still: only the numbers of our own scripts, which a game saved in Dark Sun
    Recompiled keeps, each the game's own script."""
    made: gff.Chunks = {}
    moves = {n for (kind, n), data in objects.items() if kind == "SCMD" and any(step[2] & IDLE for step in steps(data))}
    beings = beasts(objects, wake)
    named = {figure.wake if wake else figure.sl for figure in beings}
    others = [f for f in people(objects, wake) if (f.wake if wake else f.sl) not in named]
    party = [Figure(number, number, partial(dressed, pace=idlepeople.manner(number, wake)[0])) for number in party_pictures(objects, wake)]
    for figure in (*beings, *others, *party):
        number = figure.wake if wake else figure.sl
        if not number or ("BMP ", number) not in objects:
            continue
        users: Dict[int, List[int]] = {}  # (the objects drawn with it, by their script)
        for (kind, obj), data in sorted(objects.items()):
            if not wake and kind == "OJFF" and len(data) >= 16 and struct.unpack_from("<H", data, 12)[0] == number:
                users.setdefault(struct.unpack_from("<H", data, 14)[0], []).append(obj)
        if set(users) <= {number}:  # (a script of its own number: all of the sequel's, and ours in both games)
            users = {number: []}
        for script, theirs in sorted(users.items()):
            if ("SCMD", script) not in objects or script in moves:
                continue
            ours = [n for n in moves.intersection(users) if alike(steps(objects["SCMD", script]), steps(objects["SCMD", n]))]
            if ours:  # (a map's own object, drawn with a picture that moves already)
                for obj in theirs:
                    made["OJFF", obj] = objects["OJFF", obj][:14] + struct.pack("<H", ours[0]) + objects["OJFF", obj][16:]
                continue
            own = SCRIPTS + number if theirs else script
            if theirs and (("SCMD", own) in objects or ("SCMD", own) in made):
                continue  # (done already, or drawn with two scripts: the first alone moves)
            if held:
                if theirs:
                    made["SCMD", own] = objects["SCMD", script]
                continue
            try:
                picture, places, loops = figure.move(objects["BMP ", number], objects["SCMD", script])
                moving = idling(objects["SCMD", script], places, loops)
            except (ValueError, IndexError, struct.error):
                continue  # (it moves already, or it is drawn some other way)
            made["BMP ", number] = picture
            for obj in theirs:
                data = objects["OJFF", obj]
                made["OJFF", obj] = data[:14] + struct.pack("<H", own) + data[16:]
            made["SCMD", own] = moving
            if figure in party and theirs and ("SCMD", script) not in made:
                made["SCMD", script] = moving  # (the ready-made party's: objects of their own, drawn as the party is)
    return made


def again(objects: gff.Chunks, wake: bool) -> gff.Chunks:
    """chunks for what the maps have added to a copy (OBJECTS) gone over before, moving or held as it is; nothing for the
    game's own file, or a copy that has none of this."""
    moving = breathes(objects)
    if not moving and not any(kind == "SCMD" and n >= SCRIPTS for kind, n in objects):
        return {}
    return chunks(objects, wake, not moving)
