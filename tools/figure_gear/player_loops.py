from hands import *
import multiprocessing

home = out / "paired"
parties = [
    [300, 301, 312],
    [302, 303, 313],
    [304, 305, 306, 307],
    [308, 309],
    [310, 311],
]


def showroom(pair):
    w, h = pair
    group = parties[h]
    basename = keys[w] + "-" + str(group[0])
    frames = []
    preview = Image.new("RGB", (3 * 6 * 80 + 170, 48 + len(group) * 2 * 79), bg)
    dd = ImageDraw.Draw(preview)
    for d, direction in enumerate(["Side", "Front", "Rear"]):
        label(
            dd,
            170 + 480 * d,
            13,
            direction + "   /   Five poses and guard",
            16,
            True,
            gold,
        )
        for k in [15, 16]:
            name = cases[k][0]
            stage = [series(w, o, k, d) for o in group]
            for r, o in enumerate(group):
                y = 45 + (2 * r + k - 15) * 79
                label(dd, 10, y + 12, people[o - 300], 14, True)
                label(dd, 10, y + 37, name, 12, False, gold)
                for j, t in enumerate(stage[r][2]):
                    preview.paste(t, (170 + 480 * d + 80 * j, y))
            for j in [5, 0, 1, 2, 3, 4, 5]:
                im = Image.new("RGB", (896, 62 + 217 * len(group)), bg)
                dr = ImageDraw.Draw(im)
                label(dr, 10, 6, direction, 16, True, gold)
                label(dr, 10, 30, name, 14, True)
                for c, title in enumerate(["Original", "Three poses", "Five poses"]):
                    dr.text(
                        (275 + 246 * c, 25),
                        title,
                        anchor="mm",
                        font=font(18, True),
                        fill=gold if c == 2 else ink,
                    )
                for r, o in enumerate(group):
                    y = 55 + r * 217
                    label(dr, 10, y + 22, people[o - 300], 15, True)
                    label(dr, 10, y + 46, "Figure " + str(o), 13)
                    label(dr, 10, y + 102, "Five at 1×", 12, False, gold)
                    for c, seq in enumerate(stage[r]):
                        t = seq[min(j, len(seq) - 1)]
                        im.paste(t.resize((240, 210), 0), (155 + 246 * c, y))
                        if c == 2:
                            im.paste(t, (10, y + 122))
                frames.append(im)
    preview.save(home / (basename + ".png"))
    gifsave(frames, home / (basename + ".gif"))


cloth = home / "outfits"
cloth.mkdir(exist_ok=True)


def row(o, role, w, d, k):
    return [fresh(w, o, k, d, j, role) for j in range(3)]


def layer(o):
    ims = []
    for w in range(2):
        im = Image.new("RGB", (1010, 55 + len(roles(o)) * 73), bg)
        dr = ImageDraw.Draw(im)
        label(dr, 10, 8, names5[w] + "   /   " + people[o - 300], 16, True, gold)
        for h in range(4):
            label(
                dr,
                230 + h * 195,
                32,
                ["Sword + dagger", "Twin axes"][h // 2]
                + "   "
                + ["front", "rear"][h % 2],
                12,
                True,
            )
        ims.append(im)
    for r, role in enumerate(roles(o)):
        for w, im in enumerate(ims):
            dr = ImageDraw.Draw(im)
            y = 52 + 73 * r
            title = role
            if len(role) > 26:
                title = role.replace("/", "/\n", 1)
            dr.multiline_text((10, y + 21), title, font=font(12), fill=ink)
            for h in range(4):
                for j, t in enumerate(row(o, role, w, h % 2 + 1, 15 + h // 2)):
                    im.paste(t.crop((4, 1, 68, 69)), (230 + h * 195 + j * 64, y))
    for w, im in enumerate(ims):
        im.save(cloth / (keys[w] + "-" + str(o) + ".png"))
    print(o, flush=True)


samples = [
    (0, 301, "Ranger"),
    (0, 312, "Gladiator"),
    (1, 306, "Cleric/Fighter"),
    (1, 309, "Fighter"),
]


def study(w, o, r, k, d):
    return series(w, o, k, d, r)


def extras():
    frames = []
    for d in [0, 1, 2]:
        for k in (15, 16):
            stage = [study(*q, k, d) for q in samples]
            for j in [5, 0, 1, 2, 3, 4, 5]:
                im = Image.new("RGB", (896, 62 + 217 * len(samples)), bg)
                dr = ImageDraw.Draw(im)
                label(dr, 10, 6, ["Side", "Front", "Rear"][d], 16, True, gold)
                label(dr, 10, 30, cases[k][0], 14, True)
                for c, title in enumerate(["Original", "Three poses", "Five poses"]):
                    dr.text(
                        (275 + 246 * c, 25),
                        title,
                        anchor="mm",
                        font=font(18, True),
                        fill=gold if c == 2 else ink,
                    )
                for q, (w, o, r) in enumerate(samples):
                    y = 55 + q * 217
                    label(
                        dr, 10, y + 12, ["Shattered Lands", "Wake"][w], 14, True, gold
                    )
                    label(dr, 10, y + 38, people[o - 300], 14, True)
                    label(dr, 10, y + 60, r, 14)
                    label(dr, 10, y + 102, "Five at 1×", 12, False, gold)
                    for c, seq in enumerate(stage[q]):
                        t = seq[min(j, len(seq) - 1)]
                        im.paste(t.resize((240, 210), 0), (155 + 246 * c, y))
                        if c == 2:
                            im.paste(t, (10, y + 122))
                frames.append(im)
    gifsave(frames, cloth / "sample.gif")
    frames = []
    picks = [(0, 312, 15), (1, 300, 16)]
    sets = [series(*q, 0) for q in picks]
    for j in [5, 0, 1, 2, 3, 4, 5]:
        im = Image.new("RGB", (900, 495), bg)
        d = ImageDraw.Draw(im)
        for c, title in enumerate(["Current", "Three poses", "Five poses"]):
            d.text(
                (279 + 246 * c, 24),
                title,
                anchor="mm",
                font=font(17, True),
                fill=ink if c < 2 else gold,
            )
        for h, (w, o, k) in enumerate(picks):
            y = 50 + 222 * h
            label(d, 10, y + 10, ["Shattered Lands", "Wake"][h], 15, True, gold)
            label(d, 10, y + 42, people[o - 300], 14, True)
            label(d, 10, y + 66, cases[k][0], 14)
            label(d, 10, y + 112, "Five at 1×", 12)
            for c, seq in enumerate(sets[h]):
                t = seq[min(j, len(seq) - 1)]
                im.paste(t.resize((240, 210), 0), (158 + c * 246, y))
                if c == 2:
                    im.paste(t, (10, y + 132))
        frames.append(im)
    gifsave(frames, part / "dual.gif")
    frames = []
    for j in (5, 0, 1, 2, 3, 4, 5):
        im = Image.new("RGB", (898, 709), bg)
        dr = ImageDraw.Draw(im)
        for c, title in enumerate(["Original", "Three poses", "Five poses"]):
            dr.text(
                (275 + 246 * c, 25),
                title,
                anchor="mm",
                font=font(18, True),
                fill=gold if c == 2 else ink,
            )
        for r, (w, o, k) in enumerate([(0, 300, 15), (0, 301, 16), (1, 308, 16)]):
            y = 48 + r * 220
            label(dr, 9, y + 9, names5[w] if not w else "Wake", 14, True, gold)
            label(dr, 9, y + 34, people[o - 300], 15, True)
            label(dr, 9, y + 59, cases[k][0], 14)
            label(dr, 9, y + 112, "Revised at 1×", 12)
            old, _, revised = series(w, o, k, 2)
            for c, row in enumerate([old, series(w, o, k, 2)[1], revised]):
                t = row[min(j, len(row) - 1)]
                if c == 2:
                    im.paste(t, (9, y + 132))
                im.paste(t.resize((240, 210), 0), (155 + c * 246, y))
        frames.append(im)
    gifsave(frames, home / "rear-review.gif")


def render():
    for w in range(2):
        for h in range(5):
            showroom((w, h))
    for o in range(300, 313):
        layer(o)
    extras()


if __name__ == "__main__":
    render()
