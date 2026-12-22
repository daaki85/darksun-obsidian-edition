"""paintshots.py GAME OUT [--menu] FIGURE:BUILD[,BUILD...] ...: the creation screen's big painting (the inventory's, for the classes picked) of each figure and class build, a 320x200 picture of the screen for each, in either game.

GAME is `sl` (Shattered Lands, started by start.sh) or `rav` (Wake of the Ravager, `ravcreation.sh 0`, which
leaves its creation screen up). `--menu` first opens the creation screen from the main menu (CREATE
CHARACTERS, a right click on the roster's first slot, which must be empty, NEW): Shattered Lands' menu is
up about 35 s after the two title clicks. FIGURE is the portrait's step, 0-13 (inventoryart.FIGURES: human
man 0, human woman 1, dwarves 2 3, elves 4 5, half-elves 6 7, half-giants 8 9, halflings 10 11, mul 12,
thri-kreen 13), counted from the human man the screen opens with; a BUILD is its classes' numbers joined
by "-" (1 cleric, 2 druid, 3 fighter, 4 gladiator, 5 preserver, 6 psionicist, 7 ranger, 8 thief), or 0
for no class picked (the game's own picture of the figure).

    python3 paintshots.py sl /tmp/out --menu 4:0,3,1-6 11:8
    python3 paintshots.py rav /tmp/out 4:0,3,1-6 11:8

Each picture is OUT/GAME-FIGURE-BUILD.png, the painting at 110x120+0+0 (Shattered Lands' is DOSBox's own
capture, shot.sh; the sequel's is the window's grab brought back to the game's 320x200 pixels: every
second column, row int((y + 0.5) * 2.4)). The pointer is parked off the painting first. After each
build the sheet's race and classes are read back and printed; the exit is 1 if a build's classes did not
take (a race that may not be that class). Two runs' pictures of one build differ only where the art does:
`paintshots.py diff A.png B.png` prints how many of the painting's pixels differ and their box.
"""
import os
import struct
import subprocess
import sys
import time

PT = os.path.dirname(os.path.abspath(__file__))
CLASS_Y = {c: 13 + 8 * (c - 1) for c in range(1, 9)}  # the class list's rows, cleric to thief
PAINTING = (0, 0, 110, 120)
PARK = (120, 128)  # off the painting, on the screen's plain stone in both games


def diff(a, b):
    """How many pixels of the painting differ between pictures A and B, and their box."""
    from PIL import Image, ImageChops
    box = ImageChops.difference(Image.open(a).convert("RGB").crop(PAINTING),
                                Image.open(b).convert("RGB").crop(PAINTING))
    raw = box.tobytes()
    return sum(1 for i in range(0, len(raw), 3) if raw[i:i + 3] != b"\0\0\0"), box.getbbox()


def native(grab, path):
    """The sequel's window grab GRAB (640x480: each game pixel twice across, 2.4 times down) as the game's
    own 320x200 picture PATH."""
    from PIL import Image
    im = Image.open(grab).convert("RGB")
    if im.size != (640, 480):
        raise SystemExit(f"the sequel's window is {im.size}, not 640x480")
    raw, rows = im.tobytes(), []
    for y in range(200):
        line = raw[int((y + 0.5) * 2.4) * 1920:][:1920]
        rows.append(b"".join(line[6 * x:6 * x + 3] for x in range(320)))
    Image.frombytes("RGB", (320, 200), b"".join(rows)).save(path)


class Lands:
    """Shattered Lands: kitdrive's clicks by the game's pointer, its creation sheet and shot.sh."""
    name, class_x = "sl", 250
    menu = ((165, 92, "left", 4), (64, 52, "right", 1.5), (110, 57, "left", 4))

    def __init__(self):
        import kitdrive
        self.k = kitdrive

    def click(self, x, y, how="left", wait=0.8):
        self.k.click(x, y, how, wait)

    def park(self):
        for _ in range(14):
            px, py = self.k.pointer()
            if abs(px - PARK[0]) <= 1 and abs(py - PARK[1]) <= 1:
                break
            subprocess.run(["xdotool", "mousemove_relative", "--", str(PARK[0] - px), str(PARK[1] - py)])
            time.sleep(0.15)

    def sheet(self):
        s = self.k.creation()
        return s["race"], [c for c in s["classes"] if c]

    def shot(self, path):
        self.k.shot(path)


class Ravager:
    """Wake of the Ravager: ravclick.py's clicks, the sheet being made (far DS:1429h) and the window's grab."""
    name, class_x = "rav", 255
    menu = ((160, 92, "left", 4), (70, 56, "right", 2), (110, 57, "left", 4))

    def __init__(self):
        import argparse
        sys.path.insert(0, os.path.join(PT, "..", "obsidian-edition"))
        from dsloader.__main__ import connect
        from dsloader import game
        work = os.environ.get("PLAYTEST_WORK", "/tmp/playtest")
        os.environ.setdefault("DISPLAY", ":55")
        self.pid = int(open(os.path.join(work, "rav.pid")).read())
        self.g = connect(argparse.Namespace(pid=self.pid, host_base=None))
        self.ds = game.find_data_segment(self.g)
        self.window = subprocess.run(["xdotool", "search", "--pid", str(self.pid)], capture_output=True,
                                     text=True, timeout=10).stdout.split()[-1]

    def click(self, x, y, how="left", wait=1.0):
        subprocess.run(["python3", os.path.join(PT, "ravclick.py"), str(x), str(y), how, str(self.pid)],
                       capture_output=True, timeout=30)
        time.sleep(wait)

    def park(self):
        self.click(PARK[0], PARK[1], "none", 0.3)

    def sheet(self):
        off, seg = struct.unpack("<HH", self.g.read(self.ds * 16 + 0x1429, 4))
        s = self.g.read(seg * 16 + off, 0x42)
        return s[0x12], [c for c in s[0x1B:0x1E] if c]

    def shot(self, path):
        grab = path + ".grab.png"
        subprocess.run(["import", "-window", self.window, grab], timeout=20)
        native(grab, path)
        os.remove(grab)


def run(game, out, plan, menu):
    os.makedirs(out, exist_ok=True)
    if menu:
        for x, y, how, wait in game.menu:
            game.click(x, y, how, wait)
    at, failed = 0, 0
    for figure, builds in plan:
        for _ in range((figure - at) % 14):
            game.click(40, 60, wait=1.2)
        at = figure
        for build in builds:
            for c in game.sheet()[1]:  # the classes picked go off before the build's go on
                game.click(game.class_x, CLASS_Y[c])
            for c in build:
                game.click(game.class_x, CLASS_Y[c])
            game.park()
            time.sleep(0.8)
            name = f"{game.name}-{figure}-{'-'.join(map(str, build)) or '0'}.png"
            game.shot(os.path.join(out, name))
            race, classes = game.sheet()
            took = sorted(classes) == sorted(build)
            failed += not took
            print(f"{name}: race {race}, classes {classes}{'' if took else '  DID NOT TAKE'}", flush=True)
    return failed


def main(argv):
    if len(argv) == 4 and argv[1] == "diff":
        count, box = diff(argv[2], argv[3])
        print(f"{count} pixels of the painting differ" + (f", box {box}" if box else ""))
        return 0
    args = [a for a in argv[1:] if a != "--menu"]
    if len(args) < 3 or args[0] not in ("sl", "rav"):
        raise SystemExit(__doc__)
    plan = []
    for part in args[2:]:
        figure, builds = part.split(":")
        plan.append((int(figure), [tuple(int(c) for c in b.split("-") if c != "0") for b in builds.split(",")]))
    game = Lands() if args[0] == "sl" else Ravager()
    return 1 if run(game, args[1], plan, "--menu" in argv) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
