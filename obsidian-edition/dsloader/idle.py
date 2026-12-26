"""Figures that move while they stand (an experiment: nothing here is in a release).

A figure's animation is a script (SCMD): 36 slots, each naming the 8-byte step its sequence starts at. A standing figure
is held on one step with flag 2, which also clears the "animating" bit of its map thing. The games' own sleepers loop
(flag 1, back to a step), but a loop keeps that bit set, and a blow waits for the attacker's script to end: a looping
stance would stop the fight for good.

So both programs' step routine is written shorter in its own place (playtest/idle/stepper.asm), with room for one thing
more: a figure at rest on a step with flag 8, a bit neither game uses, goes on to the next step once its wait is over.
Such a step is an end step too, so the bit stays clear and every wait in the game sees a figure at rest. It moves only
in view or nearly (no picture is loaded for a figure nobody sees) and not with the animations turned off (the A key).

LOOPS names what moves. The stance slots go to the loops, added past the script's own steps, and the held step at the
end of a walk or a blow becomes a jump there. The steps' own numbers stay, so a saved game's fit either script."""

import struct
from typing import Dict, List, NamedTuple, Sequence, Tuple

from . import gff

SLOTS, STEP = 36, 8
JUMP, END, MIRROR, FIGHTING, FOOT, IDLE = 0x01, 0x02, 0x04, 0x20, 0x40, 0x08
AWAY, EAST, TOWARD, WEST = 0, 8, 16, 24  # the four stances' slots
FALLEN = 32  # (this slot and those past it aren't stances)
Loop = Sequence[Tuple[int, int]]  # (frame of the walking picture, wait in 96ths of a second; above 99, ten times that)

# (file offset, the games' bytes, ours: made by playtest/idle/build.py from stepper.asm)
SL_STEPPER = (
    (0x25723, "807c1463761d8a4414b4006bc00a660fbfc0668b541c6603d0663b16d611761de91b028a4414b400660fbfc0668b541c6603d0663b16d6117603e90102",
     "660fb644143c637604666bc00a6603441c663b06d6110f872402eb218b44032b460605e0003d0003770c8b44052b46080590003de801c3909090909090"),
    (0x2576F, "e9ef01",      "e9b600"),
    (0x257EF, "8a4c178ac1b400c1e0038b5c156bdb098b9755648b9f536403d88956fa895ef88ac1b4008b5c156bdb093b8757647c178b5e0e6bdb03b872398ec0268a87360cb0008024feb1008ac1b400c1e0038b5c156bdb098b9755648b9f536403d88956fa895ef8",
     "e80e007c078024fec6441700e8dc00eb538a4417b4006b5c15093b875764c39090909090909090909090909090909090909090909090907239833eac11007420837c15007c1ae8c8ff7d15e802ff7710e8980026f64702087406e87a00e923ffe90f0190"),
    (0x258B2, "c45ef8268a4702b400a9020075278a4417fec08844178ac88ac1b400c1e0038b5c156bdb098b9755648b9f536403d88956fa895ef8c45ef826f6470201740b268a07884417eb03",
     "c45ef826f64702027505e80700eb3be80800eb36fe4417e80e0026f64702017406268a07884417c38a4417b400c1e0036b5c1509038753648946f88b8755648946fac45ef8c390"),
)
WAKE_STEPPER = (
    (0x29884, "807d1563761d8a4515b4006bc00a660fbfc0668b551d6603d0663b165e14761de94d028a4515b400660fbfc0668b551d6603d0663b165e147603e93302",
     "660fb645153c637604666bc00a6603451d663b065e140f875602eb218b45032b460605e0003d0003770c8b45052b46080590003de801c3909090909090"),
    (0x298D0, "e92102",      "e9d200"),
    (0x2996C, "8a4d188ac1b400c1e0038b5d166bdb098b977c658b9f7a6503d88956fa895ef88ac1b4008b5d166bdb093b877e657c178b5e0e6bdb03b8493f8ec0268a87330cb0008025feb1008ac1b400c1e0038b5d166bdb098b977c658b9f7a6503d88956fa895ef8",
     "e80e007c078025fec6451800e8e100eb538a4518b4006b5d16093b877e65c3909090909090909090909090909090909090909090909090493f803e3714007420837d16007c1ae8c8ff7d15e8e6fe7710e89d0026f64702087406e87f00e907ffe9250190"),
    (0x29A34, "c45ef8268a4702b400a9020075278a4518fec08845188ac88ac1b400c1e0038b5d166bdb098b977c658b9f7a6503d88956fa895ef8c45ef826f6470201740b268a07884518eb03",
     "c45ef826f64702027505e80700eb3be80800eb36fe4518e80e0026f64702017406268a07884518c38a4518b400c1e0036b5d160903877a658946f88b877c658946fac45ef8c390"),
)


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


def idling(script: bytes, picture: bytes, loops: Dict[int, Loop]) -> bytes:
    """SCRIPT with its stances in LOOPS ({slot: frames of PICTURE and their waits}) going on while the figure stands."""
    slots, made = list(struct.unpack_from(f"<{SLOTS}H", script)), steps(script)
    stance = {slot: made[slots[slot]] for slot in loops}
    if any(not s[2] & END or s[3] or s[4] for s in stance.values()):
        raise ValueError("a stance that isn't one held step")
    starts, out, added = set(slots), list(made), {}
    for slot, loop in loops.items():
        added[slot] = len(out)
        for frame, wait in loop:
            offset, = struct.unpack_from("<I", picture, 6 + 4 * frame)
            width, height = struct.unpack_from("<HH", picture, offset)
            flags = stance[slot][2] & (MIRROR | FOOT) | END | IDLE
            out.append(bytes((frame, wait, flags, 0, 0, width // 2, height, 0)))
        out.append(bytes((added[slot], 0, JUMP, 0, 0, 0, 0, 0)))
    if len(out) > 256:
        raise ValueError(f"{len(out)} steps: a figure's step is one byte")
    for slot in range(FALLEN):
        facing = slot // 8 * 8
        if facing not in loops or slots[slot] >= len(made) or slot != facing and not slots[slot]:
            continue
        played = sequence(slots, made, slot)
        last = made[played[-1]]
        if last[0] != stance[facing][0] or last[2] != stance[facing][2] or last[3] or last[4]:
            continue  # (it ends on something else than the stance)
        if len(played) == 1:
            slots[slot] = added[facing]
        elif played[-1] not in starts:
            out[played[-1]] = bytes((added[facing], 0, JUMP, 0, 0, 0, 0, 0))
    return struct.pack(f"<{SLOTS}H", *slots) + b"".join(out)


def patches(wake: bool) -> tuple:
    from .gamepatch import Patch
    return tuple(Patch(f"idle_{at:x}", at, bytes.fromhex(old), bytes.fromhex(new))
                 for at, old, new in (WAKE_STEPPER if wake else SL_STEPPER))


class Figure(NamedTuple):
    sl: int  # the walking picture's number (0: not in this game)
    wake: int
    loops: Dict[int, Loop]


def around(away: Loop, toward: Loop, side: Loop) -> Dict[int, Loop]:
    return {AWAY: away, EAST: side, TOWARD: toward, WEST: side}


def frames(*numbers: int, wait: int) -> Loop:
    return [(n, wait) for n in numbers]


FIGURES = {
    # its own flight, a little slower than on the move (7)
    "wyvern": Figure(1204, 8602, around(frames(7, 8, 9, 10, wait=10), frames(3, 4, 5, 6, wait=10),
                                        frames(11, 12, 13, 14, wait=10))),
}
SCRIPTS = 8620  # (Shattered Lands' scripts are shared by many figures: a moving one gets its own, from here on)


def chunks(objects: gff.Chunks, wake: bool) -> gff.Chunks:
    """For the Loader's copy of the objects' file (OBJECTS: the copy so far)."""
    made: gff.Chunks = {}
    for i, figure in enumerate(FIGURES.values()):
        number = figure.wake if wake else figure.sl
        if not number or ("BMP ", number) not in objects:
            continue
        picture = objects["BMP ", number]
        if wake:
            made["SCMD", number] = idling(objects["SCMD", number], picture, figure.loops)
            continue
        for (kind, obj), data in objects.items():  # (the objects drawn with it)
            if kind == "OJFF" and len(data) >= 16 and struct.unpack_from("<H", data, 12)[0] == number:
                script, = struct.unpack_from("<H", data, 14)
                made["SCMD", SCRIPTS + i] = idling(objects["SCMD", script], picture, figure.loops)
                made["OJFF", obj] = data[:14] + struct.pack("<H", SCRIPTS + i) + data[16:]
    return made
