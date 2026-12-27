"""build.py SL_DIR WAKE_DIR: dsloader/idle.py's SL_STEPPER and WAKE_STEPPER, made from stepper.asm (nasm) and the games' DSUN.EXE,
its SL_STANCE and WAKE_STANCE, from stance.asm, its SL_ORDER and WAKE_ORDER, from order.asm, and its SL_START and WAKE_START, from
start.asm.

Each part is as long as the game's own code it replaces; the word DOS relocates in the stepper's third (a far call's segment) stays
the game's."""
import subprocess
import sys
import tempfile
from pathlib import Path

ROUTINE = (0x256D9, 0x29837)
PARTS = (((0x25723, 0x25760), (0x2576F, 0x25772), (0x257EF, 0x25853), (0x258B2, 0x258F9), (0x258FC, 0x25961)),
         ((0x29884, 0x298C1), (0x298D0, 0x298D3), (0x2996C, 0x299D0), (0x29A34, 0x29A7B), (0x29A7E, 0x29AF4)))
RELOCATED = 2, 0x37  # (the part, the place in it)
STANCES = (((0x1C365, 0x1C3B8), (0x1C710, 0x1C72D), (0x1C734, 0x1C767)),
           ((0x1F7CE, 0x1F825), (0x1FBF2, 0x1FC11), (0x1FC44, 0x1FC65), (0x1FC6C, 0x1FC9D)))
SOURCES = {"STEPPER": ("stepper.asm", ROUTINE, PARTS, RELOCATED),
           "STANCE": ("stance.asm", (0x1C365, 0x1F7CE), STANCES, None),
           "ORDER": ("order.asm", (0x1AAE4, 0x1DD04), (((0x1AAE4, 0x1AB6C),), ((0x1DD04, 0x1DD8C),)), None),
           "START": ("start.asm", (0x256A4, 0x29740), (((0x256A4, 0x256CE),), ((0x29740, 0x2976A), (0x297DC, 0x2981D))), None)}  # (the source, where it starts, its parts)


def parts(wake, folder, source="STEPPER"):
    """(file offset, the game's bytes, ours) for each part."""
    name, starts, places, relocated = SOURCES[source]
    with tempfile.TemporaryDirectory() as made:
        out = Path(made, "stepper.bin")
        subprocess.run(["nasm", f"-DWAKE={wake}", "-f", "bin", "-o", out, Path(__file__).with_name(name)], check=True)
        ours = out.read_bytes()
    game = Path(folder, "DSUN.EXE").read_bytes()
    for n, (start, end) in enumerate(places[wake]):
        old, new = game[start:end], bytearray(ours[start - starts[wake]:end - starts[wake]])
        if relocated and n == relocated[0]:
            new[relocated[1]:relocated[1] + 2] = old[relocated[1]:relocated[1] + 2]
        yield start, old, bytes(new)


if __name__ == "__main__":
    for source in SOURCES:
        for wake, folder in enumerate(sys.argv[1:3]):
            print(("SL", "WAKE")[wake] + f"_{source} = (")
            for at, old, new in parts(wake, folder, source):
                print(f'    (0x{at:X}, "{old.hex()}",\n     "{new.hex()}"),')
            print(")")
