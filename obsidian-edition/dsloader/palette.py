"""The Loader's colours: sampled from Shattered Lands' own screens.

The original palette was sampled from the game (GOG release, in DOSBox): the grey stone
of its panels and buttons, the amber of dialogue text, the yellow of the
character screen's numbers, the dark red rock of the arena walls and the sand.

Accessibility (AODA, whose standard is WCAG 2.0 level AA): every colour used
for text has a contrast ratio of at least 4.5:1 with the background it is used
on (TEXT_PAIRS lists them; tests/test_theme.py checks each one). The game's
lighter stone is kept for bevels and edges, not behind text.
"""

from typing import Dict, Tuple

NAME = "Dark Sun Obsidian Edition Loader"
SUBTITLE = "starts Shattered Lands or Wake of the Ravager with your options, and shows every roll"

# The Loader's own ember lettering on a near-black strip.
LINTEL = "#18162B"
EMBER = ("#FFAB54", "#FE6243", "#FF711D", "#FF8016", "#FFAC20",
         "#FFC635", "#FFDE5F", "#FFEF91", "#FFF7C4")

# Stone, darkest to lightest (panels, buttons, frames)
SHADOW = "#100D1C"  # outlines and text shadows
DEEP = "#201F36"  # recessed panels: the character screen's stats box
DARK = "#302E48"
PANEL = "#36344E"
STONE = "#484661"
BUTTON = "#71718A"
BUTTON_LIT = "#7D7D96"
EDGE_LIT = "#A6A6BE"
PALE = "#FAF1DA"  # light text and bevel highlights
# Text colours
AMBER = "#FFA600"  # dialogue text
YELLOW = "#E7EB18"  # the character screen's numbers
PSI_BLUE = "#86ABFF"
GREEN = "#8FD16A"
GREYED = "#7D7D96"  # a control greyed out (disabled): dimmer than any text that can be used
MUTED = "#B4B4C8"  # misses: quieter than the rest, still 4.5:1 on the dark stone
DETAIL = "#C8C8D8"
# Arena rock and sand
ROCK = ("#380C00", "#450C00", "#510C00", "#5D0C00", "#690400", "#750400", "#820000")
SAND = "#D3A28A"
SAND_DARK = "#B26D55"
SLATE = "#34344C"
SILVER_INSET = "#25253B"
SUNLIGHT = "#FFEB68"
CARD_PSI = "#ACC7FF"
CARD_STATUS = "#FFC46D"

FOCUS = YELLOW  # keyboard focus

# Dice log line kinds -> colour on the dark stone. The words carry the meaning too
# ("HIT", "miss", "saves"), so nothing depends on telling the colours apart.
LOG_COLOURS = {
    "hit": GREEN,
    "miss": MUTED,
    "damage": AMBER,
    "save": PSI_BLUE,
    "detail": DETAIL,
    "round": PALE,
    "turn": SAND,
    "other": YELLOW,
}

# Names in the dice log: each party member's (by place in the party) in a colour of their own,
# every monster's in one, so who acts and who is hit stand out within a line's colour. The names
# are bold, and the text says who it is, so nothing depends on the colours alone
PARTY_COLOURS = ("#6FD8E8", "#F48CF4", "#FFB86B", "#FFFFFF")  # cyan, magenta, peach, white
MONSTER_COLOUR = "#FF8484"  # red (light enough for 4.5:1 on the log well's lightest shade, #3A3A5A: 2026-12-08)

# The readable layout's roles (ledger.py): what came of a roll by the party's side of it, the
# working and the misses dimmed, kills and rewards to note, the round's rule
LEDGER_COLOURS = {
    "body": PALE,
    "good": "#6CC6FF",  # sky blue: the party's hit, a monster's failed save
    "bad": "#FF8A80",  # coral: a monster's hit, a party member's failed save, low HP
    "dim": "#A0A0B8",
    "note": "#FFE066",
    "rule": "#7E7EA4",
}

# Every (text, background) pair the window uses
TEXT_PAIRS: Dict[str, Tuple[str, str]] = {
    **{f"log {k}": (v, DEEP) for k, v in LOG_COLOURS.items()},
    "log text": (PALE, DEEP),
    **{f"log, readable layout's {k}": (v, DEEP) for k, v in LEDGER_COLOURS.items() if k != "rule"},
    **{f"log, party member {n + 1}'s name": (c, DEEP) for n, c in enumerate(PARTY_COLOURS)},
    "log, a monster's name": (MONSTER_COLOUR, DEEP),
    "dialogue": (AMBER, DEEP),
    "speaker": (YELLOW, DEEP),
    "dialogue, chosen reply": (GREEN, DEEP),
    "label": (PALE, STONE),
    "status": (YELLOW, STONE),
    "section title": (YELLOW, STONE),
    "section heading (Options, opens and closes)": (YELLOW, DARK),
    "button": (PALE, DARK),
    "button, pointer over it": (YELLOW, STONE),
    "button, pressed": (YELLOW, DEEP),
    "tab": (PALE, DARK),
    "tab, selected": (AMBER, DEEP),
    "table": (YELLOW, DEEP),
    "table, selected row": (AMBER, DARK),
    "table heading": (PALE, DARK),
    "entry": (YELLOW, DEEP),
    "character card text": (PALE, SLATE),
    "character card name": (SUNLIGHT, SILVER_INSET),
    "character card numbers": (SUNLIGHT, SLATE),
    "character card PSP": (CARD_PSI, SLATE),
    "character card condition": (CARD_STATUS, SLATE),
    "selected text": (YELLOW, PANEL),
    "hex, changed byte": (SHADOW, AMBER),
    "log, a found match": (SHADOW, SAND),
    "log, the found match shown": (SHADOW, AMBER),
    "hex, selected byte": (SHADOW, PSI_BLUE),
    **{f"title {i}": (colour, LINTEL) for i, colour in enumerate(EMBER)},
    "subtitle": (SAND, LINTEL),
}


RGB = Tuple[int, int, int]  # (0-255 a channel)


def hex_rgb(colour: str) -> RGB:
    """"#rrggbb" as RGB."""
    return tuple(int(colour[i:i + 2], 16) for i in (1, 3, 5))


def _linear(v: int) -> float:
    v = v / 255
    return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4


def rgb_luminance(c: RGB) -> float:
    """WCAG 2.0 relative luminance of C."""
    return 0.2126 * _linear(c[0]) + 0.7152 * _linear(c[1]) + 0.0722 * _linear(c[2])


def rgb_contrast(a: RGB, b: RGB) -> float:
    """WCAG 2.0 contrast ratio of A and B, 1 to 21."""
    hi, lo = sorted((rgb_luminance(a), rgb_luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def luminance(colour: str) -> float:
    """WCAG 2.0 relative luminance of "#rrggbb"."""
    return rgb_luminance(hex_rgb(colour))


def contrast(a: str, b: str) -> float:
    """WCAG 2.0 contrast ratio of two "#rrggbb", 1 to 21."""
    return rgb_contrast(hex_rgb(a), hex_rgb(b))


def lab(c: RGB) -> Tuple[float, float, float]:
    """C in CIE L*a*b* (D65)."""
    r, g, b = (_linear(v) for v in c)
    xyz = ((0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047, 0.2126 * r + 0.7152 * g + 0.0722 * b,
           (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883)
    f = [t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116 for t in xyz]
    return 116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])


def lab_distance(a: RGB, b: RGB) -> float:
    """How far apart A and B look: their distance in CIE Lab."""
    return sum((x - y) ** 2 for x, y in zip(lab(a), lab(b))) ** 0.5


def dac_rgb(dac: bytes, index: int) -> RGB:
    """Palette entry INDEX of a VGA DAC (0-63 a channel) as RGB."""
    return tuple(dac[index * 3 + c] * 4 + dac[index * 3 + c] // 16 for c in range(3))
