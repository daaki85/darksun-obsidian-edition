"""Computer Control stays as the player set it when an effect on the member ends, in both games.

Two bits of a creature's record (SL's +21h, the sequel's +18h): 20h the computer plays it, 40h the player can't change
that (fear, berserk and the like). An effect of that kind sets both. Its end cleared both, so a member the player had put
under Computer Control stood waiting for orders afterwards. In the sequel it was worse: the end of ANY effect on the
member did it (Protection from Evil's, say). Now the player's setting is kept in bit 10h, which neither game uses, while
the effect holds the member, and put back at its end; an effect of another kind leaves both bits alone. Another effect of
the kind still at work goes on holding the member, as before (Daaki's choice, 2026-12-30).

The effects that hold a member: SL's Berserk 3, Charmed 10, Confused 11 and Afraid 17; the sequel's Berserk 7 and 102,
Controlled 20, Confused 21 and Afraid 35. The games' code for it said the same thing many times over; written shorter it
leaves the room for the two routines (KEEP, BACK), so nothing in the helpers is needed."""

BY_COMPUTER, LOCKED, KEPT = 0x20, 0x40, 0x10

# The setting kept, then the member held (ES:BX the creature)
_KEEP = ("268a47{at} 2460 3c20 7505"  # both bits read: is it on by the player's word?
         "26804f{at}10"               # or byte es:[bx+AT],10h
         "26804f{at}60 c3")           # or byte es:[bx+AT],60h / ret
# ... and put back: 60h off, bit 10h moved to 20h
_BACK = "88c4 258f10 d0e4 08e0 268847{at} c3"

SL = (
    # The effect's end (788C3h; the ending effect [bp+8], the member's effects as they were, a bit each, at [bp-0Ah]): the
    # four's bits less the ending one's; none of the four ending, or another still there: the way out (788F4h)
    ("control_end", 0x788C3, "837e08117415837e080a740f837e08037409837e080b7403e98200f646f802",
     "8b4e08 83f91f 7729"             # mov cx,[bp+8] / cmp cx,1Fh / ja
     "668b46f6 6625080c0200"          # mov eax,[bp-0Ah] / and eax,20C08h
     "660fb3c8 7319"                  # btr eax,ecx / jnc
     "6609c0 7514 eb61"),             # or eax,eax / jnz / jmp 78943h (the member's record, then BACK)
    ("control_back", 0x788E2, "7512f646f704750cf646f6087506f646f708746a", "268a4721" + _BACK + "eb6a"),
    ("control_keep", 0x788FE, "8ec0268b87370c6bc03ac41e651603d8268067219f", _KEEP),
    ("control_put_back", 0x7895B, "26804f2160", "e884ff 9090"),
    ("control_held", 0x7867C, "26804f2160", "e87f02 9090"),
)
WAKE = (
    # The effect's end (82A6Eh): DX how many of the five are still there without the ending one, as the game had it
    ("control_end", 0x82A6E,
     "33d2f646f008740b837e08237405b80100eb0233c00bd0f646ee10740b837e08147405b80100eb0233c00bd0f646f840740b837e0866"
     "7405b80100eb0233c00bd0f646ec80740b",
     "31d2 f646f008 7407 837e0823 7401 42 f646ee10 7407 837e0814 7401 42 f646f840 7407 837e0866 7401 42"
     "f646ec80 7407 837e0807 7401 42 f646ee20 7407 837e0815 7401 42 09d2 eb26"),  # (on to 82ADBh)
    ("control_back", 0x82AB5, "837e08077405b80100eb0233c00bd0f646ee20740b83",
     "268a4718 a840 740d" + _BACK.replace("c3", "") + "c3"),  # (not held: left alone)
    ("control_still_held", 0x82AEA, "8bde", "eb3a"),
    ("control_keep", 0x82AF2, "8ec0268b87340c6bc031c41ec91903d826804f1860", _KEEP),
    ("control_put_back", 0x82B21, "268067189f", "e891ff 9090"),
    ("control_held", 0x826C9, "26804f1860", "e82604 9090"),
)


def patches(wake: bool) -> tuple:
    """The two games' patches (WAKE: the sequel's)."""
    from .gamepatch import Patch
    at = "18" if wake else "21"
    return tuple(Patch(name, offset, bytes.fromhex(was), bytes.fromhex(new.replace("{at}", at)))
                 for name, offset, was, new in (WAKE if wake else SL))
