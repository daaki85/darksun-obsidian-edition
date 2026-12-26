"""Says whether gff._swap has a one-step swap on the drive of the temporary folder, and what it leaves."""
import os
import sys
import tempfile

sys.path.insert(0, os.getcwd())
from dsloader import gff  # noqa: E402

with tempfile.TemporaryDirectory() as folder:
    slot, new = os.path.join(folder, "SAVE01.SAV"), os.path.join(folder, "new")
    for path, data in ((slot, b"old"), (new, b"new")):
        with open(path, "wb") as f:
            f.write(data)
    os.utime(new, ns=(1_600_000_000_000_000_000,) * 2)
    out = gff._swap(new, slot)
    print(folder, "swap:", out, sorted(os.listdir(folder)), "time kept:", os.stat(slot).st_mtime_ns == 1_600_000_000_000_000_000)
    sys.exit(0 if out and open(out, "rb").read() == b"old" and open(slot, "rb").read() == b"new" else 1)
