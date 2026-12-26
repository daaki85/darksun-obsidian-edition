"""build.py SL_DIR WAKE_DIR: dsloader/idle.py's SL_STEPPER and WAKE_STEPPER, made from stepper.asm (nasm) and the games' DSUN.EXE.

Each part is as long as the game's own code it replaces; the word DOS relocates in the third (a far call's segment) stays the game's."""
import subprocess
import sys
import tempfile
from pathlib import Path

ROUTINE = (0x256D9, 0x29837)
PARTS = (((0x25723, 0x25760), (0x2576F, 0x25772), (0x257EF, 0x25853), (0x258B2, 0x258F9), (0x258FC, 0x25961)),
         ((0x29884, 0x298C1), (0x298D0, 0x298D3), (0x2996C, 0x299D0), (0x29A34, 0x29A7B), (0x29A7E, 0x29AF4)))
RELOCATED = 2, 0x37  # (the part, the place in it)


def parts(wake, folder):
    """(file offset, the game's bytes, ours) for each part."""
    with tempfile.TemporaryDirectory() as made:
        out = Path(made, "stepper.bin")
        subprocess.run(["nasm", f"-DWAKE={wake}", "-f", "bin", "-o", out, Path(__file__).with_name("stepper.asm")], check=True)
        ours = out.read_bytes()
    game = Path(folder, "DSUN.EXE").read_bytes()
    for n, (start, end) in enumerate(PARTS[wake]):
        old, new = game[start:end], bytearray(ours[start - ROUTINE[wake]:end - ROUTINE[wake]])
        if n == RELOCATED[0]:
            new[RELOCATED[1]:RELOCATED[1] + 2] = old[RELOCATED[1]:RELOCATED[1] + 2]
        yield start, old, bytes(new)


if __name__ == "__main__":
    for wake, folder in enumerate(sys.argv[1:3]):
        print(("SL", "WAKE")[wake] + "_STEPPER = (")
        for at, old, new in parts(wake, folder):
            print(f'    (0x{at:X}, "{old.hex()}",\n     "{new.hex()}"),')
        print(")")
