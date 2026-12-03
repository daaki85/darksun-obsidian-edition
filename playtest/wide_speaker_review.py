"""Audit the proposed speaker headings against local GPLDATA or Loader copies.

python playtest/wide_speaker_review.py GPLDATA.GFF GPLDAT2.GFF reports/2026-12-wide-speakers.md
A dash in the reviewed manifest means omit the heading draw call.
"""
import argparse
from collections import defaultdict
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "obsidian-edition"))
from dsloader import gff, gpl


def validate_heading(name):
    if name is not None and (not name.strip() or re.search(
            r"\d|\b(?:portrait|npc|speaker|unknown|resource|script|narrator)\b", name, re.I)):
        raise ValueError(f"Invalid speaker heading {name!r}")


def audit(path, label):
    data = path.read_bytes()
    scripts, fields = gpl.load_scripts(data)
    faces = {n for kind, n in gff.read_gff(data) if kind == "PORT"}
    sites = defaultdict(list)
    for (kind, number), script in sorted(scripts.items()):
        for op in gpl.walk(gpl.decode(script, fields)):
            if op.code == 0x54:
                arg = op.args[0]
                face = arg[1] if arg[0] == "n" else "dynamic"
                sites[face].append(f"{kind.strip()} {number}+{op.at:04X}")
    lines = [f"## {label}", "", f"{len(scripts)} GPL/MAS scripts decoded. "
             f"{len(faces)} portrait resources. {sum(map(len, sites.values()))} portrait selections, "
             f"including {len(sites['dynamic'])} computed selections.", "",
             "| Portrait | Proposed heading | Script and byte offset |", "|---|---|---|"]
    for face in [*sorted(faces | {s for s in sites if isinstance(s, int)} | {0}), "dynamic", "other"]:
        locations = ", ".join(sites.get(face, ())) or "No literal portrait selection"
        lines.append(f"| {face} | none | {locations} |")
    return lines


def check_table(lines):
    for row in lines:
        if not row.startswith("| ") or row.startswith("| Portrait"):
            continue
        _, _, cell, _, _ = row.split("|")
        value = cell.strip()
        validate_heading(None if value == "none" else value)
        if value != "none":
            raise ValueError("A named entry needs a reviewed story condition before publication")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sl", type=Path)
    parser.add_argument("rav", type=Path)
    parser.add_argument("report", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    lines = ["# Conversation speaker headings", "",
             "Both proposed styles leave the speech slab unnamed and start speech at its top. "
             "The carved option uses the game's reply prompt. This includes strangers, disguises, "
             "shared faces, narration, party portraits and conversations without a portrait.", "",
             "The table covers every PORT in the Loader copies and every decoded GPL/MAS portrait "
             "selection (opcode 54h). Numbers and script offsets identify records for review only. "
             "A computed portrait or a scene inheriting an earlier portrait takes the same unnamed path. "
             "Resource presence alone does not establish that a face is reachable. This is a static "
             "census, not a playthrough of every branch.", "",
             "The Loader's transcript resolver can return a player alias, a name learned in another "
             "conversation, or a numeric fallback. The host has no verified, save-specific speaker-name "
             "feed for these two builds. Even SL portrait 119, labelled The Announcer in the transcript, "
             "has no named exception here. A future exception needs a verified scene, a story disclosure "
             "condition in the current save and a test before its first permitted appearance.", ""]
    for label, path in [("Shattered Lands", args.sl), ("Wake of the Ravager", args.rav)]:
        lines += audit(path, label) + [""]
    check_table(lines)
    expected = "\n".join(lines)
    if args.check:
        check_table(args.report.read_text().splitlines())
        if args.report.read_text() != expected:
            raise SystemExit("The reviewed inventory differs from the local script and portrait census")
    else:
        args.report.write_text(expected)


if __name__ == "__main__":
    main()
