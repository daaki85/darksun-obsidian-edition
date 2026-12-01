"""buildcheck_syms.py: read NASM symbol maps for the two DOS helpers."""
import os
import subprocess
import tempfile

DOS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "obsidian-edition", "dos")


def build_map(asm: str):
    """{section: {label: offset}} and {equ: value} of dos/ASM, from nasm's symbol map."""
    with tempfile.TemporaryDirectory() as tmp:
        src, out, mp = (os.path.join(tmp, n) for n in ("m.asm", "m.exe", "m.map"))
        with open(os.path.join(DOS, asm)) as f:
            source = f.read()
        with open(src, "w") as f:
            f.write(f"[map symbols {mp}]\n" + source)
        run = subprocess.run(["nasm", "-f", "bin", "-I", DOS + "/", "-o", out, src], capture_output=True, text=True)
        if run.returncode:
            raise AssertionError(run.stderr)
        with open(mp) as f:
            listing = f.read()
    sections, equs = {}, {}
    for block in listing.split("---- Section ")[1:]:
        name = block.split()[0]
        for line in block.splitlines()[1:]:
            parts = line.split()
            if len(parts) == 3 and all(c in "0123456789ABCDEF" for c in parts[1]):
                sections.setdefault(name, {})[parts[2]] = int(parts[1], 16)
    for line in listing.split("No Section")[1].split("---- Section")[0].splitlines():
        parts = line.split()
        if len(parts) == 2 and all(c in "0123456789ABCDEF" for c in parts[0]):
            equs[parts[1]] = int(parts[0], 16)
    return sections, equs


def symbols():
    sections, equs = build_map("dsclog.asm")
    return sections["image"], equs


def rav_helper(guest):
    """Get the installed DSCLOG2 segment from its interrupt vector and its image symbols."""
    segment = int.from_bytes(guest.read(0xF5 * 4 + 2, 2), "little")
    sections, _ = build_map("dsclog2.asm")
    return segment * 16, sections["image"]
