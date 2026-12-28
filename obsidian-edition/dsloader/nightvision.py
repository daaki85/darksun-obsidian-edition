"""Night Vision (The Complete Ninja's Handbook's proficiency; Daaki's rule, 2026-12-28), both games: a thief or
ranger of the party who sees in the dark has no penalty for the night (daynight's MOONLIGHT and STARLIGHT) and may shoot, throw and
reach at a target in no light by starlight too.

- A Shinobi, an Assassin, a Shadowblade and a Stalker (KITS), multiclass ones too, always have it.
- Any other thief or ranger, with a kit or none, single or multiclass, rolls when a fight in the dark starts (or as the night
  falls on one): the book's check, a d20 at or under Wisdom less 2 (CHECK), a natural 20 always a failure. Made, their
  eyes have adjusted and it lasts the fight; missed, the night's penalty stays.
- A race with infravision has no penalty to lose, so it doesn't roll and a missed roll can't make it worse off (the
  Rescuer and the Wilderness Avenger are always half-elves). For KITS Night Vision is what counts, whatever the race.

The book's bright light that dazzles adjusted eyes is left out: the one roll stands for it. Magical darkness
(daynight.dark_to_hit) blinds them as anyone.

The helpers know them by the NIGHT_EYES bit of their WORLD_PROFILES byte (worldlights.with_lit), which DARK_HIT and UNSEEN read
(SEES_BY_NIGHT).
"""

import random
from typing import Callable, Dict, List, Optional, Set

from . import daynight, game, kits

KITS = frozenset((kits.ASSASSIN, kits.SHINOBI, kits.SHADOWBLADE, kits.STALKER))
CLASSES = (game.THIEF, *game.RANGER_CLASSES)  # whose others roll
CHECK = -2
DIE = 20
WIS = 4  # in a creature's abilities
FIGHT_OVER = 2.0  # (seconds with no fight on before the next is a new one, as dicelog.FIGHT_OVER: the arena's waves)
LOOK_EVERY = 0.25  # (seconds between looks at the party while neither the fight nor the hour changes)


class NightVision:
    def __init__(self):
        self.eyes: Set[int] = set()  # the members who see in the dark now
        self.rolled: Dict[int, bool] = {}  # {party member: whether its roll this fight was made}
        self._over_since: Optional[float] = None  # (when the fight was first seen to have stopped)
        self._loading = False
        self._seen = None  # (the last look's fight and bits)
        self._look_at = 0.0

    def loading(self, loading: bool) -> None:
        """A game is loading: its fight, if any, is another, and nobody rolls till its records are whole."""
        self._loading = loading
        if loading:
            self.rolled.clear()
            self._over_since = None

    def update(self, gd, bits: int, now: float,
               roll: Callable[[], int] = lambda: random.randint(1, DIE)) -> List[str]:
        """Every pass: who sees in the dark (EYES), BITS daynight.header_bits'. The log's lines of the rolls."""
        fight = gd.in_combat()
        if fight:
            self._over_since = None
        elif self.rolled:
            if self._over_since is None:
                self._over_since = now
            if now - self._over_since >= FIGHT_OVER:
                self.rolled.clear()
        if self._seen == (fight, bits) and now < self._look_at:
            return []
        self._seen, self._look_at = (fight, bits), now + LOOK_EVERY
        eyes: Set[int] = set()
        out = []
        for member in range(game.PARTY_SIZE) if bits & daynight.DN_DARK else ():
            sheet = gd.sheet(member)
            if len(sheet) <= game.SHEET_RACE:
                continue
            if not KITS.isdisjoint(gd.kit_ids(member)):
                eyes.add(member)
                continue
            if sheet[game.SHEET_RACE] not in daynight.NO_INFRAVISION or not gd.class_awake(member, CLASSES):
                continue  # (a human's earlier class asleep doesn't count)
            if fight and not self._loading and member not in self.rolled:
                rec = gd.creature(member)
                if rec[game.CREATURE_STATUS] > 1:  # (down: it rolls if it gets up)
                    continue
                wisdom = rec[game.CREATURE_ABILITIES + WIS]
                need, d20 = min(wisdom + CHECK, DIE - 1), roll()
                self.rolled[member] = d20 <= need
                out.append(f"{gd.creature_name(member)} uses Night Vision: d20 = {d20}, needs {need} or less (WIS {wisdom} - {-CHECK}) -> "
                           + ("sees" if d20 <= need else "can't see") + " in the dark this fight")
            if self.rolled.get(member):
                eyes.add(member)
        self.eyes = eyes
        return out
