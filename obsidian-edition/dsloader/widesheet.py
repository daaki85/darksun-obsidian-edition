"""Selected-party sheet text for Recompiled. A private directory belongs to one launch."""
import os
import struct
import tempfile

from . import creationinfo, game

_session = None
_pid = None
_last = None


def environment(env):
    global _session, _pid, _last
    if env.get("DS_WIDE") == "0":
        _session = _pid = _last = None
        return env
    try:
        _session = tempfile.TemporaryDirectory(prefix="darksun-sheet-")
    except OSError:
        _session = None
        return env
    _pid = _last = None
    env = dict(env, DS_WIDE_SHEETS=os.path.join(_session.name, "party"))
    creation = os.path.join(_session.name, "creation")
    if creationinfo.write(creation):  # (the creation board's class and kit panel)
        env["DS_WIDE_CREATION"] = creation
    return env


def started(pid):
    global _pid
    _pid = pid


def publish(log):
    global _last
    if _session is None or log.game is None:
        return
    guest = getattr(log.guest, "guest", log.guest)
    if guest.proc.pid != _pid:
        return
    path = os.path.join(_session.name, "party")
    records = []
    natural = []
    for member in range(game.PARTY_SIZE):
        sheet = log.game.sheet(member)
        classes = sheet[game.SHEET_CLASSES:game.SHEET_CLASSES + 3]
        names = " / ".join(game.CLASS_NAMES[c] for c in classes if c in game.CLASS_NAMES)
        kit = log.game.kit(member) if names else ""
        score = log.read_languages(member) if game.THIEF in classes else 255
        scores = (-128, -128)
        if names:
            attacks = log.game.weapon_hits(member, include_natural=True)
            if attacks and attacks[-1].item == -1:
                scores = attacks[-1].thac0, attacks[-1].bite_thac0()
        natural.extend(value if -128 < value <= 127 else -128 for value in scores)
        records.append(struct.pack("<72sB64s384s", sheet, score, names.encode("cp437"),
                                   (kit or "").encode("cp437", "replace")))
    data = b"DSS1" + b"".join(records) + struct.pack("<8b", *natural)
    if data != _last:
        try:
            with open(path + ".new", "wb") as stream:
                stream.write(data)
            os.replace(path + ".new", path)
            _last = data
        except OSError:
            pass  # The guest's stats keep updating if its optional display is closed.
