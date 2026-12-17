"""Codex's issue #1004: one refused open of the Loader's OBJEX copy (OBJEX2.GFF) kept the Spellarcher's spell
arrow buttons off for the whole dice log, and for a new log in the same Loader too: ravarrows.objects_ready
remembered the refusal as "no objects" for that copy's time, and RavDiceLog._arrows_ready remembered its no for
the log's life. Now a read error isn't remembered (a copy without the objects still is, by its time), and the
log asks again every ARROWS_RECHECK seconds while the answer is no, keeping a yes."""
import builtins
import os
import tempfile
import unittest
from unittest import mock

from dsloader import gff, ravager, ravarrows, ravlog


def copy_in(d, rows):
    path = os.path.join(d, ravager.OBJECTS_COPY)
    chunks = {("OJFF", ravarrows.own_object(a.row)): b"\0" * 16 for a in rows}
    with open(path, "wb") as f:
        f.write(b"GFFI")  # (read_gff is mocked to give CHUNKS)
    return path, chunks


class ObjectsReadyTests(unittest.TestCase):
    def setUp(self):
        ravarrows._objects_seen.clear()
        self.addCleanup(ravarrows._objects_seen.clear)

    def test_a_refused_open_is_not_remembered(self):
        with tempfile.TemporaryDirectory() as d:
            path, chunks = copy_in(d, ravarrows.ARROWS)
            real_open = builtins.open
            refused = []

            def once(name, *a, **k):
                if name == path and not refused:
                    refused.append(name)
                    raise PermissionError(13, "in use")
                return real_open(name, *a, **k)
            with mock.patch.object(gff, "read_gff", return_value=chunks):
                with mock.patch("builtins.open", once):
                    self.assertFalse(ravarrows.objects_ready(d))  # (the refusal: off for now)
                    self.assertTrue(ravarrows.objects_ready(d))  # (the same copy, same time, read again)
                self.assertEqual(refused, [path])

    def test_a_copy_without_the_objects_is_still_remembered(self):
        with tempfile.TemporaryDirectory() as d:
            path, chunks = copy_in(d, ravarrows.ARROWS[:2])
            with mock.patch.object(gff, "read_gff", return_value=chunks) as read:
                self.assertFalse(ravarrows.objects_ready(d))
                self.assertFalse(ravarrows.objects_ready(d))
            self.assertEqual(read.call_count, 1)  # (read once a copy, as before)


class Log:
    _arrows_ready = ravlog.RavDiceLog._arrows_ready
    ARROWS_RECHECK = getattr(ravlog.RavDiceLog, "ARROWS_RECHECK", 5.0)


class LogRecheckTests(unittest.TestCase):
    def test_no_is_asked_again_yes_is_kept(self):
        log, clock = Log(), [100.0]
        answers = iter([False, True])
        with mock.patch("time.monotonic", lambda: clock[0]), \
                mock.patch.object(ravarrows, "objects_ready", side_effect=lambda: next(answers)) as ready:
            self.assertFalse(log._arrows_ready())
            clock[0] += 1
            self.assertFalse(log._arrows_ready())  # (not yet: no ask)
            self.assertEqual(ready.call_count, 1)
            clock[0] += Log.ARROWS_RECHECK
            self.assertTrue(log._arrows_ready())  # (asked again: the copy readable now)
            clock[0] += 100
            self.assertTrue(log._arrows_ready())
            self.assertEqual(ready.call_count, 2)  # (a yes kept)


if __name__ == "__main__":
    unittest.main()
