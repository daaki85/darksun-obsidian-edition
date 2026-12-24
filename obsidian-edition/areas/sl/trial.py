"""Build, check and remove the Grey Isles maps in an isolated Shattered Lands copy."""
import argparse
import json
import shutil
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

CAMPAIGN = Path(__file__).resolve().parent
sys.path.insert(0, str(CAMPAIGN.parents[1]))
from dsloader import areas, gff, launch

# The pass (20), Act 1's three maps (19, 1, 22) and the later acts' seven (36, 24, 16, 25, 37, 12, 21) and the crossing between them (49).
AREAS = (20, 19, 1, 22, 36, 24, 16, 25, 37, 12, 21, 49)


def trial(source):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        game = root / "game"
        game.mkdir()
        for path in source.iterdir():
            if path.is_file() and path.suffix.lower() in (".exe", ".gff"):
                shutil.copyfile(path, game / path.name)
        dos = root / "dos"
        dos.mkdir()
        for path in Path(launch.DOS_DIR).iterdir():
            if path.suffix.upper() in (".EXE", ".COM") and path.name.upper() != launch.PATCHED_EXE:
                shutil.copyfile(path, dos / path.name)
        active = root / "areas" / "sl"
        marker = dos / "sl-areas.json"

        def build():
            problem = launch.prepare_patched_game(str(game), dict(launch.SWITCH_DEFAULTS))
            if problem or launch.left_out_line():
                raise RuntimeError(problem or launch.left_out_line())
            return gff.read_gff((dos / "GPLDATA.GFF").read_bytes())

        with patch.object(launch, "DOS_DIR", str(dos)), patch.object(areas, "LAYOUTS", active.parent):
            ridge = dos / "RGN14.GFF"

            def ridge_copy():
                return ridge.read_bytes() if ridge.exists() else None

            clean = build()
            original = ridge_copy()
            before = [(dos / f"RGN{n:02X}.GFF").exists() for n in AREAS[1:]]
            shutil.copytree(CAMPAIGN, active, ignore=shutil.ignore_patterns("draj-*.json"))  # (this trial is the Isles' alone)
            campaign = build()
            if set(json.loads(marker.read_bytes())) != {str(n) for n in AREAS}:
                raise RuntimeError("Expected the pass and all eleven Grey Isles areas")
            if ridge_copy() == original or not ridge.exists():
                raise RuntimeError("Missing pass in area 20")
            regions = [dos / f"RGN{n:02X}.GFF" for n in AREAS[1:]]
            for n, path in zip(AREAS[1:], regions):
                if ("GMAP", n) not in gff.read_gff(path.read_bytes()):
                    raise RuntimeError(f"Missing grid in {path.name}")
            for key in (("MAS ", 20), ("GPL ", 78), ("GPL ", 211), ("GPL ", 212)):
                if clean[key] == campaign[key]:
                    raise RuntimeError(f"Missing hook in {key}")
            active.rename(root / "removed")
            if (build() != clean or ridge_copy() != original or marker.exists()
                    or any(p.exists() != was for p, was in zip(regions, before))):
                raise RuntimeError("Removing the campaign did not restore the clean build")
    print("Built the pass and the Grey Isles' eleven areas. Restored area 20, Laussa and the sage. Removed temporary files.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Shattered Lands game directory")
    trial(parser.parse_args().folder)
