# soundheard.py [--rav] [--dosbox] RAW START END N...: which of Shattered Lands' own sounds N (--rav: Wake of the Ravager's) are in a
# recording of Recompiled (PT_AUDIO=RAW, 16-bit stereo at 49,716 Hz; --dosbox: DOSBox's, at 44,100), between two byte offsets. Music plays over them, so a sound that is there reads
# r 0.15 to 0.25 and one that isn't 0.03 or less: always give one or two others to compare. Needs numpy.
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "obsidian-edition"))
from dsloader import areas, areasounds  # noqa: E402

RATE = 44100 if "--dosbox" in sys.argv else 49716
RAV = "--rav" in sys.argv
sys.argv = [a for a in sys.argv if a not in ("--rav", "--dosbox")]
stock = (areas.Stock(Path(os.environ.get("DSUN_WOTR", "/tmp/playtest/rav")), "wotr") if RAV
         else areas.Stock(Path(os.environ.get("DSUN_SL", "/tmp/playtest/inst")), "sl"))
clips = areasounds.recorded(stock)
raw = np.memmap(sys.argv[1], dtype="<i2", mode="r")
start, end = int(sys.argv[2]) // 4 * 2, min(int(sys.argv[3]) // 4 * 2, len(raw) // 2 * 2)
heard = np.asarray(raw[start:end], float).reshape(-1, 2).mean(1)
energy = np.cumsum(np.r_[0, heard ** 2])
for n in map(int, sys.argv[4:]):
    rate, data = areasounds.samples(clips[n])
    clip = np.frombuffer(data, np.uint8).astype(float) - 128
    clip = np.interp(np.arange(0, len(clip), rate / RATE), np.arange(len(clip)), clip)
    clip -= clip.mean()
    places = len(heard) - len(clip)
    if places < 1:
        print(n, "the stretch is shorter than the sound")
        continue
    size = 1 << int(np.ceil(np.log2(len(heard) + len(clip))))
    match = np.fft.irfft(np.fft.rfft(heard, size) * np.conj(np.fft.rfft(clip, size)), size)[:places]
    loud = np.sqrt(np.maximum(energy[len(clip):len(clip) + places] - energy[:places], 1))
    match /= loud * np.linalg.norm(clip)
    at = int(np.abs(match).argmax())
    print(n, f"r {match[at]:.2f} at byte {start * 2 + at * 4}, {len(clip) / RATE:.1f} s long")
