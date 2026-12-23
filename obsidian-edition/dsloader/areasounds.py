"""The games' sounds for a layout's script: where each is heard in the game, and playing one on this computer."""
import collections
import io
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import wave

from . import areapowers, areas, gpl, sounds

SPELL_RECORDS, SPELL_SIZE = 0x41F70, 32  # SL's DSUN.EXE: spell S's record is at SPELL_RECORDS + SPELL_SIZE * S
MOMENTS = ((0x0F, "cast"), (0x13, "in flight"), (0x16, "taking hold"))  # a spell record's three sounds
SPELLS = {"sl": 138, "wotr": 235}  # the wizard and priest spells are the numbers below
OWN = {"sl": {sounds.HIDE_SOUND: "Someone hides", sounds.PICK_SOUND: "A pocket is picked"},
       "wotr": {sounds.RAV_HIDE_SOUND: "Someone hides", sounds.RAV_PICK_SOUND: "A pocket is picked"}}
PLAYERS = (("paplay",), ("aplay", "-q"), ("afplay",))  # Linux's two and the Mac's


def recorded(stock):
    """{number: sound file} of what the game has and what the mod adds."""
    made = sounds.rav_chunks() if stock.game == "wotr" else sounds.chunks()
    return {n: chunk for source in (stock.resources, made) for (kind, n), chunk in source.items() if kind == "BVOC"}


def beside(ops, at):
    """The words shown next to a sound in a script: those after it, else those before."""
    after = ops[at + 1:at + 5]
    for op in (*after, *reversed(ops[max(0, at - 4):at])):
        if op.code == 0x4F and op.args[-1][0] == "str" and op.args[-1][1].strip():
            return op.args[-1][1].strip()
    return None


def spell_records(stock):
    if stock.game == "wotr":
        return {n: stock.resources.get(("DATA", n), b"") for n in range(SPELLS["wotr"])}
    data = stock.files["DSUN.EXE"].read_bytes()
    return {n: data[SPELL_RECORDS + SPELL_SIZE * n:][:SPELL_SIZE] for n in range(1, SPELLS["sl"])}


def heard(stock):
    """{number: [where the game plays it]}, the plainest first."""
    found, places = collections.defaultdict(list), collections.defaultdict(list)
    for n, words in OWN[stock.game].items():
        found[n].append(words)
    for spell, record in spell_records(stock).items():
        for at, moment in MOMENTS:
            if len(record) >= SPELL_SIZE and record[at] not in (0, 0xFF):
                found[record[at]].append(f"{areapowers.spell_name(stock, spell)} {moment}")
    scripts, fields = gpl.load_scripts(stock.files["GPLDATA.GFF"].read_bytes())
    for (kind, n), script in sorted(scripts.items()):
        try:
            ops = list(gpl.walk(gpl.decode(script, fields)))
        except areas.ERRORS:
            continue
        for i, op in enumerate(ops):
            if op.code == 0x5D and op.args[0][0] == "n":
                words = beside(ops, i)
                if words:
                    found[op.args[0][1]].insert(0, f'"{" ".join(words.split())}"')
                else:
                    places[op.args[0][1]].append(f"Area {n}" if kind == "MAS " else f"Script {n}")
    return {n: list(dict.fromkeys(found[n] + places[n])) for n in {*found, *places}}


def samples(chunk):
    """(rate, 8-bit samples) of a Creative Voice File."""
    at, rate, out = struct.unpack_from("<H", chunk, 20)[0], sounds.RATE, b""
    while at + 4 <= len(chunk) and chunk[at]:
        kind, size = chunk[at], int.from_bytes(chunk[at + 1:at + 4], "little")
        body = chunk[at + 4:at + 4 + size]
        if kind == 1:
            rate, body = round(1000000 / (256 - body[0])), body[2:]
        if kind in (1, 2):
            out += body
        at += 4 + size
    return rate, out


def seconds(chunk):
    rate, data = samples(chunk)
    return len(data) / rate


def wav(chunk):
    rate, data = samples(chunk)
    out = io.BytesIO()
    with wave.open(out, "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(1)
        f.setframerate(rate)
        f.writeframes(data)
    return out.getvalue()


class Player:
    """Plays one sound at a time, and tidies up after itself."""

    def __init__(self):
        self.running = self.folder = None

    def play(self, chunk):
        self.stop()
        self.folder = self.folder or tempfile.TemporaryDirectory(prefix="dsun-sound-")
        path = os.path.join(self.folder.name, "sound.wav")
        with open(path, "wb") as f:
            f.write(wav(chunk))
        if sys.platform == "win32":
            import winsound
            winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)
            return
        command = next((c for c in PLAYERS if shutil.which(c[0])), None)
        if not command:
            raise OSError("This computer has no program to play a sound with (paplay or aplay)")
        self.running = subprocess.Popen([*command, path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def stop(self):
        if sys.platform == "win32":
            import winsound
            winsound.PlaySound(None, 0)
        elif self.running:
            self.running.terminate()
            self.running.wait()
            self.running = None

    def close(self):
        self.stop()
        if self.folder:
            self.folder.cleanup()
            self.folder = None
