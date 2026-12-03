"""Exercise the mod's own 16-bit size/format routines on a captured inventory line.

python wide_damage_review.py sl 81 1D8+13   (requires nasm and Unicorn)
Use type 65535 for an attack without an item. Does not open or modify a game.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
from unicorn.x86_const import UC_X86_REG_BP, UC_X86_REG_SI, UC_X86_REG_SP

DOS = Path(__file__).resolve().parents[1] / "obsidian-edition/dos"


def assembled(game):
    rav = game == "rav"
    pre = "sz" if rav else "sl"
    source = (DOS / ("dsclog2.asm" if rav else "dsclog.asm")).read_text()
    def section(start, end):
        i = source.index("\n" + start) + 1
        return source[i:source.index("\n" + end, i)] + "\n"

    change = "sz_change" if rav else "sl_change_t"
    asm = f"""bits 16
org 100h
{pre.upper()}_TEXT equ 2eh
call {change}
jc done
call {pre}_parse
jc done
mov di, 9000h
call {pre}_write
done: hlt
tail_fs: push cs
pop fs
ret
"""
    if rav:
        asm += "HAMMER_TYPE equ 95\nKIND_TYPES equ 147\n"
        asm += section("sz_change:", "; SZ_PARSE") + section("rav_large:", "LARGE_MOST")
    else:
        asm += "HAMMER_TYPE equ 30\n"
        asm += section("sl_change_t:", "rear_fresh_far:") + section("KIND_TYPES equ 159", "; AD&D's class tables")
    asm += section("large_dice   db", "section tailz" if rav else "is_large:")
    asm += section(pre + "_parse:", "; SIZE_PRE")
    asm += section(pre + "_number:", pre + "_bonus  dw") + pre + "_bonus dw 0\n"
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "size.asm"
        binary = src.with_suffix(".bin")
        src.write_text(asm)
        subprocess.run(["nasm", "-f", "bin", "-o", binary, src], check=True)
        return binary.read_bytes()


def format_large(code, item_type, small):
    cpu = Uc(UC_ARCH_X86, UC_MODE_16)
    cpu.mem_map(0, 65536)
    cpu.mem_write(0x100, code)
    cpu.mem_write(0x8000, small.encode("ascii") + b"\0")
    cpu.mem_write(0x9000, small.encode("ascii") + b"\0")
    cpu.reg_write(UC_X86_REG_BP, 0x802E)
    cpu.reg_write(UC_X86_REG_SP, 0xFF00)
    cpu.reg_write(UC_X86_REG_SI, item_type)
    cpu.emu_start(0x100, 65535, count=10000)
    return bytes(cpu.mem_read(0x9000, 64)).split(b"\0")[0].decode("ascii")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("game", choices=["sl", "rav"])
    p.add_argument("type", type=int)
    p.add_argument("small")
    args = p.parse_args()
    print(format_large(assembled(args.game), args.type, args.small))
