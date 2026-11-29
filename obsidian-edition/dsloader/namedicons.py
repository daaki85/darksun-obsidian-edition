"""Shattered Lands inventory sprites. Each character is one indexed game pixel."""

# Stable palette shades for steel, wood, leather, gold and bone.
INK = {
    '.': None, 'x': 208, 's': 210, 'S': 212, 'L': 215, 'W': 217,
    'k': 48, 'm': 49, 'M': 50,
    'b': 129, 'r': 135, 't': 138, 'h': 141, 'a': 180, 'A': 185,
    'o': 65, 'g': 66, 'i': 62, 'I': 63, 'v': 211,
}


def sprite(pattern, shine):
    """Use two phases of the item's palette cycle for the marked highlights."""
    ink = {**INK, "*": shine[1], "+": shine[3]}
    return lambda _: [[ink[pixel] for pixel in row] for row in pattern]


GUTTERKNOT = (
    "...trb........",
    ".t*otrr.......",
    ".rrtttrb......",
    ".vrttrrb+.....",
    "vsbbrrrb......",
    "kxxrttrr......",
    ".rrrtrbb......",
    "...bbbrtt.....",
    ".......brt....",
    "........btr...",
    ".........rhr..",
    "..........rtr.",
    "...........btr",
    "............rb",
)

DRAKEJAW = (
    ".....o..",
    ".s*Art..",
    "ittrbb..",
    ".Attxx..",
    ".IAtxt..",
    "..I..t..",
    "......r.",
    "......rr",
    "......ba",
)

THORNWALL = (
    "....iii.............................",
    "...MiiiAaa..........................",
    ".iiiiiiioo..........................",
    ".IiAtthAiio.........................",
    "iAAtk..thoAo........................",
    "iAA.....hhio........................",
    "it.......*ksbb......................",
    "Ax.......x+xvvs.....................",
    "Ax.......xbbavs.....................",
    ".As.......xbxxb.....................",
    ".kA........xrrtr....................",
    "............rrtr....................",
    ".............brtt...................",
    "...............btta.................",
    "...............bttt.................",
    "................brho................",
    ".................brrt...............",
    ".................krrt...............",
    "...................bttt.............",
    "....................rrtr............",
    ".....................ttr............",
    "......................bttt..........",
    ".......................bttt.........",
    "........................ttt.........",
    ".........................rtt........",
    "..........................btt.......",
    "..........................btr.......",
    "...........................brtb.....",
    ".............................rtr....",
    ".............................btr....",
    "..............................rrt...",
    "...............................brt..",
    "................................rtb.",
    ".................................rtt",
    "..................................bb",
    "..................................b.",
)

GLASSHEWER = (
    "...S....",
    ".xkm....",
    "Msxxx...",
    "*xxxa...",
    "xkxrr...",
    ".mx.ba..",
    "..x..ba.",
    ".....brr",
    ".......a",
)

HAYNEEDLE = (
    "I.........",
    ".I........",
    "..L.......",
    "...Li.....",
    "....Li....",
    ".....ii...",
    ".....Lb*..",
    "......bba.",
    ".......bba",
    ".........r",
)

NIGHTSLIVER = (
    "Mm........",
    "Sxxm......",
    ".sxxm.....",
    ".sx*x.....",
    ".mxxxx....",
    "..mxxxko..",
    ".....xor..",
    ".....obrr.",
    ".......brb",
    "........ba",
)

GUTTERWARD = (
    ".....Arrrr.....",
    "...Arbrbrrrr...",
    ".hhrrbrrrrrrr..",
    ".arrrxrrrrrrbr.",
    "brrrrbrrrrrbbrb",
    "brArbbrrrrbbAbb",
    "hh*aaaAAAAha+ah",
    "brbbbxrrrrbrbrb",
    "brrrrxrrrrrrrrb",
    ".bbrrxrrrrrrbx.",
    "..rbrxrbrrrbr..",
    "...brbrbbbrbb..",
    "......bbbb.....",
)

IRONBULWARK = (
    "......WMMM.....",
    "...WWSSvvsvM...",
    ".MWMvvssSS*osk.",
    ".WSMvvsvSSsasM.",
    "MMMMMLssssSSSsv",
    "ivMMLsLLSsSSSsS",
    "MvvvMLLMMSsssvM",
    "MsvvSSMMSvsvssM",
    ".SvSSsssssvvsS.",
    ".SvSSvxsssvssM.",
    ".vMsssvvSSssM..",
    "...MvvvvssvM...",
    ".....MMSSs.....",
)

# One cuff per pattern. The second sits two pixels lower to expose both openings.
CUFFS = {
    6: (  # short, rolled rim
        ".ggggg.", "gkxxxkg", "MggoooS", "MLMmmms", "MLMmmms",
        ".LMmms.", ".M*mms.", ".gggoo.",
    ),
    5: (  # flared mouth, doubled wrist band
        "ggggggg", "gkxxxkg", "MgggooS", "MLMmmsS", ".LMmms.",
        ".LMmms.", ".gg*oo.", ".Mmmms.", ".gggoo.",
    ),
    4: (  # overlapping steel lames
        ".ggggg.", "gkxxxkg", "MgggooS", "MLMmmms", ".LMmmms",
        "MLLLMms", ".LMmmms", "MLLLMms", ".L*mms.", ".Mmmms.", "..goo..",
    ),
    2: (  # pointed vambrace with a gold spine and a glowing setting
        ".g...g.", "gMgggMg", "gkxxxkg", "MgggooS", "MLMgmms",
        "MLg*gos", "MLMgmms", ".LMgms.", ".LMgms.", "..MgS..", "...g...",
    ),
}


def bracers(ac, shine):
    cuff = sprite(CUFFS[ac], shine)(None)
    top = (14 - len(cuff) - 2) // 2

    def draw(_):
        rows = [[None] * 16 for _ in range(14)]
        for x, y in ((0, top), (8, top + 2)):
            for dy, row in enumerate(cuff):
                rows[y + dy][x:x + len(row)] = row
        return rows

    return draw
