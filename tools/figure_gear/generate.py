"""Build the offline review from the source artwork and the game folders."""

from common import *
import subprocess


def validate():
    import hashlib

    paths = sorted(p for p in out.rglob("*") if p.suffix in (".gif", ".png"))
    assert len(paths) == 289, len(paths)
    for path in paths:
        with Image.open(path) as im:
            if path.suffix == ".png":
                im.verify()
                continue
            assert path.stat().st_size < 2000000
            expected = 180 if path.parent == out else 160
            for i in range(im.n_frames):
                im.seek(i)
                im.load()
                assert im.info["duration"] == expected, (path, i)
    for game, name in [("sl", "command"), ("wake", "company")]:
        full = Image.open(out / "five" / f"{game}-{name}.gif")
        rear = Image.open(out / "five" / f"{game}-rear.gif")
        assert full.n_frames == 21 and rear.n_frames == 7
        for i in range(7):
            full.seek(14 + i)
            rear.seek(i)
            assert full.convert("RGB").tobytes() == rear.convert("RGB").tobytes(), (
                game,
                i,
            )
    for p in paths:
        print(hashlib.sha256(p.read_bytes()).hexdigest(), p.relative_to(out))


if __name__ == "__main__":
    if "--check" not in sys.argv:
        children = [
            subprocess.Popen(
                [sys.executable, "-c", f"import {name}; {name}.render()"],
                env=dict(os.environ, PYTHONPATH=str(Path(__file__).parent)),
                stdout=sys.stderr,
            )
            for name in ("party", "player_loops", "npc_loops")
        ]
        codes = [p.wait() for p in children]
        if any(codes):
            raise SystemExit(str(codes))
    validate()
