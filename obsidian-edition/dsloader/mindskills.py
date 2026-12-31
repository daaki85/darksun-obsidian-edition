"""The psionicist's proficiencies, learned by its level in both games (Daaki's plan, 2026-12-31; proficiencies.py says how a
check is rolled and who has learned what).

- Meditative Focus, rolled after every rest: every power's score 1 better until the next one, by the kit 2 better in one
  discipline and nothing in another (KIT_FOCUS). What came of it is one bit of the character's sheet (FOCUS_BIT), so a
  game saved between two rests has it still.
- Harness Subconscious, rolled after every rest: a fifth of the most PSP more than the rest gave. It is only written into the
  PSP the creature has now, which the games save, never into the most the sheet says: once spent it is gone, and the next rest
  sets the PSP to the most. The games' PSP by the hour cut whatever was over the most (REGEN: patches), and no longer does.
- Rejuvenation, rolled after a fight by one who is awake: twice the psionicist's level of PSP back, never past the most.
- Power Manipulation, rolled for each power that does damage once its check has worked: a die more for every three levels, and
  5 PSP more. The games go from the check to the damage in one call, with no other power's check between. The helpers know
  only as they work out a power's score and its dice, so the Loader rolls ahead for each member and leaves what comes of it in
  PROF_NEXT's row; the helper takes it, and the Loader says so and rolls the next one.

Books (AD&D 2nd edition): The Complete Psionics Handbook pp. 18-19 (Rejuvenation, Harness Subconscious, Meditative Focus with
Crystal Focus), The Will and the Way pp. 30-31 (Power Manipulation). The levels, the dice and what the kits change are ours."""

import struct
from typing import Callable, Dict, List, Optional, Sequence, Set

from . import game, kits, speciesenemy, vulture
from .proficiencies import CHECKS, FOCUS, HARNESS, MANIPULATION, REJUVENATION, ROWS, Check, _able, _score, change, classes_of, learned

FOCUS_BIT = 1 << 27  # (of the sheet's four bytes, speciesenemy.SHEET_VALUE: 1 while Meditative Focus lasts)
KIT_FOCUS = {  # better scores in psychokinesis, psychometabolism and telepathy (1, 1, 1 with none of these)
    kits.MIND_BENDER: (0, 1, 2), kits.KINETICIST: (2, 1, 0), kits.TITAN_MIND: (1, 2, 0)}
DISCIPLINES = ("psychokinesis", "psychometabolism", "telepathy")
DAMAGES = frozenset((0, 2, 3, 8, 22))  # (the powers that do: Detonate, Project Force, Ballistic Attack, Life Draining, Psychic Crush)
MORE_PSP = 5  # (a fifth of the most, Harness Subconscious)
BACK = 2  # (PSP a level, Rejuvenation)
DICE_LEVELS, MANIP_COST = 3, 5
FAILED = 0x80  # (the row's last byte: a check that failed)
REST_QUIET = 0.1  # (seconds with no other member's healing told, before a rest's rolls are made)


def focus_of(kids: Sequence[int]) -> tuple:
    """What Meditative Focus adds to a power's score, a number for each of DISCIPLINES."""
    return next((KIT_FOCUS[k] for k in kids if k in KIT_FOCUS), (1, 1, 1))


def discipline(power: int) -> int:
    return 0 if power <= kits.PK_LAST else 1 if power < kits.TP_FIRST else 2


def focused(value: int) -> bool:
    """Whether the sheet's four bytes, VALUE, say that Meditative Focus lasts."""
    return value >> speciesenemy.OURS_SHIFT == speciesenemy.OURS and bool(value & FOCUS_BIT)


def with_focus(value: int, lasts: bool) -> int:
    """VALUE with Meditative Focus or without, the species enemy in it kept, the game's own left alone where there's
    nothing to end."""
    if value >> speciesenemy.OURS_SHIFT != speciesenemy.OURS:
        if not lasts:
            return value
        value = speciesenemy.OURS << speciesenemy.OURS_SHIFT
    return value | FOCUS_BIT if lasts else value & ~FOCUS_BIT


def _most(gd, member: int) -> int:
    return struct.unpack_from("<h", gd.sheet(member), vulture.SHEET_MAX_PSP)[0]


def _psp(gd, member: int) -> int:
    return struct.unpack_from("<h", gd.creature(member), game.CREATURE_PSP)[0]


class Mind:
    """The party's psionicists, pass by pass."""

    def __init__(self, d20: Callable[[], int]):
        self._d20 = d20
        self.start()

    def start(self) -> None:
        self._rested: Set[int] = set()  # (those who have rested, till the rolls are made ...)
        self._rested_at: Optional[float] = None  # (... and when the last of them was seen)
        self._next = [self._d20() for _ in range(ROWS)]  # (Power Manipulation's, rolled ahead)
        self._left: Dict[int, int] = {}  # {member: the byte the helper was given for it}

    def rest(self, member: int) -> None:
        """MEMBER has rested: the helper says so for each one a rest heals (not the dead, nor the stunned), even at full hit
        points, and the games set that one's PSP to the most a few instructions later. Told again before the rolls are made,
        it is a later rest, whose PSP and rolls take the place of the earlier one's."""
        self._rested.add(member)
        self._rested_at = None

    @property
    def pending(self) -> bool:
        """Whether a rest's rolls are still to be made: a game saved now would lose them."""
        return bool(self._rested)

    def loaded(self) -> None:
        self._rested, self._rested_at = set(), None

    @staticmethod
    def _knows(gd, member: int) -> Set[str]:
        return set(learned(classes_of(gd, member), gd.kit_ids(member))) if gd.in_party(member) else set()

    def _check(self, gd, member: int, what: str, d20: int) -> Check:
        ability = CHECKS[what][0]
        return Check(what, ability, _score(gd, member, ability), change(what, gd.kit_ids(member)), d20)

    def focus(self, gd, member: int) -> tuple:
        """What Meditative Focus adds to MEMBER's scores now, by discipline."""
        if FOCUS not in self._knows(gd, member) or not focused(speciesenemy.value_of(gd, member)):
            return 0, 0, 0
        return focus_of(gd.kit_ids(member))

    def row(self, gd, member: int) -> bytes:
        """The last four bytes of MEMBER's row of PROF_NEXT."""
        manip = 0
        if MANIPULATION in self._knows(gd, member):
            made = self._check(gd, member, MANIPULATION, self._next[member]).made
            manip = classes_of(gd, member)[game.PSIONICIST] // DICE_LEVELS if made else FAILED
        self._left[member] = manip
        return bytes((*self.focus(gd, member), manip))

    def none(self, member: int) -> None:
        """MEMBER's row is empty: an empty seat, or the switch is off."""
        self._left[member] = 0

    def taken(self, gd, member: int, now: int) -> List[str]:
        """The helper's byte for MEMBER's Power Manipulation is NOW: the line of one taken since it was given, and the next rolled."""
        given = self._left.get(member, 0)
        if not given or now:
            return []
        c = self._check(gd, member, MANIPULATION, self._next[member])
        self._next[member], self._left[member] = self._d20(), 0
        what = "fails" if given == FAILED else f"{given} more damage dice for {MANIP_COST} more PSP"
        return [f"{gd.creature_name(member)} uses {MANIPULATION}: {c.text()} -> {what}"]

    def after_rest(self, gd, now: float, on: bool, allow) -> List[str]:
        """The rolls of a rest, once it has set the PSP."""
        if not self._rested:
            return []
        if self._rested_at is None:
            self._rested_at = now
        if now - self._rested_at < REST_QUIET:
            return []
        rested = self._rested
        self.loaded()
        who = [m for m in range(ROWS) if gd.in_party(m) and len(gd.sheet(m)) >= game.SHEET_SIZE]
        out = []
        for m in who:
            knows = self._knows(gd, m) if on and m in rested else set()
            lasts = False
            if FOCUS in knows:
                c = self._check(gd, m, FOCUS, self._d20())
                lasts = c.made
                out.append(f"{gd.creature_name(m)} uses {FOCUS}: {c.text()} -> "
                           + (f"{focus_text(gd.kit_ids(m))} until the next rest" if lasts else "fails"))
            self._set_focus(gd, m, lasts, allow)
            if HARNESS in knows and _most(gd, m) > 0:
                c = self._check(gd, m, HARNESS, self._d20())
                line = f"{gd.creature_name(m)} uses {HARNESS}: {c.text()} -> "
                if c.made:
                    most = _most(gd, m)
                    psp = min(_psp(gd, m), most) + most // MORE_PSP
                    self._give(gd, m, psp, allow)
                    line += f"wakes with {psp} PSP, {most // MORE_PSP} more than a rest gives"
                else:
                    line += "fails"
                out.append(line)
        return out

    def off(self, gd, allow) -> None:
        """The switch is off: nobody has a focus or PSP over the most, from a rest before it or from a save."""
        for m in range(ROWS):
            if not gd.in_party(m) or len(gd.sheet(m)) < game.SHEET_SIZE:
                continue
            self._set_focus(gd, m, False, allow)
            if _psp(gd, m) > _most(gd, m):
                self._give(gd, m, _most(gd, m), allow)

    @staticmethod
    def _set_focus(gd, member: int, lasts: bool, allow) -> None:
        old = speciesenemy.value_of(gd, member)
        if (new := with_focus(old, lasts)) != old:
            index, = struct.unpack_from("<H", gd.creature(member), game.CREATURE_SHEET_INDEX)
            at = game.table_pointer(gd.guest, gd.ds, game.SHEETS_PTR) + index * game.SHEET_SIZE + speciesenemy.SHEET_VALUE
            allow([(at, 4)])
            gd.guest.write(at, struct.pack("<I", new))

    def after_fight(self, gd, allow) -> List[str]:
        """Rejuvenation, for whoever has spent PSP."""
        out = []
        for m in range(ROWS):
            if REJUVENATION not in self._knows(gd, m) or not _able(gd, m) or _psp(gd, m) >= _most(gd, m):
                continue
            c = self._check(gd, m, REJUVENATION, self._d20())
            line = f"{gd.creature_name(m)} uses {REJUVENATION}: {c.text()} -> "
            if c.made:
                psp = _psp(gd, m)
                got = min(BACK * classes_of(gd, m)[game.PSIONICIST], _most(gd, m) - psp)
                self._give(gd, m, psp + got, allow)
                line += f"{got} PSP back"
            else:
                line += "fails"
            out.append(line)
        return out

    @staticmethod
    def _give(gd, member: int, psp: int, allow) -> None:
        at = game.table_pointer(gd.guest, gd.ds, game.CREATURES_PTR) + member * game.CREATURE_SIZE + game.CREATURE_PSP
        allow([(at, 2)])
        gd.guest.write(at, struct.pack("<h", psp))


def focus_text(kids: Sequence[int]) -> str:
    """What Meditative Focus does with kits KIDS, for the log."""
    better = focus_of(kids)
    if len(set(better)) == 1:
        return f"power scores {better[0]} better"
    return "power scores " + ", ".join(f"{n} better in {name}" for name, n in zip(DISCIPLINES, better) if n)


# The games' PSP by the hour (each 12Ch of the clock 1 back, DSUN.EXE 227E5h, the sequel's 264BFh): "PSP = PSP + n, then no
# more than the most", so Harness Subconscious's went at once. Over the most it stays as it is. In: AX n, DX the PSP,
# ES:BX the creature, CX the member; the same bytes long, a jump over what is left.
REGEN_BYTES = 79


def regen(size: int, sheets: int) -> bytes:
    code = (b"\x92\x01\xC2\x06\x53\x6B\xD9" + bytes((size,))  # xchg ax,dx / add dx,ax / push es / push bx / imul bx,cx,size
            + b"\x03\x1E" + struct.pack("<H", sheets) + b"\x8E\x06" + struct.pack("<H", sheets + 2)  # add bx,[] / mov es,[]
            + b"\x26\x3B\x47\x0C\x7D\x0C"  # cmp ax,es:[bx+0Ch] / jge .keep
            + b"\x26\x3B\x57\x0C\x7E\x08"  # cmp dx,es:[bx+0Ch] / jle .put
            + b"\x26\x8B\x57\x0C\xEB\x02"  # mov dx,es:[bx+0Ch] / jmp .put
            + b"\x89\xC2"  # .keep: mov dx,ax
            + b"\x5B\x07\x26\x89\x57\x02")  # .put: pop bx / pop es / mov es:[bx+2],dx
    left = REGEN_BYTES - len(code) - 2
    return code + bytes((0xEB, left)) + b"\x90" * left


def patches(wake: bool) -> tuple:
    """The games' patches (WAKE: the sequel's): the PSP by the hour; Life Draining's 1d6 through STRENGTH_DICE, which has the
    same code replaced; and Shattered Lands' damage dice as they are counted ("mov ax,dx / imul cx / pop di / add di,ax /
    or si,si", the dice the caster's level adds in AX), which the sequel's DV_DICE already has.
    Two patches for the dice: Recompiled finds a helper's INT only where a patch starts, and in the middle of one it
    ran the site's number as code and lost the stack in the first spell that rolled dice (2026-12-31)."""
    from .gamepatch import MANIP_DICE_SITE, STRENGTH_SITE, Patch, _site
    six = bytes.fromhex("666801000600")
    if wake:
        from .ravager import _site as rav_site
        return (Patch("psp_over_most", 0x2651D, bytes.fromhex(
            "03d08bc16bc0318b1ec91903d8268957028bc16bc0318b1ec91903d8268b47028bd16bd242c41ec51903da263b470c76"
            "1e8bc16bc0428b1ec51903d8268b470c8bd16bd231c41ec91903da26894702"), regen(0x48, 0x19C5)),
                Patch("prof_drain", 0x665E2, six, rav_site(10, 6)))
    return (Patch("psp_over_most", 0x22843, bytes.fromhex(
            "03d08bc16bc03a8b1e651603d8268957028bc16bc03a8b1e651603d8268b47028bd16bd247c41e611603da263b470c7e"
            "1e8bc16bc0478b1e611603d8268b470c8bd16bd23ac41e651603da26894702"), regen(0x47, 0x1661)),
            Patch("prof_dice_room", 0x76E70, bytes.fromhex("8bc2f7e9"), bytes.fromhex("92f7e95f")),
            Patch("prof_dice", 0x76E74, bytes.fromhex("5f03f8"), _site(MANIP_DICE_SITE, 3)),
            Patch("prof_drain", 0x796A6, six, _site(STRENGTH_SITE, 6)))
