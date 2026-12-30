"""Blows the games' scripts turn away: the arena's Announcer behind his ward and Dagolar's mirror in Shattered Lands, an iron
gate and the Elder Brain's barrier in Wake of the Ravager.

The game rolls the attack and its damage as any other, and the script of the thing attacked only shows a message. So the log
said "Finster hits Announcer for 6", and nothing of what became of it (issue 1930). The message tells it here, whether it comes
after the damage or, as with the second missile of a volley, before."""

from typing import List, Optional, Tuple

TURNED = (  # (words of the script's message, the reason the log gives)
    ("attack is blocked by a magical ward", "a magical ward blocked the attack"),    # SL, GPL 5
    ("unseen force deflects your blow", "an unseen force deflected the attack"),     # SL, GPL 81
    ("blow harmlessly bounces off", "the attack bounced off"),                       # Wake, GPL 77
    ("attack is deflected by an invisible barrier", "an invisible barrier deflected the attack"),  # Wake, GPL 91
)
KEEP = 60.0   # seconds a hit waits for its message (read slowly, the box before it may still be up)
AFTER = 3.0   # seconds after the message in which a hit on the same thing is the same attack's


class Wards:
    def __init__(self) -> None:
        self._struck: Optional[int] = None      # the combatant last hit,
        self._name, self._damage = "", 0        # its name, the damage rolled since the last message,
        self._at = 0.0                          # and when
        self._turned: Tuple[str, float] = ("", 0.0)  # the last message's reason, and when

    def hit(self, combatant: int, name: str, damage: int, now: float) -> List[str]:
        """A weapon's damage rolled against COMBATANT: a line if its message has been already."""
        same = combatant == self._struck
        if not same or now - self._at > KEEP:
            self._damage = 0
        self._struck, self._name, self._at = combatant, name, now
        self._damage += damage
        reason, at = self._turned
        if same and reason and now - at <= AFTER:
            return self._told(reason)
        return []

    def said(self, text: str, now: float) -> List[str]:
        """The game shows TEXT."""
        text = " ".join(text.split())
        reason = next((reason for words, reason in TURNED if words in text), None)
        if reason is None:
            return []
        self._turned = (reason, now)
        return self._told(reason) if self._damage and now - self._at <= KEEP else []

    def _told(self, reason: str) -> List[str]:
        damage, self._damage = self._damage, 0
        return [f"  {self._name} takes none of the {damage} damage: {reason}"]
