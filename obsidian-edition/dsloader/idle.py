"""Figures that move while they stand, in Dark Sun Recompiled (held: in DOSBox they stand still, as in the games).

A figure's animation is a script (SCMD): 36 slots, each naming the 8-byte step its sequence starts at. A standing figure
is held on one step with flag 2, which also clears the "animating" bit of its map thing. The games' own sleepers loop
(flag 1, back to a step), but a loop keeps that bit set, and a blow waits for the attacker's script to end: a looping
stance would stop the fight for good.

So both programs' step routine is written shorter in its own place (playtest/idle/stepper.asm), with room for one thing
more: a figure at rest on a step with flag 8, a bit neither game uses, goes on to the next step once its wait is over.
Such a step is an end step too, so the bit stays clear and every wait in the game sees a figure at rest. It moves only
in view or nearly (no picture is loaded for a figure nobody sees) and not with the animations turned off (the A key).

FIGURES names what moves, and how. The stance slots go to the loops, added past the script's own steps; the step each
stance, blow and walk ended on becomes a jump there, by way of a short rest for a walk (a foe's walk ends on its last
stride, not on the stance). The steps' own numbers stay, so a saved game's fit either script: a figure it has at rest on
one goes to the loop (Waker), and one about to show it (flag THERE) to where the jump goes, its last stride still to make.

A game saved here can go on in DOSBox. A step past a script's end is no trouble there: both programs take the script's
first for it, and it is only asked for once the figure is told to move. A frame past a picture's end is drawn as nobody,
so the Loader puts such a figure on its feet (Waker.settle). Those frames can't be there as the standing one's place in
the picture again: a fight in Shattered Lands stopped the game on places that don't rise."""

import functools
import itertools
import json
import os
import struct
import time
import zipfile
from functools import partial
from typing import Callable, Container, Dict, List, NamedTuple, Optional, Sequence, Set, Tuple, Union

from . import art, gff, idlepeople, idlerounds, owncolors, picturelimit
from .idlebreath import breath, stands
from .idlerounds import Loop, Rounds

SKIP = "idle"  # (the switch: in a set of what is left out, or Shattered Lands' dictionary of what is on)
SLOTS, STEP = 36, 8
JUMP, END, MIRROR, FIGHTING, FOOT, IDLE = 0x01, 0x02, 0x04, 0x20, 0x40, 0x08
THERE = 0x80  # (a jump in the place of one of the script's own steps: followed by a figure that is on it already too)
AWAY, EAST, TOWARD, WEST = 0, 8, 16, 24  # the four stances' slots
FALLEN = 32  # (this slot and those past it aren't stances)
SETTLE = 12  # 96ths of a second on a walk's last stride before the stance (the next walk or blow doesn't wait for it: start.asm)
Point = Tuple[int, int]
Rows = List[List[Optional[int]]]
Loops = Dict[int, Union[Loop, Rounds]]  # (a stance's slot: what is played there)

# (file offset, the games' bytes, ours: made by playtest/idle/build.py from the .asm files there)
SL_STEPPER = (
    (0x25723, "807c1463761d8a4414b4006bc00a660fbfc0668b541c6603d0663b16d611761de91b028a4414b400660fbfc0668b541c6603d0663b16d6117603e90102",
     "660fb644143c637604666bc00a6603441c663b06d6110f872402eb21bbf4008b44032b4606260307263b4702770e8b44052b460826034704263b4706c3"),
    (0x2576F, "e9ef01",
     "e9b600"),
    (0x257EF, "8a4c178ac1b400c1e0038b5c156bdb098b9755648b9f536403d88956fa895ef88ac1b4008b5c156bdb093b8757647c178b5e0e6bdb03b872398ec0268a87360cb0008024feb1008ac1b400c1e0038b5c156bdb098b9755648b9f536403d88956fa895ef8",
     "e816007c078024fec6441700e8e2007953e8c400e8da00eb4b0fb644176b5c15093b875764c3c06c14037434ff760e0ee8a7f459eb12907239833eac110074206a4007e80aff7718837c15007cd8e8c8ff7d0de89b00a8087406e87500e923ffe90f0190"),
    (0x258B2, "c45ef8268a4702b400a9020075278a4417fec08844178ac88ac1b400c1e0038b5c156bdb098b9755648b9f536403d88956fa895ef8c45ef826f6470201740b268a07884417eb03",
     "e80200eb45c45ef8e83500a8027506fe4417e81900a80174148cd880ec0c8ee889f00faf06d61126226707eb6ec3e825ffc1e003c49f536401c3895ef88c46fa268a470284c0c3"),
    (0x258FC, "8b4401c1e003c41e906603d826806705bf8b053b460a7f180345043b46067c108b45023b460c7f080345063b46087d2c8b44033b460a7f298a4412988b540303d03b56067c1b8b44053b460c7f138a4413988b540503d03b56087c05c746f60200834ef601",
     "6b440108c41e906601c326806705bf8b058b55028b4d048b5d06e817008b44038b54050fbe4c120fbe5c13e80600804ef601eb313b460a7f1701c83b46067c103b560c7f0b01da3b56087c04c646f602c365803e990200740426226701260227886417c390"),
)
WAKE_STEPPER = (
    (0x29884, "807d1563761d8a4515b4006bc00a660fbfc0668b551d6603d0663b165e14761de94d028a4515b400660fbfc0668b551d6603d0663b165e147603e93302",
     "660fb645153c637604666bc00a6603451d663b065e140f875602eb21bbf4008b45032b4606260307263b4702770e8b45052b460826034704263b4706c3"),
    (0x298D0, "e92102",
     "e9d200"),
    (0x2996C, "8a4d188ac1b400c1e0038b5d166bdb098b977c658b9f7a6503d88956fa895ef88ac1b4008b5d166bdb093b877e657c178b5e0e6bdb03b8493f8ec0268a87330cb0008025feb1008ac1b400c1e0038b5d166bdb098b977c658b9f7a6503d88956fa895ef8",
     "e816007c078025fec6451800e8e7007953e8c900e8df00eb4b0fb645186b5d16093b877e65c3c06d15037434ff760e0ee869ee59eb1290493f803e37140074206a4007e8eefe7718837d16007cd8e8c8ff7d0de8a000a8087406e87a00e907ffe9250190"),
    (0x29A34, "c45ef8268a4702b400a9020075278a4518fec08845188ac88ac1b400c1e0038b5d166bdb098b977c658b9f7a6503d88956fa895ef8c45ef826f6470201740b268a07884518eb03",
     "e80200eb45c45ef8e83500a8027506fe4518e81900a80174148cd880ec0c8ee889f80faf065e1426226707eb75c3e820ffc1e003c49f7a6501c3895ef88c46fa268a470284c0c3"),
    (0x29A7E, "8b4501c1e003c41eb76703d826806705bfc45ef4268b073b460a7f23068b76f407260347043b46067c158e46f6268b47023b460c7f09260347063b46087d2e8b45033b460a7f2b8a4513b4008b550303d03b56067c1c8b45053b460c7f148a4514b4008b550503d03b56087c05c746f20200834ef201",
     "6b450108c41eb76701c326806705bfc45ef4268b07268b5702268b4f04268b5f06e817008b45038b55050fb64d130fb65d14e80600804ef201eb3b3b460a7f1701c83b46067c103b560c7f0b01da3b56087c04c646f202c365803e190300740426226701260227886518c39090909090909090909090"),
)
# (what starts the stance of each who isn't going anywhere, every pass of the main loop: playtest/idle/stance.asm)
SL_STANCE = (
    (0x1C365, "268b87370c6bc03ac41e651603d8268b77380bf67c0583fe077e0233f68a848c11b400d1e0c45efc268b57156bd248c41ecc5703da03d8268b078946fac45efc268a4717b4003b46fa74108a46fa50ff367949",
     "266b9f370c3ac4366516268b703883fe07760231f60fb6b48c1101f68b5efc6b4f15096bc10801c60fb65717c41ecc57268b0089cbc49f53646bf20838c2741b4a83ee0826f6400a0875f150ff367949909090"),
    (0x1C710, "268b87370c6bc03ac41e651603d8268b7f380bff7c0583ff077e0233ff",
     "266b9f370c3ac43e6516268b793883ff07760231ff0fb6bd8c1101ff90"),
    (0x1C734, "8a858c11b400d1e0c45ef8268b57156bd248c41ecc5703da03d8268b078946f6c45ef8268a4717b4003b46f6740d8a46f65056",
     "8b5ef86b4f15096bc10801c70fb65717c41ecc57268b0189cbc49f53646bfa0838c274174a83ef0826f6410a0875f150569090"),
)
WAKE_STANCE = (
    (0x1F7CE, "268b87340c6bc031c41ec91903d8268a471fb4008bf00bf67c0583fe077e0233f68a841c14b400d1e0c45efc268b57166bd248c41e736503da03d8268b078946fac45efc268a4718b4003b46fa74108a46fa50ff366d42",
     "266b9f340c31c436c919260fb6701f83fe07760231f60fb6b41c1401f68b5efc6b4f16096bc10801c60fb65718c41e7365268b0089cbc49f7a656bf20838c2741e4a83ee0826f6400a0875f150ff366d42909090909090"),
    (0x1FBF2, "268b87340c6bc031c41ec91903d88a46ec2688471fc45ef626800f20e98900",
     "266b87340c31c41ec91901c38a46ec2688471f8b5ef6800f208a46f4e98c00"),
    (0x1FC44, "268b87340c6bc031c41ec91903d8268a471fb4008bf80bff7c0583ff077e0233ff",
     "266b9f340c31c43ec919260fb6791f83ff07760231ff0fb6bd1c1401ff90909090"),
    (0x1FC6C, "8a851c14b400d1e0c45ef6268b57166bd248c41e736503da03d8268b078946f4c45ef6268a4718b4003b46f4740d8a46f4",
     "8b5ef66b4f16096bc10801c70fb65718c41e7365268b0189cbc49f7a656bfa0838c274174a83ef0826f6410a0875f19090"),
)

# The routine both games have for a figure's place in the list they draw from, back to front (playtest/idle/order.asm): one that stands
# where it stood keeps its place. Each step put it in again, so two on one spot swapped who is in front with every breath.
SL_ORDER = (
    (0x1AAE4, "558bec83ec041e56571ec5760cc47e088b4e10e886ff1f894efc3b4e06763cff7616ff7614ff7612894efe8d46fe50ff760eff760cff76060ee804ff83c40ec47e0cc576088b46feb103d3e003f8b90800f3a4ff4efc8b46fceb26ff7616ff7614ff76128b46068946fe8d46fe50ff760eff760cff760aff76080ee832fe83c4105f5e1f8be55dcb",
     "5589e583ec041e56571ec47e0c6b5e0608c57608668b0426663b01750f8a4404263a410475065a8b5606eb41c5760cc47e088b4e10e864ff1fff761666ff76128d46fe5066ff760c8b560639d177108956fe66ff76080ee856fe83c410eb20894efe520ee8d9fe83c40e8b56fec47e0c6bda0801dfc57608b90400f3a589d05f5e1fc9cb90909090"),
)
WAKE_ORDER = (
    (0x1DD04, "558bec83ec041e56571ec5760cc47e088b4e10e886ff1f894efc3b4e06763cff7616ff7614ff7612894efe8d46fe50ff760eff760cff76060ee804ff83c40ec47e0cc576088b46feb103d3e003f8b90800f3a4ff4efc8b46fceb26ff7616ff7614ff76128b46068946fe8d46fe50ff760eff760cff760aff76080ee832fe83c4105f5e1f8be55dcb",
     "5589e583ec041e56571ec47e0c6b5e0608c57608668b0426663b01750f8a4404263a410475065a8b5606eb41c5760cc47e088b4e10e864ff1fff761666ff76128d46fe5066ff760c8b560639d177108956fe66ff76080ee856fe83c410eb20894efe520ee8d9fe83c40e8b56fec47e0c6bda0801dfc57608b90400f3a589d05f5e1fc9cb90909090"),
)

# Where both games start a figure on a step (playtest/idle/start.asm): one that rests on a step of ours begins at once. It waited out
# that step first, from the start of the new one: every square of a walk took three times as long, and a blow up to a second more.
SL_START = (
    (0x256A4, "8bf2c1e60581c69466520ee817f659837c15007c1d8a4608884417b4008b5c156bdb093b875764800c01",
     "6bf22081c69466520ee819f659837c15007c1f8a46088844170fba2c00720a807c140a7604c644140090"),
)
WAKE_START = (
    (0x29740, "8bf76bf62581c6bb67570ee8baf059837c16007c4f8a4608884418b4008b5c166bdb093b877e65800c01",
     "6bf72581c6bb67570ee8bcf059837c16007c518a46088844180fba2c00720a807c150a7604c644150090"),
    (0x297DC, "8bf76bf62581c6bb67570ee81ef059837c16007c348a4418b4008b54166bd248c41e736503da263b4744741d8a4608884418b4008b5c166bdb093b877e65800c21",
     "6bf72581c6bb67570ee820f059837c16007c368a4418b4006b541648c41e736501d3263b474474218a46088844180fba2c00720a807c150a7604c6441500800c20"),
)
STEPPERS, STANCES = (SL_STEPPER, WAKE_STEPPER), (SL_STANCE, WAKE_STANCE)
ORDERS, STARTS = (SL_ORDER, WAKE_ORDER), (SL_START, WAKE_START)
PATCH_NAMES = frozenset(f"idle_{at:x}" for parts in (STEPPERS, STANCES, ORDERS, STARTS) for at, _, _ in itertools.chain(*parts))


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


def frame_size(picture: bytes, frame: int) -> Tuple[int, int]:
    return struct.unpack_from("<HH", picture, struct.unpack_from("<I", picture, 6 + 4 * frame)[0])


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


def grown_from(picture: bytes, own: bytes) -> bool:
    """Whether PICTURE is OWN, as it is or with frames that with_frames put after its own."""
    if len(picture) < len(own):
        return False
    count = frame_count(own)
    more, start = 4 * (frame_count(picture) - count), 6 + 4 * count  # (the new frames' offsets stand before the first frame)
    offsets = struct.pack(f"<{count}I", *(offset + more for offset in struct.unpack_from(f"<{count}I", own, 6))) if more >= 0 else b""
    return picture[6:start] == offsets and picture[start + more:len(own) + more] == own[start:]


def feet(script: bytes, picture: bytes) -> Dict[int, Point]:
    """Where each frame of the walking PICTURE stands on the ground, as SCRIPT places it."""
    places: Dict[int, Point] = {}
    for step in steps(script):
        if step[0] != 0xFF and step[2] & FOOT and not step[2] & (FIGHTING | JUMP):
            places.setdefault(step[0], (step[5], step[6]))
    for frame in range(frame_count(picture)):
        width, height = frame_size(picture, frame)
        places.setdefault(frame, (width // 2, height))
    return places


class TooLong(ValueError):
    """A script of more steps than a figure's step, one byte, can count."""


def idling(script: bytes, places: Dict[int, Point], loops: Loops, points: bool = False) -> bytes:
    """SCRIPT with its stances in LOOPS ({slot: frames and their waits, or several rounds of them}) going on while the figure
    stands, each frame on the ground at its point in PLACES. (Without a script's word for it, flag 40h, both games stand a frame on
    the middle of its last row whatever its steps say. POINTS: these steps say it.) What comes next is picked by chance as it goes
    (idlerounds.py), of fewer rounds in a script without the room for all, and in one with less still it is always the same."""
    for most in (4, 2):
        try:
            return with_rounds(script, places, loops, most, points)
        except TooLong:
            pass
    return with_rounds(script, places, loops, 0, points)


def with_rounds(script: bytes, places: Dict[int, Point], loops: Loops, most: int, points: bool = False) -> bytes:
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
        flags = stance[slot][2] & (MIRROR | FOOT) | (FOOT if points else 0) | END | IDLE

        # (a stance to the west with a foot point of its own: the picture is turned round and the point with it)
        aside = stance[slot][5] - places[stance[slot][0]][0] if stance[slot][2] & MIRROR and stance[slot][2] & FOOT else 0

        def step(frame: int, wait: int) -> bytes:
            x, y = places[frame]
            return bytes((frame, wait, flags, 0, 0, x + aside, y, 0))

        if most:
            out += idlerounds.laid(loop, added[slot], step, onward, most)
        else:
            out += [*(step(*one) for one in idlerounds.plain(loop)), jump(added[slot])]
    ends: Dict = {}  # (each step that is a jump now: the side it goes on to; with the side, where from there)
    kept = {n for slot in range(FALLEN, SLOTS) if 0 < slots[slot] < len(made) for n in sequence(slots, made, slot)}

    def passed(last: int, facing: int, goes: int) -> bool:
        """Whether step LAST, played on the side FACING, goes on to step GOES now (not one two sides end on, nor one of
        the fallen's)."""
        if last in kept or ends.setdefault(last, facing) != facing:
            return False
        out[last] = jump(goes, made[last])
        return True

    for slot in sorted(loops):
        passed(slots[slot], slot, added[slot])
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
        if made[last][0] == stance[facing][0] and not made[last][3] and not made[last][4]:
            goes = added[facing]
        else:  # a walk's last stride is its end too: a moment on it, for the next square's walk to begin, then the stance
            goes = ends.setdefault((last, facing), len(out))
            if goes == len(out):
                out += [made[last][:1] + bytes((SETTLE, made[last][2] | IDLE)) + made[last][3:], jump(added[facing])]
        there = passed(last, facing, goes)
        if len(played) == 1:  # (never a jump: the game draws the first step of what it starts before it goes on, #1719)
            slots[slot] = goes
        elif not there:  # (a copy of the way to it)
            slots[slot] = len(out)
            out += [made[n] for n in played[:-1]] + [jump(goes)]
    if len(out) > 256:
        raise TooLong(f"{len(out)} steps")
    return struct.pack(f"<{SLOTS}H", *slots) + b"".join(out)


def grounded(script: bytes, picture: bytes) -> bytes:
    """A moving SCRIPT of PICTURE's whose steps name the place both games give a frame without the flag 40h, the middle of
    its last row. They move the figure only for a step that names another place than it has: the jaguar's third frame named
    the one the second had been given, and hung five dots low till the fourth."""
    out = bytearray(script)
    for at in range(2 * SLOTS, len(script) - STEP + 1, STEP):
        if script[at + 2] & IDLE and not script[at + 2] & (FOOT | JUMP):
            width, height = frame_size(picture, script[at])
            out[at + 5:at + 7] = bytes((width // 2, height))
    return bytes(out)


def turn(made: Sequence[bytes], at: int) -> List[int]:
    """The steps of the round that a figure on step AT of the steps MADE goes on in, by number, in the order they are shown (of several
    rounds the first)."""
    seen: List[int] = []
    while at < len(made) and at not in seen:
        seen.append(at)
        at = made[at][0] if made[at][2] & JUMP else at + 1
    return [n for n in seen[seen.index(at):] if not made[n][2] & JUMP] if at in seen else []


def beats(script: bytes, slot: int = EAST) -> List[bytes]:
    """The round of the stance SLOT in SCRIPT, a step at a time (none: it stands still)."""
    made, at = steps(script), struct.unpack_from("<H", script, 2 * slot)[0]
    return [made[n] for n in turn(made, at)] if at < len(made) and made[at][2] & IDLE else []


def rest(made: Sequence[bytes], at: int) -> int:
    """The first step of the stance that a figure on step AT of the steps MADE goes on in."""
    at = min(turn(made, at), default=at)
    while 0 < at < len(made) and made[at - 1][2] & IDLE:
        at -= 1
    return at


def stances(made: Sequence[bytes]) -> List[int]:
    """The first step of each stance that goes on: away, east, toward and west."""
    return sorted({rest(made, n) for n, s in enumerate(made) if s[2] & IDLE})


def facing(made: Sequence[bytes], step: int) -> Optional[int]:
    """Which way a figure at rest on STEP of the steps MADE looks: 0 away, 1 east, 2 toward, 3 west (None: its script has
    no stances that go on)."""
    loops, at = stances(made), rest(made, step)
    return loops.index(at) if len(loops) == 4 and at in loops else None


def jump(to: int, instead: Optional[bytes] = None) -> bytes:
    """The record that goes to step TO (INSTEAD: the game's step in whose place it is)."""
    if to > 255:
        raise TooLong(f"a jump to step {to}")
    if instead is None:
        return bytes((to, 0, JUMP)) + bytes(STEP - 3)
    return bytes((to, instead[1], instead[2] & ~(END | IDLE) | JUMP | THERE)) + instead[3:idlerounds.CHANCE] + b"\0"


def onward(to: int, bits: int, last: bool, calm: int) -> bytes:
    """A jump from one step of a stance to another, TO or by chance one past it (idlerounds.py): it has the flag of a step that goes on,
    all but the LAST of the stance, for the games look back over those to see that a figure is in its stance (stance.asm). CALM: the bits
    left to chance in a fight."""
    made = jump(to)
    return bytes((made[0], calm, made[2] | (0 if last else IDLE), *made[3:idlerounds.CHANCE], bits))


def stood(made: Sequence[bytes]) -> Dict[int, int]:
    """Where a figure at rest on a step of the game's own script goes on in ours, whose steps are MADE: the same steps at
    the same numbers, those of ours after them. {the step a saved game has it on: ours, in the stance's loop}. (Never the
    rest on a walk's last stride before it: that stride's way would be gone once more, #1717.)"""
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
                out[n] = rest(made, s[0])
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
    OBJECT = 0x1A  # (Shattered Lands' object)
    UNBEGUN = 0xFF  # (the step of a thing whose script has not been run)
    MOST, SLOTS, SHOWN, RUNNING, EVERY = 0x140, 64, 0x10, 0x01, 1.0

    def __init__(self, gd, wake: bool):
        self.gd, self.wake, self.next = gd, wake, 0.0
        self.scripts: Dict[int, Dict[int, int]] = {}  # a script that moves: stood's
        self.own: Dict[Tuple[int, int], int] = {}  # Shattered Lands' (picture, the game's script): ours
        self.drawn: Dict[int, Tuple[int, int]] = {}  # an object: the (picture, script) the copy draws it with
        self.still: gff.Chunks = {}  # a copy whose figures stand still
        self.moves: Dict[int, Callable] = {}  # how its figures would move, by their pictures
        self.rounds: Set[int] = set()  # scripts of pictures that play a round of their own, in DOSBox too (arenabox.py)

    def learn(self, objects: gff.Chunks) -> None:
        """The figures of the copy the game reads (OBJECTS)."""
        from . import arenabox
        self.rounds = set() if self.wake else arenabox.scripts(objects)
        self.scripts = {n: goes for (kind, n), data in objects.items() if kind == "SCMD" and (goes := stood(steps(data)))}
        self.own, self.drawn, self.still, self.moves = {}, {}, {}, {}
        if not self.scripts:
            self.still = objects
            self.moves = {figure.wake if self.wake else figure.sl: figure.move
                          for figure in (*people(objects, self.wake), *beasts(objects, self.wake))}
        if self.wake or not self.scripts:
            return
        self.drawn = {n: struct.unpack_from("<HH", data, 12) for (kind, n), data in objects.items()
                      if kind == "OJFF" and len(data) >= 16}
        game = {n: data for (kind, n), data in objects.items() if kind == "SCMD" and n < SCRIPTS}
        ours = {n: objects["SCMD", n] for n in self.scripts if n >= SCRIPTS}
        for picture, script in set(self.drawn.values()):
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
            _, places, loops, *_ = self.moves.get(picture, PARTY)(drawn, game)
            looks = facing(steps(idling(game, places, loops)), step)
        except (ValueError, IndexError, struct.error):  # (not a figure that moves)
            return None
        return struct.unpack_from(f"<{SLOTS}H", game)[TOWARD if looks is None else 8 * looks]

    def update(self) -> int:
        """Each such figure at rest put on our step for the same stance, or on the game's own, its script to be run. How
        many."""
        now = time.monotonic()
        if not self.scripts and not self.still and not self.rounds or now < self.next:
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
            if number in self.rounds:  # (a picture that had no script as the game was saved: never begun)
                ours, goes = number, 0 if step == self.UNBEGUN else None
            elif self.still:
                ours, goes = number, self.settle(picture, number, step, thing[self.FRAME + self.wake])
            else:
                ours = self.own.get((picture, number), number)
                drawn = self.drawn.get(struct.unpack_from("<H", thing, self.OBJECT)[0], (0, 0))
                if ours != number and drawn[0] == picture and drawn[1] != ours:
                    ours = number  # (one that stands still, drawn as another who doesn't: a zombie)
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


def alike(theirs: bytes, made: bytes) -> bool:
    """Whether the script MADE is THEIRS with stances that go on (with_rounds): the same steps, but for those that are jumps now
    and lost only their frame, ours after them, and each slot at its old step or where that one goes on. (A jump alone says too
    little: a stock script of a single still frame was taken for every one of ours, #1822.)"""
    old, new = steps(theirs), steps(made)
    if not old or next((n for n, s in enumerate(new) if s[2] & IDLE), 0) != len(old):
        return False
    if any(a != b and b != jump(b[0], a) for a, b in zip(old, new)):
        return False
    slots = zip(*(struct.unpack_from(f"<{SLOTS}H", script) for script in (theirs, made)))
    return all(was == now or was < len(old) <= now < len(new) and (new[was][2] & JUMP and new[was][0] == now or new[now] == old[was])
               for was, now in slots)


def held(settings: dict) -> bool:
    """Whether the start SETTINGS ask for leaves the figures as the game has them: DOSBox's and DOSBox-X's do, and only
    Dark Sun Recompiled's moves them (Daaki, 2026-12-26). Then neither the program nor the objects have any of this."""
    from . import launch
    return launch.recompiled_now(settings) is None


def patches(wake: bool) -> tuple:
    from .gamepatch import Patch
    return tuple(Patch(f"idle_{at:x}", at, bytes.fromhex(old), bytes.fromhex(new))
                 for at, old, new in STEPPERS[wake] + STANCES[wake] + ORDERS[wake] + STARTS[wake])


def around(away: Loop, toward: Loop, side: Loop) -> Loops:
    return {AWAY: away, EAST: side, TOWARD: toward, WEST: side}


def frames(*numbers: int, wait: int) -> Loop:
    return [(n, wait) for n in numbers]


# ---- new frames, made from the player's own pictures -----------------------------------------------------------------
SIDES = (AWAY, EAST, TOWARD)  # (the stances with pictures of their own, in the order of the new frames)


def standing(sides: Sequence[Rows], breaths: Sequence[Sequence[Rows]], poses: int = idlepeople.POSES,
             bare: Sequence[Optional[Rows]] = ()) -> List[Rows]:
    """The new frames of a person who stands as in SIDES (in the order of SIDES), side by side: the breath's (BREATHS), and the first
    POSES of those it looks about in and shifts its weight (idlepeople.py). BARE: SIDES without what the figure carries, where
    that is known."""
    more = idlepeople.stirring(sides, SIDES.index(EAST), bare) if poses else [[]] * len(sides)
    return [frame for breath_, made in zip(breaths, more) for frame in (*breath_, *made[:poses])]


def stirred(places: Dict[int, Point], stand: Sequence[int], first: int, own: int, pace: idlepeople.Pace, count: int) -> Loops:
    """What a person does while they stand (in the frames STAND, by SIDES), with standing's frames in their picture from FIRST on,
    whose PLACES on the ground this adds: COUNT poses a side. OWN: a number for a pace of their own, a crowd that breathes as one looks wrong."""
    loops: Loops = {}
    each = 2 + count
    for n, (slot, frame) in enumerate(zip(SIDES, stand)):
        (x, y), half = places[frame], first + each * n
        full, poses = half + 1, range(half + 2, half + each)
        places[half], places[full] = (x, y), (x, y + 1)
        places.update({pose: (x + idlepeople.MARGIN, y) for pose in poses})
        loops[slot] = idlepeople.rounds(frame, half, full, poses, own, pace) if count else [
            *idlerounds.held(frame, pace.rest + own % 14), (half, pace.rise), (full, pace.full + own % 17), (half, pace.rise)]
    loops[WEST] = loops[EAST]
    return loops


def breathing(picture: bytes, script: bytes, pace: idlepeople.Pace = idlepeople.ALERT, poses: int = 0
              ) -> Tuple[bytes, Dict[int, Point], Loops]:
    """A person: the chest rises, the head follows, and both sink again, and now and then they look about or shift their weight
    (in as many POSES a side; without any they only breathe)."""
    slots, made = struct.unpack_from(f"<{SLOTS}H", script), steps(script)
    stand = [made[slots[slot]][0] for slot in SIDES]
    sides = [owncolors.restored(art.decode_frame(picture, frame)[2]) for frame in stand]
    breaths = [breath(rows, *stands(rows)) for rows in sides]
    places = feet(script, picture)
    loops = stirred(places, stand, frame_count(picture), len(picture) // 2, pace, poses)
    return with_frames(picture, standing(sides, breaths, poses)), places, loops


def dressed(picture: bytes, script: bytes, pace: idlepeople.Pace = idlepeople.ALERT) -> Tuple[bytes, Dict[int, Point], Loops]:
    """One of the party, whose picture has the new frames already, at its end (sprites.Pictures, as they dress). Without
    the outfits' sources it is the game's own still: made here then, as anybody's."""
    slots, made = struct.unpack_from(f"<{SLOTS}H", script), steps(script)
    stand = [made[slots[slot]][0] for slot in SIDES]
    for poses in (idlepeople.POSES, idlepeople.SUDDEN, idlepeople.FEWER, idlepeople.LOOK):  # (idlepeople.party_poses)
        each = 2 + poses
        first = frame_count(picture) - each * len(SIDES)
        if max(stand) < first and all(frame_size(picture, first + each * n + more) == (width, height + more)
                                      for n, (width, height) in enumerate(frame_size(picture, frame) for frame in stand)
                                      for more in (0, 1)):
            places = feet(script, picture)
            return picture, places, stirred(places, stand, first, sum(picture[:400]), pace, poses)
    return breathing(picture, script, pace, idlepeople.POSES)


PARTY = partial(breathing, poses=idlepeople.POSES)  # (one of the party in a copy without their new frames: the same steps as dressed's)


def breathes(objects: gff.Chunks) -> bool:
    """Whether a copy's OBJECTS have figures that move: its party pictures then need the new frames as they dress."""
    return any(kind == "SCMD" and any(step[2] & IDLE for step in steps(script))
               for (kind, _), script in objects.items())


BEATS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wing-beats.zip")
# How long each drawing of a wing beat is shown: longest with the wings at the bottom and at the top, where they turn
# (the drawings' order: coming down, down and up again, the top, and half down)
BEAT = (5, 5, 6, 5, 4, 4, 6, 6, 5, 5, 4, 4)


@functools.lru_cache(maxsize=1)
def wing_beats() -> dict:
    """The wyvern's wing beat from each side: its own four frames and what is drawn between them, each new dot by its
    place in one of its frames, and where each stands (playtest/idle/wings.py)."""
    with zipfile.ZipFile(BEATS) as z:
        return json.loads(z.read("wyvern.json"))


def flying(picture: bytes, script: bytes, spare: Container[Tuple[str, str]] = ()) -> Tuple[bytes, Dict[int, Point], Loops, bool]:
    """The wyvern: its wings go on beating as in its flight, with drawings between its own four, the body in its place. (On
    its way the lowest dot of each frame is on the ground, so that from the side the body jumps up 12 dots as the wings
    come down and falls 16 as they go up. It rises 3 here, a dot at a time, from every side.) SPARE: drawings left out, by
    side and name; the one before each stays the longer. A picture that isn't the game's own goes round its own frames
    alone."""
    beats, places = wing_beats(), feet(script, picture)
    count, new = frame_count(picture), []
    own = [frame_size(picture, n) for n in range(count)]
    known = own == [tuple(size) for size in beats["frames"]]
    source = [owncolors.restored(art.decode_frame(picture, n)[2]) for n in range(count)] if known else []
    loops: Loops = {}
    for slot, side in ((AWAY, "away"), (EAST, "side"), (TOWARD, "toward")):
        loops[slot], late = [], 0
        for beat, wait in zip(beats[side], BEAT):
            if (side, beat.get("name")) in spare:
                if loops[slot]:
                    loops[slot][-1] = (loops[slot][-1][0], loops[slot][-1][1] + wait)
                else:
                    late += wait  # (the round's last comes before its first)
                continue
            frame = beat.get("frame", count + len(new))
            if "runs" in beat:
                if not known:
                    continue
                width, height = beat["size"]
                rows: Rows = [[None] * width for _ in range(height)]
                for y, x, n, sy, sx, dots in beat["runs"]:
                    rows[y][x:x + dots] = source[n][sy][sx:sx + dots]
                new.append(rows)
            places[frame] = tuple(beat["foot"])
            loops[slot].append((frame, wait if known else 12))
        if known and late:
            loops[slot][-1] = (loops[slot][-1][0], loops[slot][-1][1] + late)
    loops[WEST] = loops[EAST]
    return with_frames(picture, new), places, loops, True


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


def level(rows: Rows, x: int, off: int) -> Tuple[Rows, int]:
    """ROWS widened on one side, till their middle, by which the games place a frame, is OFF dots right of the figure's
    foot, now at X; and where that foot is then."""
    width = len(rows[0])
    left, right = next((left, right) for more in itertools.count() for left, right in ((0, more), (more, 0))
                       if (width + more) // 2 - (x + left) == off)
    return [[None] * left + list(row) + [None] * right for row in rows], x + left


def scorpion(picture: bytes, script: bytes, alone: bool = True) -> Tuple[bytes, Dict[int, Point], Loops]:
    """The mastyrial: the tail leans over, one way and the other, and now and then the claws work after it. ALONE: with
    drawings of the tail alone; Wake's picture has no room for them. (Its standing frames: 0 toward,
    1 away, 2 from the side, 49x53, 49x52 and 58x54 in both games.)"""
    if [frame_size(picture, n) for n in range(3)] != [(49, 53), (49, 52), (58, 54)]:
        raise ValueError("not the mastyrial's own frames")
    e = 2  # the room round them
    toward, away, side = (room(owncolors.restored(art.decode_frame(picture, n)[2]), e) for n in range(3))
    made, tails = [], []
    for way in (-1, 1):  # the tail back and the claws open, the tail over and the claws shut
        rows = moved(toward, lambda x, y: y < 20 + e and x < 38 + e, lambda x, y: (way * (2 if y < 9 + e else 1), 0))
        tails.append(rows)
        rows = moved(rows, lambda x, y: x < 13 + e and y > 40 + e, lambda x, y: (0, -1) if way < 0 else (-1, 0))
        made.append(moved(rows, lambda x, y: x > 35 + e and y > 40 + e, lambda x, y: (1, 0) if way < 0 else (0, -1)))
    for way in (-1, 1):
        rows = moved(away, lambda x, y: y < 10 + e, lambda x, y: (way, 0))
        tails.append(rows)
        rows = moved(rows, lambda x, y: x < 14 + e and y > 8 + e and y < 24 + e, lambda x, y: (-1, 0) if way < 0 else (0, -1))
        made.append(moved(rows, lambda x, y: x > 34 + e and y > 8 + e and y < 24 + e,
                          lambda x, y: (0, -1) if way < 0 else (1, 0)))
    for way in (-1, 1):
        rows = moved(side, lambda x, y: y < 24 + e and x < 24 + e or y < 6 + e and x < 41 + e,
                     lambda x, y: (way * (2 if y < 9 + e else 1), 0))
        tails.append(rows)
        rows = moved(rows, lambda x, y: x > 45 + e and 11 + e < y < 19 + e, lambda x, y: (0, 1 if way < 0 else 0))
        made.append(moved(rows, lambda x, y: x > 38 + e and y > 40 + e, lambda x, y: (0, 1 if way < 0 else -1)))
    places, first = feet(script, picture), frame_count(picture)
    loops = {}
    for i, (slot, frame) in enumerate(((TOWARD, 0), (AWAY, 1), (EAST, 2))):
        back, over = first + 2 * i, first + 2 * i + 1
        x, y = places[frame]
        places[back] = places[over] = (x + e, y + e)
        if alone:
            left, right = back + len(made), over + len(made)
            places[left] = places[right] = (x + e, y + e)
            loops[slot] = idlerounds.Rounds(frame, (
                [(frame, 90), (left, 45), (frame, 60), (right, 45)],
                [(frame, 70), (right, 32), (over, 19), (right, 38), (frame, 80)],
                [(frame, 60), (left, 40), (frame, 99)],
                [(frame, 40), (left, 32), (back, 19), (left, 38), (frame, 50), (right, 40), (frame, 60)]), late=True)
        else:
            loops[slot] = idlerounds.Rounds(frame, (
                [(frame, 80), (back, 32), (frame, 99)], [(frame, 60), (over, 32), (frame, 30), (over, 19), (frame, 90)],
                [(frame, 70), (back, 40), (frame, 40), (over, 40), (frame, 60)], [(frame, 99), (over, 30), (frame, 70)]), late=True)
    loops[WEST] = loops[EAST]
    return with_frames(picture, made + tails if alone else made), places, loops


# How long each drawing of the jaguar's tail is shown as it swings, once round: longest where the tip turns (Shattered
# Lands, and Wake, whose picture has no room for as many: picturelimit.LIMIT). From the front: how many drawings raise the tail,
# how many sway it (the rest let it sink), and how long each is shown.
SWING = ((12, 10, 10, 13, 15, 17, 17, 14, 12, 10, 10, 13, 15, 17, 17, 14), (18, 17, 22, 27, 24, 18, 17, 22, 27, 24))
RAISED = ((8, 6, 9, 15, 10), (4, 6, 18, 15, 17))


def jaguar(picture: bytes, script: bytes) -> Tuple[bytes, Dict[int, Point], Loops]:
    """Draj's jaguar, ours (art/grey-isles/sl/jaguar/idle.chunk, fewer in wr). From behind and from the side the tail swings round, the
    tip after the root, and the ribs rise and then the head. From the front it breathes once; then the tail comes up behind
    it, a dot or two at a time, sways and sinks."""
    from . import isles
    wake = picture != isles.picture("jaguar", "base", False)
    more, first, places = isles.picture("jaguar", "idle", wake), frame_count(picture), feet(script, picture)
    if wake:
        owncolors.paired(more, isles.picture("jaguar", "idle", False))
    drawn = iter(range(first, first + frame_count(more)))
    away, side = (list(itertools.islice(drawn, len(SWING[wake]) - 1)) for _ in range(2))
    ribs, chest_and_head, head, *tail = drawn
    bank, new = isles.bank("jaguar", wake), []
    for n, (x, y) in enumerate(bank["idle"], first):
        stands = 1 if n in away else 2 if n in side else 0
        rows, x = level(owncolors.restored(art.decode_frame(more, n - first)[2]), x, frame_size(picture, stands)[0] // 2 - bank["base"][stands][0])
        new.append(rows)
        places[n] = (x, y)
    ups, swayed, rising, swaying, sinking = RAISED[wake]
    up, sways, down = tail[:ups], tail[ups:ups + swayed], tail[ups + swayed:]
    return with_frames(picture, new), places, around(
        list(zip([1, *away], SWING[wake])),
        [(0, 90), (ribs, 14), (chest_and_head, 60), (head, 14), (0, 70), *frames(*up, wait=rising),
         *frames(*sways, wait=swaying), *frames(*down, wait=sinking)],
        list(zip([2, *side], SWING[wake])))


class Figure(NamedTuple):
    sl: int  # the walking picture's number (0: not in this game)
    wake: int
    move: Callable[[bytes, bytes], tuple]  # (its picture and script) -> its new picture and what idling takes after the script


# Wake draws no picture as large as the wyvern's whole beat makes it (picturelimit.LIMIT). So it goes without these there:
# where the wings move least, and never two one after the other, or the body would rise two dots at once.
SPARE = frozenset((("away", "nearly down"), ("away", "wide"), ("side", "nearly down"), ("side", "nearly up"), ("side", "opening"),
                   ("toward", "nearly down"), ("toward", "sinking")))
FIGURES = (
    Figure(1204, 0, flying),  # the wyvern
    Figure(0, 8602, partial(flying, spare=SPARE)),
    Figure(2159, 8604, scorpion),  # the mastyrial
    Figure(2101, 0, scorpion),  # the black one
    Figure(8600, 8600, jaguar),
)


SCRIPTS = 20000  # (Shattered Lands' scripts are shared by many figures: a moving one gets its own, this and its picture's
# number, which a saved game keeps: the same whatever else moves)


def beasts(objects: gff.Chunks, wake: bool) -> List[Figure]:
    """The figures of OBJECTS that move in a way of their own: FIGURES, Draj's jaguar under the numbers its maps give it too, and
    idlebeasts.py's, idlecrowds.py's and idledrawn.py's."""
    from . import idlebeasts, idlecrowds, idledrawn, isles
    drawn = isles.picture("jaguar", "base", wake)
    return [*FIGURES, *(Figure(n, n, jaguar) for (kind, n), data in sorted(objects.items())
                        if kind == "BMP " and data == drawn and n != 8600),
            *idlebeasts.figures(objects, wake), *idlecrowds.figures(objects, wake), *idledrawn.figures(objects, wake)]


# Everyone else's breath: the size of a person, whose three standing pictures and walk the rule needs. STILL: those that
# don't breathe, by what the game calls them (the dead that walk, Draj's court guards among them, golems, the earth's
# elementals: some are drawn as living people are, #1712, #1713), and by their pictures (Shattered Lands', Wake's) the
# outlines of the unseen, which have no name, and what only a map's own numbers or a spell show: a golem, an earth elemental,
# three of the dead, Mordenkainen's sword and Bigby's fist.
STILL_NAMES = ("zombie", "skelet", "skel.", "golem", "earth elem", "court guard")
STILL = (frozenset((2195, 2197, 2199, 2206, 2403, 2405, 2407, 2409, 2411)), frozenset((2022, 2394, 2536, 2539, 3238, 3954, 3957, 3958, 3959, 4000)))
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


def still_ones(objects: gff.Chunks, wake: bool) -> Set[int]:
    """The objects that don't breathe, by their names."""
    from . import dataitems, game, ravager
    name = dataitems.HEADER.size + (ravager.creature_field(game.CREATURE_NAME) if wake else game.CREATURE_NAME)
    return {obj for (kind, obj), data in objects.items() if kind == "RDFF" and len(data) > name and data[2] == 2
            and any(word in data[name:name + 16].split(b"\0")[0].decode("latin1").lower() for word in STILL_NAMES)}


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
        sizes = [frame_size(picture, n) for n in standing]
        if number in LARGE[wake] or all(w <= widest and h <= tallest for w, h in sizes):
            pace, poses = idlepeople.manner(number, wake)
            move = partial(breathing, pace=pace, poses=poses)
            found.append(Figure(0, number, move) if wake else Figure(number, 0, move))
    return found


def has_drawings(figure: Figure) -> bool:
    """Whether FIGURE stands in drawings made for it (idledrawn.py): it moves whatever it is called, golem or not."""
    from . import idledrawn
    return isinstance(figure.move, partial) and figure.move.func is idledrawn.drawn


def tries(figure: Figure) -> Sequence[Callable[[bytes, bytes], tuple]]:
    """The ways FIGURE can move, the one with the most drawings first: it has the first whose picture its game can draw. (A
    person without room for the poses has one of them, or breathes all the same.)"""
    if isinstance(figure.move, partial) and figure.move.keywords.get("poses"):
        return figure.move, *(partial(figure.move, poses=fewer) for fewer in (idlepeople.SUDDEN, idlepeople.FEWER, idlepeople.LOOK, 0))
    if figure.move is scorpion:
        return scorpion, partial(scorpion, alone=False)
    if has_drawings(figure):
        return [partial(figure.move, most=most) for most in range(figure.move.keywords["most"], 0, -1)]
    return (figure.move,)


def chunks(objects: gff.Chunks, wake: bool, held: bool = False) -> gff.Chunks:
    """For the Loader's copy of the objects' file (OBJECTS: the copy so far; done again when the maps have added theirs).
    HELD: for DOSBox, where the figures stand still: only the numbers of our own scripts, which a game saved in Dark Sun
    Recompiled keeps, each the game's own script."""
    made: gff.Chunks = {}
    moves = {n for (kind, n), data in objects.items() if kind == "SCMD" and any(step[2] & IDLE for step in steps(data))}
    figures, still, drawn = beasts(objects, wake), still_ones(objects, wake), {}
    for (kind, obj), data in objects.items():
        if kind == "OJFF" and len(data) >= 16:
            drawn.setdefault(struct.unpack_from("<H", data, 12)[0], set()).add(obj)
    named = {figure.wake if wake else figure.sl for figure in figures}
    others = [f for f in people(objects, wake) if (f.wake if wake else f.sl) not in named]
    party = [Figure(number, number, partial(dressed, pace=idlepeople.manner(number, wake)[0])) for number in party_pictures(objects, wake)]
    for figure in (*figures, *others, *party):
        number = figure.wake if wake else figure.sl
        held_still = set() if has_drawings(figure) else still
        if not number or ("BMP ", number) not in objects or drawn.get(number) and drawn[number] <= held_still:
            continue
        users: Dict[int, List[int]] = {}  # (the objects drawn with it, by their script)
        for obj in () if wake else sorted(drawn.get(number, set()) - held_still):
            users.setdefault(struct.unpack_from("<H", objects["OJFF", obj], 14)[0], []).append(obj)
        if set(users) <= {number}:  # (a script of its own number: all of the sequel's, and ours in both games)
            users = {number: []}
        for script, theirs in sorted(users.items()):
            if ("SCMD", script) not in objects or script in moves:
                continue
            ours = [n for n in moves.intersection(users) if alike(objects["SCMD", script], objects["SCMD", n])]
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
            for move in tries(figure):
                try:
                    picture, *how = move(objects["BMP ", number], objects["SCMD", script])
                    moving = grounded(idling(objects["SCMD", script], *how), picture)
                except (ValueError, IndexError, struct.error):
                    continue  # (it moves already, or it is drawn some other way)
                if wake and not picturelimit.fits(picture, wake):
                    picture = picturelimit.slimmed(objects, "BMP ", number, picture, moving)
                if picturelimit.fits(picture, wake):
                    break
            else:  # (none, or the game would not draw a picture so large at all: it stands still)
                continue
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
