# arrivalfilm.py OUT AREA [COL ROW] [--rav]: film the party's coming into an area, to see a flash of wrong colours.
# startat.py makes the jump (or the shell command in $FOOT, run from playtest/: a walk through a real exit) while the
# window is filmed for 22 s at 25 frames a second into the folder OUT (frames that differ from the one before, as
# fNNNN.png). Beside it, every 10 ms, the area's number, the hour's table (nighttint.py), the helper's copy of the
# palette, the leader's x and the combat log's panel are read, and each change printed with its second. Then each
# frame's mean brightness and its bright pink pixels (at 320x200's scale), and last the verdict: the most pink in a
# frame, whether the table that the area's first picture went through is the one it kept (not so either where the area
# cycles colours of its own, as the sequel's museum), and whether the screen's colours are those of its file. See the hour with gameclock.py / ravclock.py first: at night every
# wrong table shows, by day only one from an area with other colours. Works on DOSBox and Recompiled.
#
#   sh loadsave.sh pens-after-arena; python3 arrivalfilm.py /tmp/playtest/film 0x2E 83 90
#   sh ravload.sh ravager-roost; python3 arrivalfilm.py /tmp/playtest/film --rav 0x3C 39 24
import hashlib
import os
import struct
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "obsidian-edition")]
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

import startat  # noqa: E402
from dsloader import areapalette, combatlog, freeze, launch, nighttint  # noqa: E402
from dsloader.files import find_file  # noqa: E402

SECONDS, RATE = 22, 25


def main() -> None:
    rav = "--rav" in sys.argv
    out, area, *square = [a for a in sys.argv[1:] if a != "--rav"]
    os.makedirs(out, exist_ok=True)
    for name in os.listdir(out):
        if name.startswith("f") and name.endswith(".png"):
            os.remove(os.path.join(out, name))
    game = startat.RAV if rav else startat.SL
    guest, pid, ds, _ = startat.attach(game)
    header = freeze.find_header(guest.read(0, 0x110000))
    at = nighttint.NightTint(night_off=2138 if rav else 1901).address(guest, header)

    def word(place: int) -> int:
        return struct.unpack("<H", guest.read(place, 2))[0]

    screen = word(header + combatlog.TSR_FAR_SEG) * 16 + word(header + combatlog.TSR_DAC)

    def short(place: int, size: int) -> str:
        return hashlib.md5(guest.read(place, size)).hexdigest()[:6]

    def state() -> tuple:
        return (word(ds + game.region), guest.read(at, 1)[0], short(at + 1, 256), short(screen, 768),
                word(ds + game.leader), word(header + combatlog.TSR_PANEL_ON))

    shape = subprocess.run(["xdotool", "getwindowgeometry", "--shell", startat.window(pid)],
                           capture_output=True, text=True).stdout
    where = dict(line.split("=") for line in shape.split())
    w, h = int(where["WIDTH"]), int(where["HEIGHT"])
    raw = os.path.join(out, "raw")
    began = time.time()
    film = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "x11grab", "-framerate", str(RATE),
                             "-video_size", f"{w}x{h}", "-i", f"{os.environ['DISPLAY']}+{where['X']},{where['Y']}",
                             "-t", str(SECONDS), "-pix_fmt", "rgb24", "-f", "rawvideo", raw], stdin=subprocess.DEVNULL)
    move = (["sh", "-c", os.environ["FOOT"]] if os.environ.get("FOOT") else
            [sys.executable, os.path.join(HERE, "startat.py"), area, *square] + (["--rav"] if rav else []))
    walk = subprocess.Popen(move, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=HERE)
    seen = []
    while time.time() - began < SECONDS + 0.5:
        now = state()
        if not seen or now != seen[-1][1]:
            seen.append((time.time() - began, now))
        time.sleep(0.01)
    film.wait()
    print(walk.communicate()[0])
    for second, (region, on, table, dac, x, panel) in seen:
        print(f"{second:7.3f} area {region:#04x} night {on} table {table} screen's palette {dac} x {x} panel {panel}")

    frames = np.memmap(raw, dtype=np.uint8, mode="r").reshape(-1, h, w, 3)
    before, most = None, 0
    for i, frame in enumerate(frames):
        if before is not None and (frame != before).mean() < 0.004:
            continue
        before = frame
        r, g, b = (frame[..., k] for k in range(3))
        pink = int(((r > 150) & (b > 150) & (g < 90)).sum()) * 64000 // (w * h)
        most = max(most, pink)
        print(f"frame {i} at {i / RATE:.2f} s: brightness {frame.mean():.0f}, pink {pink}")
        Image.fromarray(np.array(frame)).save(os.path.join(out, f"f{i:04d}.png"))
    del frames
    os.remove(raw)

    region = seen[-1][1][0]
    came = next((i for i, (_, s) in enumerate(seen) if s[0] == region), 0)
    drawn = next((s for _, s in seen[came + 1:] if s[3] != seen[came][1][3]), seen[-1][1])  # (the palette read anew)
    kept = "the area's own from its first picture" if drawn[1:3] == seen[-1][1][1:3] else "CHANGED AFTER IT WAS DRAWN"
    folder = os.path.join(os.environ.get("PLAYTEST_WORK", "/tmp/playtest"), "rav" if rav else "inst")
    name = f"RGN{region:03X}.GFF" if rav else "GPLDATA.GFF"
    own = areapalette.read([find_file(f, name) for f in (launch.DOS_DIR, folder)], region)
    shown = guest.read(screen, 768)
    print(f"VERDICT area {region:#04x}: most pink {most}, table {kept}, "
          + ("no palette in the files" if own is None else "the screen's colours the file's"
             if areapalette.colours(own) == areapalette.colours(shown) else "THE SCREEN'S COLOURS NOT THE FILE'S"))


if __name__ == "__main__":
    main()
