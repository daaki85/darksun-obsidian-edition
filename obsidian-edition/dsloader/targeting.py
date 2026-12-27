"""Choosing an enemy with Tab in a fight, and attacking it with Enter (DSCLOG's TARGETING).

DSCLOG counts Tab and Shift+Tab (taking them from the game) while the Loader has it on: during a
party member's turn in a fight. The Loader steps through the enemies (rings.enemies), the nearest
to whoever's turn it is first, and tells DSCLOG which is chosen: its ring is drawn brighter, and
Enter then has DSCLOG click on it for the game, the routine finding what is under the pointer
answering with it whatever stands in front.
"""

import math
import struct
from typing import Callable, List, Optional

from . import game

TSR_TARGET_ON, TSR_TAB, TSR_BACK, TSR_TARGET, TSR_ATTACK = 250, 252, 254, 256, 258  # DSCLOG's header
NONE = 0xFFFF
HELD = ("Stuck", "Cannot Move")  # (the effects that hold somebody in place: Shattered Lands' name, the sequel's)
MAP_THINGS, MAP_THING_SIZE, MAP_FEET = 0x6694, 32, 9  # DS: things on the map, their feet (x, y)
POINTER = 0xA133  # DS: the game's pointer, x and y on the screen
CAMERA = 0x1178  # DS: the view's top left on the map
TSR_PAN = 230  # DSCLOG's PAN_X, PAN_Y: the view scrolled by as many pixels
VIEW_W, VIEW_H, VIEW_TOP, VIEW_MARGIN = 320, 200, 30, 24  # (the view; its top has the name box)


def feet(gd, thing: int):
    return struct.unpack("<HH", gd.guest.read(gd.ds * 16 + MAP_THINGS + thing * MAP_THING_SIZE + MAP_FEET, 4))


def by_distance(gd, me: int, enemies: List[int]) -> List[int]:
    """The enemies, the nearest to ME first."""
    mx, my = feet(gd, me)
    return sorted(enemies, key=lambda e: (math.hypot(feet(gd, e)[0] - mx, feet(gd, e)[1] - my), e))


def in_view(gd, thing: int) -> bool:
    x, y = feet(gd, thing)
    cx, cy = struct.unpack("<HH", gd.guest.read(gd.ds * 16 + CAMERA, 4))
    return VIEW_MARGIN <= x - cx <= VIEW_W - VIEW_MARGIN and VIEW_MARGIN + VIEW_TOP <= y - cy <= VIEW_H - VIEW_MARGIN


def in_the_fight(gd, enemies: List[int]) -> List[int]:
    """The ENEMIES that are in this fight: those the game rolled an initiative for, whose tie-break roll then stays for the round (-1:
    none), and any in view, who may have come in the middle of the round. The list of foes is the whole area's: Tab went on to
    guards far off, and to one behind a locked door."""
    if not enemies:
        return []
    index = gd.combatants()
    rolls = gd.initiative(max(index.values()) + 1)
    return [e for e in enemies if e in index and (rolls[index[e]][1] >= 0 or in_view(gd, e))]


def strikes(gd, foe: int) -> bool:
    """Enter strikes the enemy FOE: with the walk or the attack pointer up (the eye looks at it, a spell is
    cast at it), and FOE next to the one whose turn it is when that one is held in place (Stuck)."""
    from . import hover, stealth
    if hover.look(gd).mode not in (hover.WALK, hover.ATTACK):
        return False
    turn = gd.whose_turn()
    held = {n for n, name in game.EFFECT_NAMES.items() if name in HELD}
    if not any(e.owner == turn and e.id in held for e in gd.effects()):
        return True
    me, it = gd.combatant_creature(turn), gd.combatant_creature(foe)
    return me is not None and it is not None and stealth.touching(
        stealth.footprint(gd, turn, me), stealth.footprint(gd, foe, it))


class Targeting:
    def __init__(self):
        self.chosen: Optional[int] = None
        self._seqs: Optional[tuple] = None
        self._on: Optional[bool] = None
        self._turn: Optional[int] = None

    def forget(self) -> None:
        self.__init__()

    @staticmethod
    def _show(gd, tsr_hdr: int, thing: int) -> bool:
        """The view scrolled (by DSCLOG's PAN) to the chosen enemy, when it is out of it (Enter
        clicks on it, so it must be on screen)."""
        if in_view(gd, thing):
            return False
        x, y = feet(gd, thing)
        cx, cy = struct.unpack("<HH", gd.guest.read(gd.ds * 16 + CAMERA, 4))
        dx, dy = x - cx - VIEW_W // 2, y - cy - VIEW_H // 2
        px, py = struct.unpack("<HH", gd.guest.read(tsr_hdr + TSR_PAN, 4))
        gd.guest.write(tsr_hdr + TSR_PAN, struct.pack("<HH", (px + dx) & 0xFFFF, (py + dy) & 0xFFFF))
        return True

    def update(self, gd, tsr_hdr: int, on: bool, enemies: List[int], chance: Optional[Callable[[int, int], str]] = None) -> List[str]:
        """Keep DSCLOG's targeting up; returns lines for the log (an enemy chosen). CHANCE(turn,
        chosen): what the one whose turn it is needs to hit the chosen one, as text for the line
        (hitchance.line; "" or None for nothing)."""
        guest = gd.guest
        turn = gd.whose_turn() if gd.in_combat() else None
        active = bool(on and turn is not None and turn < game.PARTY_SIZE and enemies)
        if active != self._on:
            guest.write(tsr_hdr + TSR_TARGET_ON, struct.pack("<H", int(active)))
            self._on = active
        seqs = struct.unpack("<HH", guest.read(tsr_hdr + TSR_TAB, 4))
        steps = 0
        if self._seqs is not None:
            steps = ((seqs[0] - self._seqs[0]) & 0xFFFF) - ((seqs[1] - self._seqs[1]) & 0xFFFF)
        self._seqs = seqs
        out = []
        if not active or turn != self._turn:
            self.chosen = None  # (a new turn: chosen again)
        self._turn = turn
        order = by_distance(gd, turn, in_the_fight(gd, enemies)) if active and steps else []
        if order:
            if self.chosen in order:
                self.chosen = order[(order.index(self.chosen) + steps) % len(order)]
            else:
                # (the first Tab chooses the nearest, the first Shift+Tab the farthest; the rest of
                # a batch of presses read between two polls step on from there)
                self.chosen = order[(steps - 1) % len(order) if steps > 0 else steps % len(order)]
            self._show(gd, tsr_hdr, self.chosen)
            index = gd.combatant_creature(self.chosen)
            if index is not None:
                rec = gd.creature(index)
                hp = struct.unpack_from("<h", rec, 0)[0] if len(rec) >= 2 else None
                needs = chance(turn, self.chosen) if chance is not None else ""
                out.append(f"Chosen with Tab: {gd.creature_name(index)}" + (f" ({hp} HP)" if hp is not None else "")
                           + (f", {needs}" if needs else "") + (" - Enter attacks it" if strikes(gd, self.chosen) else ""))
        if self.chosen is not None and self.chosen not in enemies:
            self.chosen = None
        guest.write(tsr_hdr + TSR_TARGET, struct.pack("<H", NONE if self.chosen is None else self.chosen))
        return out
