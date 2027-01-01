"""A fight's tally, said as it ends: the rounds, the kills, the damage the party dealt and took, and
each member's hits, damage and kills (the readable layout's summary, mock-up G).

It reads the dice log's own lines as they are written (feed): the rounds, the weapon attacks and
their hits' damage, a spell's damage to each creature, the kills. The dice log calls end() when the
fight is over (the game's fight flag down a moment after it was up), and writes what it gives:

    Fight over: 3 rounds, 4 kills; the party dealt 61 damage and took 19
        Seneca: 2 of 2 attacks hit, 30 dealt, 1 kill
        Jenna: 3 of 3 attacks hit, 22 dealt, took 6

The damage is the hit points that went, not what was rolled: a hit's own line only says who struck
(it waits in _hits), and the line of the hit points after it says how many it took ("now 4/18 HP
(-14)", "takes 5 from Poison and 9 from the hit"), or that it took none ("takes none of the 5
damage"). Blows between two party members (one of them charmed) are damage taken, never dealt.

The game sometimes starts the same fight again at round 1 (nobody in sight for a moment): with no
end told between, it is one fight, and the rounds go on. A fight left by loading a game is
forgotten (drop()).

A kill is put to whoever hurt the creature last (a weapon's hit, or the caster of the spell that
hurt it: the cast's record names the caster, cast(), as do a saving throw against the spell and its
attack roll). The death of one who fought beside the party is no kill. A spell's damage counts as the party's only when its caster is a party member (a
monster's spells on its own side are not the party's)."""

import re
from typing import Callable, Dict, List, Optional, Tuple

from .ledger import FIGHT_HEADS, save_source

ROUND = re.compile(r"Rounds? (?P<first>\d+)(?:-(?P<last>\d+))?\b")
ATTACK = re.compile(r"(?P<who>.+?) attacks (?P<target>.+?)(?: from behind| BACKSTAB| unseen)?(?: with .+?)?: d20 = .*"
                    r"-> (?P<result>HIT|miss)(?: \(Cloak of Displacement\))?$")
HIT_FOR = re.compile(r"  (?P<who>.+?) hits (?P<target>.+?) for (?P<n>\d+): ")
TAKES = re.compile(r"  (?P<who>.+?) takes (?P<n>\d+) from (?P<what>.+?)(?:,| \(| and \d+ from the hit|$)")  # (#1140)
AND_HIT = re.compile(r".* and (?P<n>\d+) from the hit(?:,|$)")
NOW = re.compile(r"  (?P<who>.+?) now (?P<hp>-?\d+)(?:/-?\d+)? HP \(-(?P<n>\d+)"
                 r"(?:: \d+ of the (?P<rolled>\d+) rolled)?")
STOPPED = re.compile(r"    .+? on (?P<who>.+?): the blow stopped,")
DODGED = re.compile(r"    (?P<who>.+?) \(a thri-kreen .+?\) tries to dodge a missile: .* -> dodged: no damage$")
NONE_OF = re.compile(r"  (?P<who>.+?) takes none of the (?P<n>\d+) damage: ")
LEFT = re.compile(r", now (?P<hp>-?\d+)(?:/-?\d+)? HP$")
KILLED = re.compile(r"(?P<who>.+) is killed$")
SAVE_VS = re.compile(r".+?'s saving throw vs (?P<what>.+?): ")
SPELL_ATTACK = re.compile(r"(?P<who>.+?)'s (?P<what>.+?) at .+?: (?:touch )?attack d20 = ")


class Member:
    def __init__(self):
        self.attacks = self.hits = self.dealt = self.took = self.kills = 0


class FightTally:
    def __init__(self, is_party: Callable[[str], bool], ally_fell: Callable[[str], bool] = lambda name: False):
        self.is_party = is_party
        self.ally_fell = ally_fell  # (whether the one just killed fought beside the party: a summoned creature, a helper)
        self._reset()

    def _reset(self) -> None:
        self.rounds = 0
        self._before = 0  # (the rounds before the game started the fight again at round 1)
        self._hits: Dict[str, List[Tuple[str, int]]] = {}  # target -> the hits not seen in its HP yet: by whom, rolled
        self.kills = 0
        self.dealt = 0  # (by the whole party, spells too)
        self.took = 0
        self.members: Dict[str, Member] = {}
        self._last_hurt: Dict[str, str] = {}  # creature -> the party member who hurt it last
        self._caster: Dict[str, str] = {}  # spell -> who cast it last (a party member or not)

    def _member(self, name: str) -> Member:
        return self.members.setdefault(name, Member())

    @property
    def started(self) -> bool:
        return self.rounds > 0

    def feed(self, lines: List[str]) -> None:
        for line in lines:
            self._line(line)

    def _line(self, line: str) -> None:
        m = ROUND.match(line)
        if m:
            first = int(m.group("first"))
            if first == 1 and self.rounds > self._before:  # (the same fight, started again: no end was told)
                self._before = self.rounds
            self.rounds = max(self.rounds, self._before + int(m.group("last") or first))
            return
        if not self.started:
            return
        m = ATTACK.match(line)
        if m:
            if self.is_party(m.group("who")):
                member = self._member(m.group("who"))
                member.attacks += 1
                member.hits += m.group("result") == "HIT"
            return
        m = HIT_FOR.match(line)
        if m:
            self._hits.setdefault(m.group("target"), []).append((m.group("who"), int(m.group("n"))))
            return
        m = STOPPED.match(line) or DODGED.match(line)
        if m:
            hits = self._hits.get(m.group("who"))
            if hits:
                hits.pop()  # DiceLog._retire_last_hit cancels the most recent blow
            return
        m = NONE_OF.match(line)
        if m:
            self._took_none(m.group("who"), int(m.group("n")))
            return
        m = NOW.match(line)
        if m:
            self._hits_land(m.group("who"), int(m.group("n")), int(m.group("hp")) <= 0,
                            int(m.group("rolled") or 0))
            return
        m = TAKES.match(line)
        if m:
            who, left = m.group("who"), LEFT.search(line)
            hit = AND_HIT.match(line)
            if hit:
                self._hits_land(who, int(hit.group("n")), False)
            self._hurt(self._caster.get(m.group("what")), who, int(m.group("n")))
            if left and int(left.group("hp")) <= 0:
                self._hits.pop(who, None)
            return
        m = KILLED.match(line)
        if m and not line.startswith(" "):
            who = m.group("who")
            if not self.ally_fell(who) and not self.is_party(who):
                self.kills += 1
                by = self._last_hurt.get(who)
                if by:
                    self._member(by).kills += 1
            return
        m = SAVE_VS.match(line)  # (a spell's caster: named on its targets' saving throws ...)
        if m:
            spell, who, _ = save_source(m.group("what"))
            if who:
                self._caster[re.sub(r" \(.*\)$", "", spell)] = who
            return
        m = SPELL_ATTACK.match(line)  # (... and on its attack roll)
        if m:
            self._caster[m.group("what")] = m.group("who")

    def cast(self, who: str, spell: str) -> None:
        """A spell cast (the dice log's cast record): its damage, said later, is its caster's."""
        if who and who != "?":
            self._caster[spell] = who

    def _took_none(self, target: str, rolled: int) -> None:
        """The hits on TARGET that took nothing, ROLLED in all: one of them, or the first ones together."""
        hits = self._hits.get(target, [])
        one = next((i for i, (_, n) in enumerate(hits) if n == rolled), None)
        if one is not None:
            del hits[one]
            return
        while hits and rolled > 0:
            rolled -= hits.pop(0)[1]

    def _hits_land(self, target: str, lost: int, down: bool, rolled_total: int = 0) -> None:
        """LOST hit points gone from TARGET, put to the hits waiting on it in the order they were struck: each its
        roll at most, and the last of them what is over (a helpless target takes more than the roll). DOWN: the
        hits left over found it down already."""
        hits = self._hits.get(target, [])
        # "7 of the 14 rolled" accounts for all 14, even when the first roll
        # alone exceeds 7. Half damage rounds down on each blow separately.
        # For other reductions split the loss in proportion to the rolls.
        halves = (rolled_total and sum(n for _, n in hits) == rolled_total
                  and sum(n // 2 for _, n in hits) == lost)
        while hits and rolled_total > 0:
            by, rolled = hits.pop(0)
            took = rolled // 2 if halves else lost * min(rolled, rolled_total) // rolled_total
            if took:
                self._hurt(by, target, took)
            lost -= took
            rolled_total -= rolled
        if hits and lost > 0 and not down:
            # Only the blows this loss comes nearest to: a point more than the first roll is not the start of the next (#1955)
            sums = [sum(n for _, n in hits[:i + 1]) for i in range(len(hits))]
            near = min(range(len(hits)), key=lambda i: abs(sums[i] - lost))
            later, hits = hits[near + 1:], hits[:near + 1]
        else:
            later = []
        while hits and lost > 0:
            by, rolled = hits.pop(0)
            took = min(rolled, lost) if hits else lost
            self._hurt(by, target, took)
            lost -= took
        if lost > 0:  # (no hit was told: a wall, a fall)
            self._hurt(None, target, lost)
        hits += later
        if down or not hits:
            self._hits.pop(target, None)
        else:
            self._hits[target] = hits

    def drop(self) -> None:
        """The fight forgotten, with nothing said: a game was loaded in the middle of it."""
        self._reset()

    def _hurt(self, by: Optional[str], target: str, n: int) -> None:
        if self.is_party(target):
            self.took += n
            self._member(target).took += n
        elif by is not None and self.is_party(by):
            self.dealt += n
            self._member(by).dealt += n
            self._last_hurt[target] = by
        elif by is not None:
            self._last_hurt.pop(target, None)  # (a monster hurt it last: its kill no member's)

    def end(self, lost: bool = False) -> List[str]:
        """The tally's lines, and the tally started afresh (nothing if no round was seen). LOST: the whole party down."""
        if not self.started:
            return []
        rounds = f"{self.rounds} round{'s' if self.rounds != 1 else ''}"
        kills = f"{self.kills} kill{'s' if self.kills != 1 else ''}"
        out = [f"{FIGHT_HEADS[lost]}: {rounds}, {kills}; the party dealt {self.dealt} damage and took {self.took}"]
        for name, m in self.members.items():
            parts = []
            if m.attacks:
                parts.append(f"{m.hits} of {m.attacks} attacks hit")
            if m.dealt:
                parts.append(f"{m.dealt} dealt")
            if m.kills:
                parts.append(f"{m.kills} kill{'s' if m.kills != 1 else ''}")
            if m.took:
                parts.append(f"took {m.took}")
            if parts:
                out.append(f"    {name}: " + ", ".join(parts))
        self._reset()
        return out
