#!/usr/bin/env python3
"""run_tests.py: the mod's tests, each file a process of its own and several at a time.

    python .github/scripts/run_tests.py                       every file, one process a core
    python .github/scripts/run_tests.py --part 2/3            the second of three parts (a machine each)
    python .github/scripts/run_tests.py --total COUNTS 13     the parts' counts together: every file in
                                                              one part, at most 13 tests skipped

A file runs as `python -m unittest discover -s tests -p FILE` in obsidian-edition, so the tests counted are
those of the one long run (tests/*.py's load_tests say which). --counts FILE writes what ran and what was
skipped, for --total. Without the games' files over a thousand tests skip and the run still passes: --total's
limit is what catches that. Where there is Xvfb, each file running at a time has a screen for itself: on one screen
a window of one file's tests takes the keyboard from another's. The parts are even by test-times.txt beside this; a new file needs no line there.
"""
import argparse
import contextlib
import json
import os
import queue
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
MOD = HERE.parents[1] / "obsidian-edition"
LONGEST = 30 * 60  # seconds a file may take before it is stopped


def test_files():
    return sorted(p.name for p in (MOD / "tests").glob("test_*.py"))


def times():
    lines = (HERE / "test-times.txt").read_text(encoding="utf-8").splitlines()
    return {name + ".py": int(seconds) for name, seconds in (line.split() for line in lines if not line.startswith("#"))}


def parts(files, count):
    """FILES in COUNT parts of about the same time, the longest files first in each."""
    known = times()
    out = [[] for _ in range(count)]
    load = [0] * count
    for name in sorted(files, key=lambda n: (-known.get(n, 1), n)):
        least = load.index(min(load))
        out[least].append(name)
        load[least] += known.get(name, 1)
    return out


@contextlib.contextmanager
def screens(count):
    """COUNT environments, one for each file running at a time: each with an Xvfb screen for itself, or all the same
    where there is no Xvfb (Windows). test_viewer_settings' windows took the keyboard from test_viewer_large_text's.
    -noreset: a screen otherwise starts over as its last window closes, and turns the next one away while it does
    (test_pagescreen, 2026-12-31)."""
    free, servers = queue.Queue(), []
    try:
        for _ in range(count):
            env = dict(os.environ)
            if shutil.which("Xvfb"):
                told, tell = os.pipe()
                servers.append(subprocess.Popen(["Xvfb", "-displayfd", str(tell), "-screen", "0", "1280x1024x24", "-noreset"],
                                                pass_fds=(tell,), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
                os.close(tell)
                with open(told, encoding="ascii") as f:
                    env["DISPLAY"] = ":" + f.readline().strip()  # (written once it is ready)
            free.put(env)
        yield free
    finally:
        for server in servers:
            server.terminate()
            server.wait()


def run_file(name, free):
    """(name, passed, tests run, tests skipped, seconds, output)"""
    start, env = time.monotonic(), free.get()
    try:
        done = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", name], cwd=MOD, env=env,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=LONGEST)
        code, output = done.returncode, done.stdout
    except subprocess.TimeoutExpired as e:
        code, output = 1, (e.stdout or b"") + f"\nstopped after {LONGEST} seconds".encode()
    finally:
        free.put(env)
    text = output.decode("utf-8", "replace")
    ran = re.findall(r"^Ran (\d+) tests? in ", text, re.M)
    skipped = re.findall(r"^(?:OK|FAILED) \(.*?skipped=(\d+)", text, re.M)
    passed = code == 0 and bool(ran)  # (a process that ended before its tests did is no pass)
    return name, passed, int(ran[-1]) if ran else 0, int(skipped[-1]) if skipped else 0, time.monotonic() - start, text


def run(files, jobs, counts):
    failed, ran, skipped, start = [], 0, 0, time.monotonic()
    with screens(jobs) as free, ThreadPoolExecutor(jobs) as pool:
        for work in as_completed([pool.submit(run_file, name, free) for name in files]):
            name, passed, tests, left, seconds, text = work.result()
            ran, skipped = ran + tests, skipped + left
            print(f"{'ok    ' if passed else 'FAILED'} {name}: {tests} tests, {left} skipped, {seconds:.0f} s", flush=True)
            if not passed:
                failed.append(name)
                print(text, flush=True)
    print(f"\n{len(files)} files, {ran} tests, {skipped} skipped, in {time.monotonic() - start:.0f} s")
    if counts:
        Path(counts).write_text(json.dumps({"files": sorted(files), "ran": ran, "skipped": skipped}), encoding="utf-8")
    if failed:
        print("FAILED: " + " ".join(sorted(failed)))
    return bool(failed)


def total(folder, most_skipped):
    found = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(Path(folder).rglob("*.json"))]
    files = [name for part in found for name in part["files"]]
    ran, skipped = sum(part["ran"] for part in found), sum(part["skipped"] for part in found)
    print(f"{len(found)} parts, {len(files)} files, {ran} tests, {skipped} skipped")
    wrong = []
    if sorted(files) != test_files():
        wrong.append(f"not every test file ran once: {sorted(set(test_files()) ^ set(files)) or 'some ran twice'}")
    if skipped > most_skipped:
        wrong.append(f"{skipped} tests skipped, more than {most_skipped}: were the games' files there?")
    for line in wrong:
        print("::error::" + line)
    return bool(wrong)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--part", default="1/1", help="N/COUNT")
    parser.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    parser.add_argument("--counts")
    parser.add_argument("--total", nargs=2, metavar=("FOLDER", "MOST_SKIPPED"))
    args = parser.parse_args()
    if args.total:
        return total(args.total[0], int(args.total[1]))
    number, count = map(int, args.part.split("/"))
    if not 1 <= number <= count:
        parser.error("--part is N/COUNT, N from 1 to COUNT")
    return run(parts(test_files(), count)[number - 1], args.jobs, args.counts)


if __name__ == "__main__":
    sys.exit(main())
