"""The first zoom reset should restore the same party width as a second one."""
import unittest
from unittest import mock

import test_viewer_settings as settings
from dsloader import theme


class PartyZoomReset(unittest.TestCase):
    def test_one_reset_after_shrinking(self):
        # A previous test may have left another Tk interpreter as the font lookup root.
        default_root = mock.patch("tkinter._default_root", None)
        default_root.start()
        self.addCleanup(default_root.stop)
        fonts = mock.patch.object(theme, "_fonts", {}, create=True)
        fonts.start()
        self.addCleanup(fonts.stop)
        fixture = settings.ViewerSettingsTests()
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        root = fixture.root
        window = fixture.window()

        def cancel_timers():
            for timer in root.tk.call("after", "info"):
                root.after_cancel(timer)

        self.addCleanup(cancel_timers)
        self.addCleanup(theme.set_scale, root, theme.scale())
        root.geometry("2640x1560")
        root.deiconify()
        root.update()
        for _ in range(5):
            window.zoom(1.15)
            root.update()
        root.geometry("1320x780")
        root.update()
        window.zoom(None)
        root.update()
        once = window.panes.sashpos(0)
        window.zoom(None)
        root.update()
        self.assertEqual(once, window.panes.sashpos(0))
