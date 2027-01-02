"""Shattered Lands inventory sprites. Each character is one indexed game pixel."""

# Stable palette shades for steel, wood, leather, gold and bone.
INK = {
    # Chitin shell, from deep teal shadow to the pale green of a plate rim.
    'd': 69, 'e': 70, 'j': 53, 'u': 54, 'n': 55, 'l': 56, 'p': 57,
    '.': None, 'x': 208, 's': 210, 'S': 212, 'L': 215, 'W': 217,
    'k': 48, 'm': 49, 'M': 50,
    'b': 129, 'r': 135, 't': 138, 'h': 141, 'a': 180, 'A': 65,
    'o': 64, 'g': 45, 'i': 62, 'I': 63, 'v': 211,
}


def sprite(pattern, shine):
    """Walk the marked edge in the same diagonal phases as icons.glow: no more of it than icons.glint keeps, the
    rest of the edge in the ink most of its unmarked neighbours have."""
    def draw(_):
        from .icons import glint
        rows = [[None if pixel == "*" else INK[pixel] for pixel in row] for row in pattern]
        marked = {(x, y) for y, row in enumerate(pattern) for x, pixel in enumerate(row) if pixel == "*"}
        whole = [[0 if (x, y) in marked else p for x, p in enumerate(r)] for y, r in enumerate(rows)]
        keep = glint(whole, marked)
        for x, y in marked:
            if (x, y) in keep:
                rows[y][x] = shine[(x + y) % len(shine)]
            else:
                rows[y][x] = edge_ink(pattern, x, y)
        return rows
    return draw


def edge_ink(pattern, x, y):
    """The ink most of the unmarked pixels beside (X, Y) have (the brightest of a tie): a marked edge
    pixel that doesn't shine."""
    near = [INK[pattern[y + dy][x + dx]] for dy in (-1, 0, 1) for dx in (-1, 0, 1)
            if (dx or dy) and 0 <= y + dy < len(pattern) and 0 <= x + dx < len(pattern[y + dy])
            and pattern[y + dy][x + dx] not in ".*"]
    if not near:
        return INK["L"]
    return max(set(near), key=lambda p: (near.count(p), p))


GUTTERKNOT = (
    "...trb........",
    ".t**trr.......",
    ".*rtttrb......",
    ".v*t*rrbS.....",
    "vsbbr*rb......",
    "kxxr*trr......",
    ".rr*trbb......",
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
    "*ttrbb..",
    ".*ttxx..",
    ".IAtxt..",
    "..*..t..",
    "......r.",
    "......rr",
    "......ba",
)

# Spellthorn as it was up to 3.0.8, a polearm (a saved game keeps its own), and the double spear it is now
SPELLTHORN_POLEARM = (
    "....*i*.............................",
    "...*iii*aa..........................",
    ".i*iiiii*o..........................",
    ".*iAt*hAi*o.........................",
    "*AA*k..tho*o........................",
    "i*A.....hh*o........................",
    "*t.......oksbb......................",
    "Ax.......xSxvvs.....................",
    "*x.......xbbavs.....................",
    ".*s.......xbxxb.....................",
    ".k*........xrrtr....................",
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

SPELLTHORN = (
    "I...................................",
    ".I*.................................",
    ".oI*................................",
    "..iIi...............................",
    "...oI*..*I*.........................",
    "....iIiIioiI........................",
    ".....oii............................",
    ".....ioAxs..........................",
    "....*o.xvx..........................",
    "....io.sxtt.........................",
    "....*o...bhr........................",
    ".....I....brr.......................",
    "...........btt......................",
    "............btr.....................",
    ".............bhr....................",
    "..............brt...................",
    "...............btr..................",
    "................btr.................",
    ".................bht................",
    "..................brr...............",
    "...................btr..............",
    "....................btt.............",
    ".....................bhr............",
    "......................brr...........",
    ".......................btt....i.....",
    "........................btr...o*....",
    ".........................bhxs.oI....",
    "..........................xvx.o*....",
    "..........................sxAoI.....",
    "............................IIo.....",
    "........................iIoIiIiI....",
    ".........................*i*..*io...",
    "...............................IiI..",
    "................................*io.",
    ".................................*i.",
    "...................................i",
)

GLASSHEWER = (
    "...*....",
    ".*km....",
    "*sxxx...",
    "*xxxa...",
    "xkxrr...",
    ".*x.ba..",
    "..x..ba.",
    ".....brr",
    ".......a",
)

HAYNEEDLE = (
    "I.........",
    ".*........",
    "..L.......",
    "...*i.....",
    "....L*....",
    ".....ii...",
    ".....Lb*..",
    "......bba.",
    ".......bba",
    ".........r",
)

NIGHTSLIVER = (
    "M*........",
    "Sxx*......",
    ".sxxm.....",
    ".sx*x.....",
    ".mxx*x....",
    "..mxx*ko..",
    ".....xor..",
    ".....obrr.",
    ".......brb",
    "........ba",
)

GUTTERWARD = (
    ".....*rr*r.....",
    "...*rbrbrrr*...",
    ".*hrrbrrrrrrr..",
    ".arrrxrrrrrrb*.",
    "*rrrrbrrrrrbbrb",
    "brArbbrrrrbbAb*",
    "hh*aaaAAAAha*ah",
    "brbbbxrrrrbrbrb",
    "*rrrrxrrrrrrrrb",
    ".bbrrxrrrrrrb*.",
    "..*brxrbrrrbr..",
    "...brbrbbbr*b..",
    "......*b*b.....",
)

IRONBULWARK = (
    "......*M*M.....",
    "...W*SSvvsvM...",
    ".M*MvvssSS*osk.",
    ".*SMvvsvSSsasM.",
    "*MMMMLssssSSSs*",
    "ivMMLsL**sSSSsS",
    "MvvvM*LMMSsssv*",
    "*svvS*MMSvsvssM",
    ".SvSSsss*svvsS.",
    ".*vSSvxsssvssM.",
    ".vMsssvvSSss*..",
    "...Mvvvvss*M...",
    ".....M*S*s.....",
)

# One cuff per pattern. The second sits two pixels lower to expose both openings.
CUFFS = {
    9: (  # plain hide bands, one laced seam (the sequel's plain Bracer its people carry: AC 9)
        ".t*ttt.", "brhhhrb", "brhhhrb", "brthtrb", "brhhhrb", ".r*ttr.", ".bbbbb.",
    ),
    8: (  # laced leather cuffs (the sequel's shops' plain Bracer: AC 8), a hide band at the wrist
        ".t**tt.", "brhhhrb", "brtbtrb", "brhhhrb", "brtbtrb",
        ".rhhhr.", ".r*ttr.", ".bbbbb.",
    ),
    6: (  # short, rolled rim
        ".g**gg.", "gkxxxkg", "Mg**ooS", "MLMmmms", "MLMmmms",
        ".LMmms.", ".M*mms.", ".gggoo.",
    ),
    5: (  # flared mouth, doubled wrist band
        "gg**ggg", "gkxxxkg", "Mgg**oS", "MLMmmsS", ".LMmms.",
        ".LMmms.", ".g**oo.", ".Mmmms.", ".gggoo.",
    ),
    4: (  # overlapping steel lames
        ".g**gg.", "gkxxxkg", "Mgg**oS", "MLMmmms", ".LMmmms",
        "MLLLMms", ".LMmmms", "MLLLMms", ".L*mms.", ".Mmmms.", "..g*o..",
    ),
    2: (  # pointed vambrace with a gold spine and a glowing setting
        ".g...g.", "gMg**Mg", "gkxxxkg", "Mgg**oS", "MLMgmms",
        "MLg*gos", "MLMgmms", ".LM*ms.", ".LM*ms.", "..MgS..", "...g...",
    ),
}


def bracers(ac, shine):
    cuff = CUFFS[ac]
    top = (14 - len(cuff) - 2) // 2
    rows = [["."] * 16 for _ in range(14)]
    for x, y in ((0, top), (8, top + 2)):
        for dy, row in enumerate(cuff):
            rows[y + dy][x:x + len(row)] = row
    return sprite(rows, shine)

# Broad thoracic shield over two abdominal plates. Asterisks mark the cycling rim pixels.
CHITINWARD_CHEST = (
    "..dd....dd..",
    ".d*l.jj.l*d.",
    "dlnn*pl*nned",
    "dunnnlnnuujd",
    ".dunulnuujd.",
    "..djulujjd..",
    ".d*l*d*l*ed.",
    ".dunnlnujjd.",
    "..djuluujd..",
    "..d*l*l*ed..",
    "...dnuujd...",
    "....djed....",
)

# Two folded arm guards, each with a cupped elbow and a pointed forearm.
CHITINWARD_ARMS = (
    ".d*l*d........",
    "dlnnujd..d*l*d",
    ".dnuujd.dlnujd",
    "..djjed..duujd",
    "...dbd...djed.",
    "..d*l*d..dbd..",
    ".dlunjd.d*l*d.",
    ".dnuud.dlnujd.",
    "d*njd..dnujd..",
    "dled..d*njd...",
    "ded...dled....",
    "d.....ded.....",
)

# Long swept thigh plates and narrow, angled shin plates around exposed knee joints.
CHITINWARD_LEGS = (
    ".d*l*d...........",
    "dlnnujd....d*l*d.",
    ".dlnnujd..dlnnujd",
    "..d*nujd...dlnujd",
    "...dluujd...d*ujd",
    "....djjed...dlujd",
    ".....dbd.....djed",
    "....d*l*d....dbd.",
    "...dlnujd...d*l*d",
    "..d*nujd...dlnujd",
    ".dlujd....d*nujd.",
    ".dujd....dlujd...",
    "d*jd....dujd.....",
    "ded....ded.......",
)
