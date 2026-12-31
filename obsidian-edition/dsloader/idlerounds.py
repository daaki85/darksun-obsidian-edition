"""How a figure goes on moving while it stands (idle.py): by chance, so that two of a kind side by side don't move as one.

All that come to rest at the same moment (everyone, as a place is entered) start on the same step, and two with one picture would
go round in step for good. So each stance begins with a moment's stand and a jump to one of several places, which the game picks by
the clock and the figure's own place in its list (CHANCE: the last byte of a jump, 0 in all of the games' own; stepper.asm). The
first jump goes to any of sixteen places or so, in one of the rounds or partway into it; those after it, to the start of a round (Rounds.late)."""

from typing import Callable, List, NamedTuple, Sequence, Tuple, Union

Loop = Sequence[Tuple[int, int]]  # (frame of the walking picture, wait in 96ths of a second; above 99, ten times that)

CHANCE = 7  # (the byte of a jump that says which bits of its goal are left to chance)
ARRIVED = 10  # the shortest wait of ours (a shorter one is a stance of the games' own: stepper.asm's "unloaded")
SETTLED = 48  # the stand before the first round, for one that rests at all: who stops for a moment on the way just stands
REST = 40  # (a wait as long as this is a rest, which may be longer or shorter; a loop without one is a flight or the like)
LONGEST = 99
ROOM = 8  # steps: a short round and the jump at its end
PLACES = 4  # the fewest steps of a round: as many places to begin at


class Rounds(NamedTuple):
    """Several things a figure does as it stands, one after another as chance has it. FIRST: the frame it comes to rest on.
    LATE: a round may begin at its second step too, so that twins who pick the same one part all the same half of the time.
    LOOKS: the head turns in the second half of the rounds, and those are left out in a fight."""
    first: int
    rounds: Tuple[Loop, ...]  # (two, or four of fewer than ROOM steps)
    late: bool = False
    looks: bool = False


def held(frame: int, ticks: float) -> Loop:
    """FRAME for TICKS 96ths of a second: a step's wait goes to LONGEST (one above counts ten times), so a longer one is several."""
    ticks, out = max(ARRIVED, round(ticks)), []
    while ticks > LONGEST:
        out.append((frame, min(LONGEST, ticks - ARRIVED)))
        ticks -= out[-1][1]
    return [*out, (frame, ticks)]


def varied(loop: Loop) -> Rounds:
    """LOOP with its longest rest now longer and now shorter."""
    at = max(range(len(loop)), key=lambda n: loop[n][1])
    frame, wait = loop[at]
    ways = [[*loop[:at], *held(frame, wait * by), *loop[at + 1:]] for by in (1, 1.5, .7, 2.1)]
    if max(map(len, ways)) >= ROOM:
        ways = [ways[2], ways[3]]
    return Rounds(loop[0][0], tuple(ways))


def places(loop: Loop) -> int:
    """The bits that go to any step of LOOP, or to as many of its first ones as bits can."""
    return (1 << len(loop).bit_length() - 1) - 1


def parted(loop: Loop) -> Loop:
    """LOOP in PLACES steps or more: its longest waits in two."""
    loop = list(loop)
    while len(loop) < PLACES:
        at = max(range(len(loop)), key=lambda n: loop[n][1])
        frame, wait = loop[at]
        loop[at:at + 1] = [(frame, wait - wait // 2), (frame, wait // 2)]
    return loop


def laid(loop: Union[Loop, Rounds], at: int, step: Callable[[int, int], bytes], jump: Callable[[int, int, bool, int], bytes],
         most: int = 4) -> List[bytes]:
    """The steps of a stance that goes on with LOOP, the first of them at AT. STEP makes the step of a frame and its wait, JUMP
    the record that goes to a step (the bits left to chance, whether it is the stance's last, the bits left to it in a fight). MOST: how many of its rounds there
    is room for."""
    calm = 0xFF

    def choose(bits: int, last: bool = False) -> bytes:
        return jump(at + 2, bits, last, bits & calm)
    if not isinstance(loop, Rounds):
        if max(wait for _, wait in loop) < REST or len(loop) > 2 * ROOM - 3:  # (always the same round: only where it begins varies)
            return [step(loop[0][0], ARRIVED), choose(places(loop)), *(step(*one) for one in loop), choose(0, last=True)]
        loop = varied(loop)
    chosen = loop.rounds[::2] if loop.looks and most < len(loop.rounds) else loop.rounds[:most]  # (of two, one that looks)
    rounds = [parted(one) for one in chosen]
    room = ROOM if max(map(len, rounds)) < ROOM else 2 * ROOM
    starts = (len(rounds) - 1) * room
    if loop.looks:
        calm ^= len(rounds) // 2 * room
    again = choose(starts + loop.late)
    out = [step(loop.first, SETTLED), choose(starts + places(min(rounds, key=len)))]
    for one in rounds:
        out += ([step(*each) for each in one] + [again] * room)[:room]
    return [*out[:-1], choose(starts + loop.late, last=True)]


def plain(loop: Union[Loop, Rounds]) -> Loop:
    """The one round LOOP is, or begins with, for a script without the room for more."""
    return loop.rounds[0] if isinstance(loop, Rounds) else loop
