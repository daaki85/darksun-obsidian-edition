from actors import *

who = "Chaero|Kurzak|Merzol|Churrr|Guard|Renegade|Wild Mul|Tobrian|Uskuye|Kraxis|Chahl|Fayina|Thief|Draxan|Templar|Tyrian Soldier|Templar|Magnolia|Leader|Thug / Fighter".split(
    "|"
)
groups = {
    "sl-command": [9, 10, 1],
    "sl-swords": [0, 5, 8],
    "sl-clubs": [3, 4, 6],
    "sl-mixed": [2, 7],
    "wake-company": [13, 16, 15],
    "wake-blades": [11, 12, 17],
    "wake-mixed": [14, 18, 19],
}


def caption(i):
    p, k, l = spec(duals[i])
    return str(p), k.replace("-", " ").capitalize(), l.replace("-", " ").capitalize()


dst = out / "five"


def film(key, group):
    bank = {
        duals[i]: {sl: attack(duals[i], d) for sl, d in [(12, 1), (20, 0), (4, 2)]}
        for i in group
    }
    frames = []
    for sl in [12, 20, 4]:
        for j in [5, *range(6)]:
            im = Image.new("RGB", (900, 55 + len(group) * 222), bg)
            d = ImageDraw.Draw(im)
            label(d, 15, 15, {12: "Side", 20: "Front", 4: "Rear"}[sl], 18, True, gold)
            for col, txt in enumerate(["Original", "Three poses", "Five poses"]):
                d.text(
                    (279 + 246 * col, 24),
                    txt,
                    anchor="mm",
                    font=font(17, True),
                    fill=ink if col < 2 else gold,
                )
            for h, i in enumerate(group):
                y = 50 + 222 * h
                p, k, l = caption(i)
                label(d, 13, y + 14, who[i], 16, True)
                label(d, 13, y + 40, "Figure " + p, 13)
                label(d, 13, y + 73, k, 14, False, gold)
                label(d, 13, y + 94, "+ " + l.lower(), 14, False, gold)
                label(d, 14, y + 123, "Five at 1×", 11)
                for c, row in enumerate(bank[duals[i]][sl]):
                    tile = row[min(j, len(row) - 1)]
                    im.paste(tile.resize((240, 210), 0), (158 + c * 246, y))
                    if c == 2:
                        im.paste(tile, (14, y + 139))
            frames.append(im)
    gifsave(frames, dst / (key + ".gif"))
    if key in ("sl-command", "wake-company"):
        gifsave(
            frames[-7:],
            dst / (key.split("-")[0] + "-rear.gif"),
            palette_file=dst / (key + ".gif"),
        )
    proof = Image.new("RGB", (665, 48 + len(group) * 229), bg)
    d = ImageDraw.Draw(proof)
    label(d, 14, 13, "Five poses and guard   /   1×", 18, True, gold)
    for h, i in enumerate(group):
        for r, sl in enumerate([12, 20, 4]):
            y = 47 + 229 * h + 71 * r
            if r == 0:
                label(d, 14, y + 10, who[i], 15, True)
                for n, l in enumerate(caption(i)):
                    label(d, 14, y + 33 + 19 * n, l, 13)
            label(d, 120, y + 30, ["Side", "Front", "Rear"][r], 11)
            for j, tile in enumerate(bank[duals[i]][sl][2]):
                proof.paste(tile, (171 + 80 * j, y))
    proof.save(dst / (key + ".png"))


def commander():
    paired = out / "paired"
    old, three, five = attack(duals[9], 2)
    im = asset("five/sl-command.png").convert("RGB")
    previous = [im.crop((171 + 80 * j, 189, 251 + 80 * j, 259)) for j in range(6)]
    frames = []
    for j in [5, 0, 1, 2, 3, 4, 5]:
        im = Image.new("RGB", (744, 345), bg)
        dr = ImageDraw.Draw(im)
        for c, (title, seq) in enumerate(
            zip(["Original", "Three poses", "Five poses"], [old, three, five])
        ):
            dr.text(
                (126 + c * 246, 25),
                title,
                anchor="mm",
                font=font(18, True),
                fill=gold if c == 2 else ink,
            )
            t = seq[min(j, len(seq) - 1)]
            im.paste(t.resize((240, 210), 0), (6 + c * 246, 50))
            im.paste(t, (86 + c * 246, 267))
        frames.append(im)
    gifsave(frames, paired / "kraxis.gif")
    im = Image.new("RGB", (1120, 290), bg)
    dr = ImageDraw.Draw(im)
    for r, row in enumerate([previous, five]):
        label(dr, 8, 50 + r * 144, ["Previous", "Revised"][r], 15, True, gold)
        for j, t in enumerate(row):
            im.paste(t.resize((160, 140), 0), (120 + j * 165, 144 * r))
    im.save(paired / "recovery.png")


def sheets():
    for tag in sorted(reg):
        n, ps, of, s, t = read(tag)
        p = spec(tag)[0]
        w = tag.startswith("wake")
        W = 80
        H = 76
        boxes = [v.getbbox() for pair in ps for v in pair if v.getbbox()]
        x0 = max(0, min(8, min(b[0] - 2 for b in boxes)))
        x1 = min(80, max(72, max(b[2] + 2 for b in boxes)))
        y0 = max(0, min(11, min(b[1] - 2 for b in boxes)))
        y1 = min(76, max(67, max(b[3] + 2 for b in boxes)))
        assert all(
            b[0] >= 0 and b[1] >= 0 and b[2] <= 80 and b[3] <= 76 for b in boxes
        ), tag
        W = x1 - x0
        H = y1 - y0
        stride = W * 6 + 34
        rh = H * 4 + 48
        sheet = Image.new("RGB", (2 * stride + 8, 92 + rh * ((len(ps) + 1) // 2)), bg)
        d = ImageDraw.Draw(sheet)
        label(d, 18, 12, tag.replace("-", " ").upper(), 21, True, gold)
        label(
            d,
            18,
            50,
            "Left   Before      /      Right   After                    1× and 3×     ·     Frames numbered from zero",
            15,
        )
        for i, pair in enumerate(ps):
            x = 18 + (i % 2) * stride
            y = 83 + (i // 2) * rh
            lbl = (
                f"BMP {p}" if i < n else f"CBMP {p}" if w else f"BMP {p + 1}"
            ) + f"   /   {i if i < n else i - n:02d}"
            label(d, x, y, lbl, 13, True, gold)
            for side, v in enumerate(pair):
                tile = t.copy()
                tile.paste(v, (0, 0), v)
                tile = tile.crop((x0, y0, x1, y1))
                sheet.paste(tile, (x + 3 * W - 2 - W + side * (W + 4), y + 23))
                sheet.paste(
                    tile.resize((3 * W, 3 * H), 0), (x + side * (3 * W + 4), y + H + 29)
                )
        sheet.save(out / (tag + ".png"))


def seq(tag, slots):
    n, ps, of, s, t = read(tag)
    for sl in slots:
        for i in steps(s, n, sl):
            yield [tile(tag, q).crop((5, 11, 75, 62)) for q in ps[i]]


def full(tag, slots):
    n, ps, of, s, t = read(tag)
    for sl in slots:
        for i in steps(s, n, sl):
            yield [tile(tag, q).crop((0, 0, 80, 68)) for q in ps[i]]


def grid(ids, slots, name, scale=1):
    rows = [list(seq(first[i], slots)) for i in ids]
    W = 134 + max(map(len, rows)) * 70
    im = Image.new("RGB", (W, 106 * len(ids) + 22), "#171921")
    d = ImageDraw.Draw(im)
    d.text(
        (6, 2),
        "1×   /   Top row before, bottom row after",
        font=font(12),
        fill="#efe4cf",
    )
    for j, i in enumerate(ids):
        y = 22 + 106 * j
        d.text((5, y + 24), names[i], font=font(13, True), fill="#ffcd89")
        d.text((5, y + 44), weps[i], font=font(11), fill="#f6eddc")
        for col, pair in enumerate(rows[j]):
            for k, v in enumerate(pair):
                im.paste(v, (134 + 70 * col, y + 51 * k))
    im.save(out / (name + ".png"))


def pos(tag, i, side):
    n, ps, of, s, t = read(tag)
    t = t.copy()
    q = ps[i][side]
    t.paste(q, (0, 0), q)
    return t.crop((12, 12, 68, 64))


def lines(ids, g):
    im = Image.new("RGB", (56 * len(ids), 104))
    for j, i in enumerate(ids):
        for k in (0, 1):
            im.paste(pos(first[i], 0, k), (56 * j, 52 * k))
    stack = Image.new("RGB", (im.width * 3 + 24, 461), bg)
    stack.paste(im, (12, 11))
    stack.paste(im.resize((im.width * 3, 312), 0), (12, 135))
    d = ImageDraw.Draw(stack)
    label(d, im.width + 35, 29, "Original figures", 18, True, gold)
    label(d, im.width + 35, 80, "Proposed equipment", 18, True, gold)
    stack.save(out / (g + "-line.png"))


def hero(ids, g):
    im = Image.new("RGB", (912, 64 + len(ids) * 156), bg)
    d = ImageDraw.Draw(im)
    label(
        d,
        20,
        12,
        "Shattered Lands" if g == "sl" else "Wake of the Ravager",
        22,
        True,
        gold,
    )
    label(d, 213, 47, "BEFORE     AFTER", 12, True)
    label(d, 376, 47, "BEFORE", 12, True)
    label(d, 512, 47, "AFTER", 12, True)
    label(d, 712, 47, "SWING   /   AFTER", 12, True)
    for j, i in enumerate(ids):
        y = 68 + j * 156
        label(d, 20, y + 32, names[i], 18, True, ink)
        label(d, 20, y + 62, weps[i], 14, False, gold)
        label(d, 20, y + 90, "Figure " + str(spec(first[i])[0]), 13)
        for k in (0, 1):
            q = pos(first[i], 0, k)
            im.paste(q, (213 + k * 62, y + 43))
            im.paste(q.crop((5, 6, 51, 52)).resize((138, 138), 0), (351 + 140 * k, y))
        q = list(seq(first[i], [12]))[1][1]
        im.paste(q.crop((0, 4, 70, 50)).resize((210, 138), 0), (666, y))
    im.save(out / (g + ".png"))


def motion(ids, g):
    # script slots, frame offsets, no translation
    rows = []
    slots = [16, 17, 20, 8, 9, 12, 0, 1, 4, 16]
    for i in ids:
        rows.append(list(seq(first[i], slots)))
    frames = []
    for j in range(len(rows[0])):
        im = Image.new("RGB", (736, 52 + len(rows) * 161), bg)
        d = ImageDraw.Draw(im)
        label(d, 16, 16, "1×", 15, True, gold)
        label(d, 188, 16, "Before   /   After", 14, True)
        label(d, 380, 16, "Before   ·   3×", 14, True, gold)
        label(d, 594, 16, "After   ·   3×", 14, True, gold)
        for y, i in enumerate(ids):
            top = 50 + y * 161
            label(d, 12, top + 44, names[i], 15, True)
            label(d, 12, top + 68, weps[i], 12, False, gold)
            label(d, 12, top + 90, "Figure " + str(spec(first[i])[0]), 12)
            for k, v in enumerate(rows[y][j]):
                im.paste(v, (166 + k * 72, top + 51))
                im.paste(v.resize((210, 153), 0), (312 + k * 212, top))
        frames.append(im)
    gifsave(frames, out / (g + ".gif"), 180)


def compare(tags, title):
    frames = []
    for sl in [16, 17, 17, 20, 20, 8, 9, 9, 12, 12, 0, 1, 1, 4, 4, 16]:
        rows = [list(full(tag, [sl])) for tag in tags]
        for j in range(max(map(len, rows))):
            im = Image.new("RGB", (816, 48 + len(rows) * 208), bg)
            d = ImageDraw.Draw(im)
            label(d, 15, 16, "Draxans", 16, True, gold)
            label(d, 166, 16, "Before   /   After   1×", 13, True)
            label(d, 404, 16, "Before   3×", 14, True, gold)
            label(d, 642, 16, "After   3×", 14, True, gold)
            for y, (row, tag) in enumerate(zip(rows, tags)):
                top = 45 + 208 * y
                p, k, l = spec(tag)
                label(d, 12, top + 69, "Figure " + str(p), 15, True)
                label(
                    d, 12, top + 96, k.replace("-", " ").capitalize(), 14, False, gold
                )
                if l:
                    label(d, 12, top + 117, "+ " + l, 13)
                for a1, v in enumerate(row[min(j, len(row) - 1)]):
                    im.paste(v, (160 + 82 * a1, top + 68))
                    im.paste(v.resize((240, 204), 0), (328 + 243 * a1, top))
            frames.append(im)
    gifsave(frames, out / (title + ".gif"), 180)


def review3(tags, title):
    frames = []
    for sl in [0, 1, 4, 0] if title == "axe-edges" else [8, 12, 16, 20, 0, 4, 8]:
        rows = []
        for tag, _ in tags:
            n, ps, of, s, t = read(tag)
            old = sources(tag)[1]
            row = []
            for i in steps(s, n, sl):
                row.append(
                    [
                        tile(tag, q).crop((2, 5, 78, 63))
                        for q in (ps[i][0], old[i][1], ps[i][1])
                    ]
                )
            rows.append(row)
        for j in range(len(rows[0])):
            im = Image.new("RGB", (852, 50 + len(rows) * 183), bg)
            d = ImageDraw.Draw(im)
            label(
                d,
                15,
                15,
                {
                    8: "Side",
                    16: "Front",
                    0: "Back",
                    1: "Back",
                    12: "Side",
                    20: "Front",
                    4: "Back",
                }[sl],
                17,
                True,
                gold,
            )
            for m, word in enumerate(["Original", "Previous draft", "New draft"]):
                label(
                    d, 152 + 234 * m + 110, 23, word, 16, True, gold if m == 2 else ink
                ) if False else d.text(
                    (152 + 234 * m + 114, 23),
                    word,
                    font=font(16, True),
                    fill=gold if m == 2 else ink,
                    anchor="mm",
                )
            for idx, (_, who) in enumerate(tags):
                y = 46 + 183 * idx
                label(d, 13, y + 44, who[0], 15, True)
                label(d, 13, y + 69, who[1], 13, False, gold)
                label(d, 13, y + 97, "New at 1×", 11)
                for m, v in enumerate(rows[idx][j]):
                    im.paste(v.resize((228, 174), 0), (152 + 234 * m, y))
                    if m == 2:
                        im.paste(v, (14, y + 112))
            frames.append(im)
    gifsave(frames, out / (title + ".gif"), 180)


def render():
    # The three static reference sheets have no time sequence or redrawn actions.
    for reference in ("sl-1080-dagger", "sl-1712-club", "sl-1712-club-mace"):
        asset(reference + ".png").save(out / (reference + ".png"))
    sheets()
    for key, g in groups.items():
        film(key, g)

    commander()
    for g, ids in [("sl", range(8)), ("wake", range(8, 11))]:
        lines(ids, g)
        hero(ids, g)
        grid(ids, [17, 20, 12], g + "-motion")
    for ids, g in [
        ([0, 1, 2, 3], "sl-shields"),
        ([4, 5, 6, 7], "sl-weapons"),
        ([8, 9, 10], "wake-draxans"),
    ]:
        motion(ids, g)
    compare(
        ["wake-2428-" + s for s in ["great-axe", "lotulis", "double-spear", "trikal"]],
        "wake-polearms",
    )
    compare(
        [
            "wake-2412-long-sword",
            "wake-2414-great-axe",
            "wake-3963-long-sword",
            "wake-3964-lotulis",
        ],
        "wake-company",
    )
    review3(
        [
            (first[4], ("Father Garyn", "Quarterstaff")),
            (first[6], ("Kraxis", "Sword and axe")),
            (first[7], ("Chahl", "Two swords")),
        ],
        "sl-swing",
    )
    review3(
        [
            (first[8], ("Draxan 2427", "Mace")),
            (first[9], ("Draxan 2427", "Long sword")),
            (first[10], ("Draxan 2427", "Axe")),
            ("wake-2428-great-axe", ("Draxan 2428", "Great axe")),
        ],
        "wake-swing",
    )
    review3(
        [
            (first[3], ("Templar 980", "Axe and shield")),
            (first[5], ("Guard 246", "Axe")),
            (first[10], ("Draxan 2427", "Axe")),
        ],
        "axe-edges",
    )
    review3(
        [
            ("wake-2414-mace-mace", ("Draxan 2414", "Two maces")),
            ("wake-2427-mace-dagger", ("Draxan 2427", "Mace + dagger")),
            ("wake-2421-axe-axe", ("Figure 2421", "Two axes")),
        ],
        "wake-dual",
    )


if __name__ == "__main__":
    render()
