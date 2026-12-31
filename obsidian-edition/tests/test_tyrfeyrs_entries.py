"""Wake saves the number of each street hook, including when day and night is turned off."""
import unittest

from dsloader import kalzith, tyrfeyrs as tf


class StreetEntries(unittest.TestCase):
    def setUp(self):
        self.master = ("MAS ", tf.AREA)
        self.script = ("GPL ", tf.SCRIPT)
        self.source = {self.master: bytes(tf.AT) + tf.BOX + bytes([tf.EXIT]),
                       kalzith.ENTRIES: kalzith.ENTRY.pack(17, 1, 12)}

    def test_missing_table_or_occupied_script_leaves_no_partial_patch(self):
        for chunks in ({self.master: self.source[self.master]},
                       {**self.source, self.script: b"occupied"}):
            with self.subTest(keys=list(chunks)):
                before = chunks.copy()
                self.assertEqual(tf.script_chunks(chunks), {})
                self.assertEqual(chunks, before)

    def test_saved_street_numbers_survive_the_switch(self):
        _, streets, great = tf.script()
        # An existing street hook must retain its number even if it isn't first.
        original = self.source[kalzith.ENTRIES] + kalzith.ENTRY.pack(42, streets[-1], tf.SCRIPT)
        source = {**self.source, kalzith.ENTRIES: original}
        enabled = tf.script_chunks(source)
        disabled = tf.script_chunks(source, {tf.STILL})
        table = enabled[kalzith.ENTRIES]
        self.assertTrue(table.startswith(original))
        self.assertEqual(disabled[kalzith.ENTRIES], table)
        entries = list(kalzith.ENTRY.iter_unpack(table))
        self.assertEqual(len({number for number, _, _ in entries}), len(entries))
        places = [at for _, at, script in entries if script == tf.SCRIPT]
        self.assertCountEqual(places, [tf.NEAR_PART, *streets, great])
        for at in places:
            self.assertEqual(disabled[self.script][at], tf.EXIT)
            self.assertNotEqual(enabled[self.script][at], tf.EXIT)
