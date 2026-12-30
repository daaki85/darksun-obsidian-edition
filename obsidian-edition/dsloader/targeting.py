"""Choosing an enemy with Tab in a fight, and attacking it with Enter (DSCLOG's TARGETING).

DSCLOG counts Tab and Shift+Tab (taking them from the game) while the Loader has it on: during a
party member's turn in a fight. The Loader steps through the enemies (rings.enemies), the nearest
to whoever's turn it is first, and tells DSCLOG which is chosen: its ring is drawn brighter, and
Enter then has DSCLOG click on it for the game, the routine finding what is under the pointer
answering with it whatever stands in front.

When Enter, or a click with the attack pointer, does nothing at all, the log says why (silent): the game
only leaves the walk arrow up, or a barred sword.

A foe in a corridor with a friend before it had Enter send the member the long way round, 25 squares, and the turn was gone
(2026-12-28; a click does the same, as the game has it). TARGET_ON is ASK_FIRST then: DSCLOG counts Enter and clicks on
nothing, the log says why, and Enter once more goes.
"""

import math
import struct
import time
from typing import Callable, List, Optional, Tuple

from . import game

TSR_TARGET_ON, TSR_TAB, TSR_BACK, TSR_TARGET, TSR_ATTACK = 250, 252, 254, 256, 258  # DSCLOG's header
NONE = 0xFFFF
OFF, ON, ASK_FIRST = 0, 1, 2  # TARGET_ON's
ROUND = 60  # points of movement (10 a square): a way to a foe longer than the straight one by as much is the long way round
WHOLE_MAP = 3000  # (points no way across an area takes)
HELD = ("Stuck", "Cannot Move")  # (the effects that hold somebody in place: Shattered Lands' name, the sequel's)
BARRED = ("No Attack", "No Attacks")  # (... and that take their blows and shots: Raise Dead's, till a rest)
MAP_THINGS, MAP_THING_SIZE, MAP_FEET = 0x6694, 32, 9  # DS: things on the map, their feet (x, y)
POINTER = 0xA133  # DS: the game's pointer, x and y on the screen
CAMERA = 0x1178  # DS: the view's top left on the map
TSR_PAN = 230  # DSCLOG's PAN_X, PAN_Y: the view scrolled by as many pixels
QUIET = 1.2  # seconds after Enter with nothing changed on the map: it did nothing ...
PASSES = 8  # ... once the map's main loop has run this often too (a blow comes in its first or second pass, however busy the computer)
SETTLED = 3.0  # seconds since the last blow or step, for the attack pointer turned to the walk arrow to mean a click that did nothing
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


def _has(gd, thing: int, names: Tuple[str, ...]) -> bool:
    numbers = {n for n, name in game.EFFECT_NAMES.items() if name in names}
    return any(e.owner == thing and e.id in numbers for e in gd.effects())


def is_held(gd, thing: int) -> bool:
    return _has(gd, thing, HELD)


def is_barred(gd, thing: int) -> bool:
    return _has(gd, thing, BARRED)


def as_it_stands(gd, *things: int) -> tuple:
    """What a blow, a step or a shot changes of THINGS: where they stand and their creature records."""
    out = []
    for thing in things:
        index = gd.combatant_creature(thing)
        out.append((feet(gd, thing), None if index is None else gd.creature(index)))
    return tuple(out)


def silent(gd, me: int, foe: int, mode: int, shoots: bool) -> str:
    """Why the blow at FOE that ME was told to strike did nothing, for the log. SHOOTS: ME's missile weapon reaches FOE."""
    from . import deathrules, hover
    i, j = gd.combatant_creature(me), gd.combatant_creature(foe)
    if i is None or j is None:
        return ""
    who, whom = gd.creature_name(i), gd.creature_name(j)
    if is_barred(gd, me):
        return f"{who} can't attack" + (" until a rest, Heal or Free Action" if deathrules.weak(gd, me) else "")
    if is_held(gd, me):
        if shoots and mode != hover.ATTACK:
            return f"{who} can't move. To shoot, right-click until you have the attack pointer"
        if shoots:
            return f"{who} has no clear shot at {whom}"
        return f"{who} can't move, and {whom} is out of reach"
    if mode == hover.ATTACK and shoots:
        return f"{who} has no clear shot at {whom}"
    return f"{who} can't reach {whom} this turn" + (". To shoot, right-click until you have the attack pointer" if shoots else "")


def long_way_round(gd, me: int, foe: int, walk_map: bytes, at: tuple) -> bool:
    """ME, at AT (squares.mover's column, row and points left), gets beside FOE only by a way that is ROUND or more
    longer than the straight one, and not this turn."""
    from . import squares, stealth
    i, j = gd.combatant_creature(me), gd.combatant_creature(foe)
    col, row, points = at
    if i is None or j is None or points < squares.STRAIGHT:
        return False
    x0, y0, x1, y1 = stealth.footprint(gd, foe, j)
    beside = [(x, y) for x in range(x0 - 1, x1 + 2) for y in range(y0 - 1, y1 + 2)]
    if (col, row) in beside or stealth.touching(stealth.footprint(gd, me, i), (x0, y0, x1, y1)):
        return False
    ways = squares.costs(walk_map, col, row, WHOLE_MAP)
    way = min((ways[place] for place in beside if place in ways), default=None)
    across, down = (max(low - 1 - now, now - high - 1, 0) for now, low, high in ((col, x0, x1), (row, y0, y1)))
    straight = squares.STRAIGHT * abs(across - down) + squares.DIAGONAL * min(across, down)
    return way is not None and way > points and way - straight >= ROUND


def strikes(gd, foe: int) -> bool:
    """Enter strikes the enemy FOE: with the walk or the attack pointer up (the eye looks at it, a spell is
    cast at it), and FOE next to the one whose turn it is when that one is held in place (Stuck)."""
    from . import hover, stealth
    if hover.look(gd).mode not in (hover.WALK, hover.ATTACK):
        return False
    turn = gd.whose_turn()
    if not is_held(gd, turn):
        return True
    me, it = gd.combatant_creature(turn), gd.combatant_creature(foe)
    return me is not None and it is not None and stealth.touching(
        stealth.footprint(gd, turn, me), stealth.footprint(gd, foe, it))


class Targeting:
    def __init__(self):
        self.chosen: Optional[int] = None
        self._seqs: Optional[tuple] = None
        self._on: Optional[int] = None
        self._turn: Optional[int] = None
        self._attacks: Optional[int] = None  # (DSCLOG's count of Enters)
        self._mode: Optional[int] = None  # (the pointer, and the enemy under it, a moment ago)
        self._under: Optional[int] = None
        self._stood: tuple = ()  # (as_it_stands of the one whose turn it is, and when that last changed)
        self._changed = 0.0
        self._round: tuple = (None, False)  # (what long_way_round was last asked, and its answer)
        self._told: Optional[tuple] = None  # (who was told of the long way round to whom: Enter goes now)
        self._struck: Optional[tuple] = None  # (a blow asked for, none seen yet: when, the pass, who, whom, the pointer, as_it_stands)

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

    def _asks_first(self, gd, turn: Optional[int]) -> bool:
        """Enter on the chosen enemy tells of the long way round before it goes there."""
        from . import squares
        if self.chosen is None or turn is None or self._told == (turn, self.chosen):
            return False
        at, walk_map = squares.mover(gd), squares.walk_map(gd)
        if at is None or len(walk_map) < squares.MAP_W * squares.MAP_H:
            return False
        asked = turn, self.chosen, at, walk_map
        if self._round[0] != asked:
            self._round = asked, long_way_round(gd, turn, self.chosen, walk_map, at)
        return self._round[1]

    def _nothing_came(self, gd, tsr_hdr: int, turn: Optional[int], enemies: List[int], now: float,
                      shoots: Optional[Callable[[int, int], bool]]) -> List[str]:
        """The line for a blow that did nothing: Enter on the chosen enemy, or a click with the attack pointer on an enemy with no
        way to it (the game then puts the walk arrow up, and nothing else), with no step or blow QUIET seconds and PASSES later, and no
        window up then."""
        from . import hover
        seq, passes = struct.unpack("<HH", gd.guest.read(tsr_hdr + TSR_ATTACK, 4))  # (TSR_MAIN_TICKS comes next)
        entered, self._attacks = self._attacks is not None and seq != self._attacks, seq
        if turn is None or turn >= game.PARTY_SIZE or turn != self._turn:
            self._struck, self._mode, self._stood = None, None, ()
            return []
        seen = hover.look(gd)
        if entered and self.chosen is not None and self._on == ASK_FIRST:
            self._told, self._mode = (turn, self.chosen), None
            who, whom = (gd.creature_name(gd.combatant_creature(thing)) for thing in (turn, self.chosen))
            return [f"{who} can only reach {whom} the long way round, and not this turn. Press Enter again to set out"]
        stood = as_it_stands(gd, turn)
        if stood != self._stood:
            self._stood, self._changed = stood, now
        if entered and self.chosen is not None:
            foe = self.chosen
        elif (self._mode, seen.mode) == (hover.ATTACK, hover.WALK) and now - self._changed > SETTLED:
            foe = self._under
        else:
            foe = None
        if foe is not None and (entered or seen.on_map and self._struck is None):
            self._struck = now, passes, turn, foe, self._mode or seen.mode, as_it_stands(gd, turn, foe)
        self._mode, self._under = seen.mode, hover.target(gd, seen, enemies)
        if self._struck is None:
            return []
        at, from_pass, me, foe, mode, before = self._struck
        if seen.mode == hover.LOOK or as_it_stands(gd, me, foe) != before:
            self._struck = None
        elif now - at > QUIET and (passes - from_pass) & 0xFFFF >= PASSES:
            self._struck = None
            if not seen.on_map:  # (a window came. One gone by now is the game's NO PATH FROM HERE, up for a moment: issue 1946)
                return []
            line = silent(gd, me, foe, mode, shoots is not None and shoots(me, foe))
            return [line] if line else []
        return []

    def update(self, gd, tsr_hdr: int, on: bool, enemies: List[int], chance: Optional[Callable[[int, int], str]] = None,
               shoots: Optional[Callable[[int, int], bool]] = None, now: Optional[float] = None) -> List[str]:
        """Keep DSCLOG's targeting up; returns lines for the log (an enemy chosen, a blow that did nothing). CHANCE(turn,
        chosen): what the one whose turn it is needs to hit the chosen one, as text for the line
        (hitchance.line; "" or None for nothing); SHOOTS(turn, chosen): its missile weapon reaches it."""
        guest = gd.guest
        turn = gd.whose_turn() if gd.in_combat() else None
        active = bool(on and turn is not None and turn < game.PARTY_SIZE and enemies)
        seqs = struct.unpack("<HH", guest.read(tsr_hdr + TSR_TAB, 4))
        steps = 0
        if self._seqs is not None:
            steps = ((seqs[0] - self._seqs[0]) & 0xFFFF) - ((seqs[1] - self._seqs[1]) & 0xFFFF)
        self._seqs = seqs
        out = self._nothing_came(gd, tsr_hdr, turn if active else None, enemies, time.monotonic() if now is None else now, shoots)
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
                           + (f", {needs}" if needs else "") + (" - Enter attacks it" if strikes(gd, self.chosen) and not is_barred(gd, turn) else ""))
        if self.chosen is not None and self.chosen not in enemies:
            self.chosen = None
        if turn != (self._told or (turn,))[0]:
            self._told = None
        state = OFF if not active else ASK_FIRST if self._asks_first(gd, turn) else ON
        if state != self._on:
            guest.write(tsr_hdr + TSR_TARGET_ON, struct.pack("<H", state))
            self._on = state
        guest.write(tsr_hdr + TSR_TARGET, struct.pack("<H", NONE if self.chosen is None else self.chosen))
        return out
