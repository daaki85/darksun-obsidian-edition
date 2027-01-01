"""The Isles' and Draj's creatures drawn after the books: how each goes on moving while it stands, in drawings of its own
(art/grey-isles/sl/NAME/idle.chunk; idle.py plays them). One movement goes round and comes back to the standing frame: arms
that wave, silt that churns, wings that hold the air, a golem who shifts his weight. Every drawing stands on its foot point
(isles.BLOWS), so a body stays where it is while its arms go out."""

from functools import partial
from typing import Dict, List, NamedTuple, Tuple

from . import art, gff, idle, idlebeasts, idlerounds, isles, owncolors


class Way(NamedTuple):
    """ROUND: 96ths of a second for one time round. RESTS: 96ths it stands before the next, now one and now the other; none:
    it never stops."""
    round: int
    rests: Tuple[int, ...] = ()


WAYS: Dict[str, Way] = {
    "red-horror": Way(190), "black-horror": Way(180), "white-horror": Way(200), "silt-spawn": Way(150),
    "razorwing": Way(150), "wall-walker": Way(170, (60, 150)), "wood-golem": Way(330, (45, 120)), "obsidian-golem": Way(300, (70, 190)),
}
SIDES = (idle.TOWARD, idle.AWAY, idle.EAST)  # (the banks' order; the west is the east turned round)


def picked(all_: int, most: int) -> List[int]:
    """MOST of a round's ALL_ drawings, by number, as evenly round it as they come (the standing frame, 0, is there too)."""
    return sorted({round((all_ + 1) * n / (most + 1)) for n in range(1, most + 1)})


def balanced(rows: idle.Rows, x: int, off: int) -> Tuple[idle.Rows, int]:
    """ROWS, on the foot at X, with room added on one side till the foot is as far (OFF dots) off the middle as the standing
    frame's, both counted twice; and where that foot is then. To the west idle.py turns every drawing round by that one's."""
    more = off - (len(rows[0]) - 2 * x)
    left, right = max(0, -more), max(0, more)
    return [[None] * left + list(row) + [None] * right for row in rows], x + left


def drawn(picture: bytes, script: bytes, name: str, most: int) -> Tuple[bytes, Dict[int, idle.Point], idle.Loops]:
    """NAME with MOST of its drawings from each side: the sequel's pictures have room for some of them alone (picturelimit.LIMIT)."""
    wake = picture != isles.picture(name, "base", False)
    more, points = isles.picture(name, "idle", wake), isles.bank(name, wake)["idle"]
    if wake:
        owncolors.paired(more, isles.picture(name, "idle", False))
    places, first, each = idle.feet(script, picture), idle.frame_count(picture), len(points) // len(SIDES)
    way, new, loops = WAYS[name], [], {}
    for side, slot in enumerate(SIDES):
        shown = picked(each, most)
        frames, off = [(0, side)], idle.frame_size(picture, side)[0] - 2 * places[side][0]
        for n in shown:
            x, y = points[side * each + n - 1]
            rows, x = balanced(owncolors.restored(art.decode_frame(more, side * each + n - 1)[2]), x, off)
            places[first + len(new)] = x, y
            frames.append((n, first + len(new)))
            new.append(rows)
        waits = [round(way.round * (after - n) / (each + 1)) for (n, _), after in zip(frames, [*shown, each + 1])]
        loop = [(frame, wait) for (_, frame), wait in zip(frames, waits)]
        loops[slot] = idlerounds.Rounds(side, tuple([*loop[1:], *idlerounds.held(side, waits[0] + rest)] for rest in way.rests)) if way.rests else loop
    loops[idle.WEST] = loops[idle.EAST]
    return idle.with_frames(picture, new), places, loops


def figures(objects: gff.Chunks, wake: bool) -> List[idle.Figure]:
    """Those of them OBJECTS, a copy with the Isles' figures in it, has."""
    moves = {name: partial(drawn, name=name, most=len(isles.bank(name)["idle"]) // len(SIDES)) for name in WAYS}
    return idlebeasts.figures(objects, wake, (), moves)
