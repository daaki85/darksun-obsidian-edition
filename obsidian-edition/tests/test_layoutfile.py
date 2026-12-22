"""Every map layout here is saved in the area editor's one format, so that a change shows as a few lines."""
import json
import sys
import unittest
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FOLDER))
from dsloader import layoutfile  # noqa: E402


class Layouts(unittest.TestCase):
    def test_one_format(self):
        files = [f for top in ("areas", "grey-isles/areas", "draj/areas") for f in (FOLDER / top).glob("*/*.json")]
        self.assertTrue(files)
        for path in files:
            with self.subTest(path.name):
                text = path.read_text(encoding="utf-8")
                self.assertTrue(text == layoutfile.text(json.loads(text)), "from obsidian-edition/ run: python -m "
                                f"dsloader.layoutfile {path.relative_to(FOLDER).as_posix()}")


if __name__ == "__main__":
    unittest.main()
