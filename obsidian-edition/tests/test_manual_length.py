"""Only invented pages and guidelines. The real manual's length never affects the tests."""

import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import manual_length as length  # noqa: E402


class ManualLengthTests(unittest.TestCase):
    def test_headings_and_visible_words(self):
        page = length.manual.Page("""# Title
Start here.

## Contents
Skip this.

## Travel
[Go north](map.html) with **two** half-giants. ![A map](map.png)

### Water
Don't stop.

```
## Fake heading
```

## Travel
Return.
""")
        html = f'<header><div class="intro">{page.opening}</div></header><nav>Menu</nav><main>{page.body}</main>'
        self.assertEqual(list(length.counts("guide.html", html)), [
            ("guide.html", 2, 0), ("guide.html#travel", 5, 0),
            ("guide.html#water", 2, 0), ("guide.html#travel-1", 1, 0)])

    def test_sentence_boundaries(self):
        short = "word " * 24 + "end"
        long = "one\n" + short
        html = (f'<main><section id="news">\n<h2>News</h2><p>{short}. {long}? {long}!</p>'
                f'<ul><li>{short}</li><li>{short}</li></ul>'
                f'<table><tr><td>{short}</td><td>{short}</td></tr></table></section></main>')
        self.assertEqual(list(length.counts("changes.html", html)), [("changes.html#news", 177, 2)])

    def test_report_orders_and_empty_guidelines(self):
        rows = [("a#one", 100, 2), ("a#two", 80, 3), ("b#one", 10, 0), ("b#two", 6, 0)]
        limits = length.guidelines(["# comment", "", "a#one 99", "a#two 70", "b#one 10"])
        output = io.StringIO()
        with redirect_stdout(output):
            length.report(rows, limits)
        over, new, long = output.getvalue().split("\n\n")
        self.assertLess(over.index("+10  80/70"), over.index("+1  100/99"))
        self.assertNotIn("b#one", output.getvalue())
        self.assertIn("6  b#two", new)
        self.assertLess(long.index("a#two"), long.index("a#one"))
        output = io.StringIO()
        with redirect_stdout(output):
            length.report(rows, length.guidelines(["# empty"]))
        self.assertIn("No guideline (4 sections", output.getvalue())
