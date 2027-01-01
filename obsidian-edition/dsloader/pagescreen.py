"""Full-screen pages over the paused game: the Merchants' Calendar, the world map and the menu's own pages.

`show` takes a function that makes a `Pages` for the game's folder and view. Dark Sun Recompiled gets it as one
packet through a private file and shows it in its own window; for DOSBox a Tk window lies over the game.
"""
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import threading
import time
from contextlib import contextmanager
from typing import Callable, NamedTuple

from . import buttonlook, freeze, gff

SIZES = ((320, 200), (480, 270))  # 4:3, wide
CLOSE, ASK = 0xFFFF, 0x8000  # a button's targets besides a page's number: ASK + n asks `Pages.ask` for the next pages
CONTROLLER, SWAPPED = "G", "S"  # what `controller` answers: one is connected; its A and B are changed over too
KEYS = (None, "Left", "Right", "Home", "Up", "Down")
MOST_PAGES = MOST_BUTTONS = 64  # (what Recompiled's calendar.c takes)

_session = None
_pid = None
_mail = threading.Lock()  # held to look in Recompiled's mailbox and write there
_opening = 0  # the last opening's number: an older one's answers are never written
_making = threading.Lock()  # held to draw: a page asked for while `warm` draws ahead waits for its picture, not twice for both


class Button(NamedTuple):
    """A rectangle, its edges inclusive, what a click there does, and the key that does the same."""
    left: int
    top: int
    right: int
    bottom: int
    target: int
    key: str = None


class Pages:
    """What a screen shows: `count` pages of RGB24 bytes, each with its buttons. Escape always closes."""
    wide = False
    first = 0
    count = 1

    def page(self, index):
        raise NotImplementedError

    def buttons(self, index):
        raise NotImplementedError

    def looks(self, button, pixels):
        """BUTTON under the pointer and while pressed, from its PIXELS as they are: all three RGB24, row by row."""
        return buttonlook.looks(pixels, button.right - button.left + 1)

    def ask(self, number):
        """The pages after a click on a button whose target is ASK + number, or None: they close."""
        raise NotImplementedError


def environment(env):
    """Private mailbox for this instance only, including Recompiled in 4:3."""
    global _session, _pid
    _pid = None
    try:
        _session = tempfile.TemporaryDirectory(prefix="tyr-")
        (Path(_session.name) / "calendar").write_bytes(b"?")
        return dict(env, DS_CALENDAR=os.path.join(_session.name, "calendar"))
    except OSError:
        _session = None
        return env


def started(pid):
    global _pid
    _pid = pid


def controller():
    """CONTROLLER or SWAPPED with a game controller connected to Dark Sun Recompiled, "" without one: the third letter
    of the word it leaves in the mailbox. DOSBox and an older Recompiled leave none."""
    try:
        word = (Path(_session.name) / "calendar").read_bytes()[:4] if _session else b""
    except OSError:
        return ""
    return word[2:].decode() if word in (b"WPG", b"CPG", b"WPS", b"CPS") else ""


def packet(pages, answer=False):
    """PAG1, wide, an answer to an ask, first page, page count; each page's buttons; the RGB pages; then each button's
    two looks, under the pointer and pressed (Recompiled's runtime/calendar.c reads it)."""
    if not 0 <= pages.first < pages.count <= MOST_PAGES:
        raise ValueError(f"Page {pages.first} of {pages.count}")
    out, drawn, looks = [b"PAG1", bytes((pages.wide, answer, pages.first, pages.count))], [], []
    for i in range(pages.count):
        buttons = list(pages.buttons(i))
        if len(buttons) > MOST_BUTTONS:
            raise ValueError(f"{len(buttons)} buttons on a page")
        out.append(bytes((len(buttons),)))
        out += [struct.pack("<5HB", *b[:5], KEYS.index(b.key)) for b in buttons]
        drawn.append(pages.page(i))
        for b in buttons:
            looks += pages.looks(b, cut(drawn[-1], pages.wide, b))
    return b"".join(out + drawn + looks)


def cut(page, wide, button):
    """BUTTON's rectangle out of a PAGE's pixels."""
    row = SIZES[wide][0] * 3
    return b"".join(page[y * row + button.left * 3:y * row + button.right * 3 + 3]
                    for y in range(button.top, button.bottom + 1))


def closing(wide):
    """The answer that closes the pages: one with none."""
    return b"PAG1" + bytes((wide, True, 0, 0))


def _folder(log, native):
    """The game's own folder, or None. Only pictures are read there, so another copy's do where it can't be told."""
    from . import launch, ravlog
    played = log.played()
    return played[0] if played else (ravlog.wotr_folder(log.game_dir) if log.game.sequel
                                     else launch.running_dir(False) or launch.find_game_dir(log.game_dir, native))


def _mode(path):
    """The first two letters of Recompiled's word in the mailbox at PATH, b"" with none there."""
    try:
        with path.open("rb") as f:
            return f.read(2)
    except OSError:
        return b""


def warm(log):
    """Draw ahead, on a thread of its own, what every page of ours takes from the game's files and keeps: the first opening of
    each took from half a second to three, and longer on a slow computer (Daaki, 2026-12-27)."""
    from . import launch
    guest = getattr(log.guest, "guest", log.guest)
    native = freeze.is_recompiled(guest.read)
    folder, sequel = _folder(log, native), bool(log.game.sequel)
    if not folder:
        return
    mode = _mode(Path(_session.name) / "calendar")[:1] if native and _session and guest.proc.pid == _pid else b""
    wide = mode == b"W" if mode in (b"W", b"C") else bool(native and launch.recompiled_wide(settings=launch.load_settings()))
    threading.Thread(target=_warm, args=(folder, wide, sequel), daemon=True).start()


def _warm(folder, wide, sequel):
    from . import calendarboard, calendarscreen, journalboard, journalscreen, keysscreen, saidin, worldmapart, worldmapscreen  # noqa: F401
    for draw in (lambda: calendarboard.stone(folder, wide), lambda: journalboard.Board(folder, wide), lambda: saidin.scripts(sequel),
                 lambda: calendarboard.background(folder, wide, keysscreen.SHEETS[wide]), lambda: worldmapart.warm(sequel, wide),
                 lambda: calendarboard.background(folder, wide)):
        try:
            with _making:
                draw()
        except Exception:
            pass  # (the page itself says what is wrong, when it is opened)
        time.sleep(.05)


def show(log, title, make, older=None, key=None):
    """Open the pages MAKE(folder, wide) gives, None for none. Gives back a line for the combat log, or None.

    OLDER makes the packet for a Recompiled that has the calendar alone; without it such a program gets the
    window DOSBox does. KEY opens the pages on the map (DSCLOG's MAP_KEYS) and shuts them; Recompiled knows it itself."""
    from . import launch
    guest = getattr(log.guest, "guest", log.guest)
    proc = guest.proc
    native = freeze.is_recompiled(guest.read)
    folder = _folder(log, native)
    if not folder:
        raise FileNotFoundError(f"Cannot find the game folder for {title}")
    if native and _session and proc.pid == _pid:
        path = Path(_session.name) / "calendar"
        with _mail:
            if path.exists():
                with path.open("rb") as f:
                    mode = f.read(2)
                if mode[:1] in (b"T", b"P", b"R"):
                    return None  # an opening is already pending
                write = packet if mode[1:] == b"P" else older
                if mode[:1] in (b"W", b"C") and write:
                    pages = None
                    try:
                        with _making:
                            pages = make(folder, mode[:1] == b"W")
                    finally:
                        if not pages:  # (Recompiled keeps the menu's picture up until it has an answer)
                            gff.write_atomic(str(path), closing(mode[:1] == b"W"))
                    if pages:
                        global _opening
                        _opening += 1
                        gff.write_atomic(str(path), write(pages))
                        if type(pages).ask is not Pages.ask:
                            threading.Thread(target=_answer, args=(path, pages, proc, _opening), daemon=True).start()
                    return None
    # DOSBox, or an older Recompiled. Make the pages before suspending. Always release, including on
    # window errors.
    try:
        import tkinter as tk
    except ImportError:
        return f"{title} needs Tk"
    with _making:
        pages = make(folder, native and launch.recompiled_wide(settings=launch.load_settings()))
    if not pages:
        return None
    pages.page(pages.first)
    try:
        restore = _game_window(proc.pid, not native)
    except (OSError, subprocess.SubprocessError):
        restore = None
    try:
        with display(title, pages.wide, key) as present, (paused(proc) if native else held(log, proc)):
            present(pages)
    except tk.TclError:
        return f"{title} needs Tk"
    finally:
        captured = False
        if restore:
            try:
                captured = restore()
            except (OSError, subprocess.SubprocessError):
                pass
    if not captured:
        return "Click the game to recapture the mouse."
    return None


def _asked(path):
    """The mailbox's first four bytes (none for a moment as the program writes), None when it is gone."""
    try:
        with path.open("rb") as f:
            return f.read(4)
    except FileNotFoundError:
        return None  # the Loader's session has ended
    except OSError:
        return b"PAG1"  # (Windows: held for a moment by the program)


def _answer(path, pages, proc, opening, wait=.02):
    """Recompiled's asks ("R" and a number) answered until it closes the pages, opens others or is gone.

    Drawing an answer takes a moment, in which Escape may close the pages and a click open the next ones: the ask
    must still stand when its answer is written, or the answer would take the new opening's place."""
    while proc.is_alive() and opening == _opening:
        asked = _asked(path)
        if asked is None or asked[:1] in (b"W", b"C"):
            return
        if len(asked) == 3 and asked[:1] == b"R":
            answer = pages.ask(int.from_bytes(asked[1:], "little"))
            data = packet(answer, True) if answer else closing(pages.wide)
            with _mail:
                if opening == _opening and _asked(path) == asked:
                    gff.write_atomic(str(path), data)
                    pages = answer
            if not answer:
                return
        time.sleep(wait)


def _xdo(*args):
    return subprocess.check_output(["xdotool", *args], stderr=subprocess.DEVNULL,
                                   text=True, timeout=1).strip()


def _grabbed():
    """Probe X11's pointer grab. Closing our connection releases a successful probe."""
    import ctypes as c
    x = c.CDLL("libX11.so.6")
    x.XOpenDisplay.restype = c.c_void_p
    display = c.c_void_p(x.XOpenDisplay(None))
    if not display:
        raise OSError("No X display")
    try:
        x.XDefaultRootWindow.restype = c.c_ulong
        root = c.c_ulong(x.XDefaultRootWindow(display))
        # Async for both devices, no confinement or cursor. AlreadyGrabbed = 1.
        return x.XGrabPointer(display, root, 0, 0, 1, 1, 0, 0, 0) == 1
    finally:
        x.XCloseDisplay(display)


def _game_window(pid, dosbox):
    """Remember only the window that owned the click."""
    if sys.platform == "win32":
        import ctypes
        from ctypes import wintypes
        user = ctypes.windll.user32
        user.GetForegroundWindow.restype = wintypes.HWND
        hwnd = wintypes.HWND(user.GetForegroundWindow())
        owner = wintypes.DWORD()
        user.GetWindowThreadProcessId(hwnd, ctypes.byref(owner))
        if owner.value != pid:
            return None
        point = wintypes.POINT()
        positioned = user.GetCursorPos(ctypes.byref(point))

        def activate():
            user.GetWindowThreadProcessId(hwnd, ctypes.byref(owner))
            if owner.value != pid or not user.SetForegroundWindow(hwnd):
                return False
            if positioned:
                user.SetCursorPos(point.x, point.y)
            # SDL clips the pointer to the game while captured.
            clip, rect = wintypes.RECT(), wintypes.RECT()
            return (user.GetClipCursor(ctypes.byref(clip)) and user.GetWindowRect(hwnd, ctypes.byref(rect))
                    and rect.left <= clip.left and rect.top <= clip.top
                    and clip.right <= rect.right and clip.bottom <= rect.bottom)
        return activate
    elif sys.platform.startswith("linux"):
        window = _xdo("getwindowfocus")
        if _xdo("getwindowpid", window) != str(pid):
            return None
        captured = _grabbed()
        position = _xdo("getmouselocation", "--shell").splitlines()
        coords = dict(line.split("=", 1) for line in position if "=" in line)

        def restore():
            if _xdo("getwindowpid", window) != str(pid):
                return False
            _xdo("windowfocus", window)
            if "X" in coords and "Y" in coords:
                _xdo("mousemove", "--", coords["X"], coords["Y"])
            if _xdo("getwindowfocus") != window:
                return False
            if dosbox and captured and not _grabbed():
                # DOSBox's capture toggle. Never send a mouse click into the map.
                _xdo("key", "--window", window, "ctrl+F10")
                time.sleep(.08)
            return _grabbed()
        return restore


@contextmanager
def held(log, proc):
    """The game standing still with its music playing on (quicksave.hold), or where that can't be, all of DOSBox."""
    if not log.quicksave.hold(log.game):
        with paused(proc):
            yield
        return
    try:
        yield
    finally:
        log.quicksave.let_go(log.game)


@contextmanager
def paused(proc):
    if not proc.suspend():
        raise OSError("Cannot pause the game")
    try:
        yield
    finally:
        proc.resume()


@contextmanager
def display(title, wide, key=None):
    """Give DOSBox the focus loss before suspension so SDL releases its mouse grab. KEY opened the pages."""
    import tkinter as tk
    window = tk.Toplevel() if tk._default_root is not None else tk.Tk()
    try:
        window.title(title)
        window.configure(bg="black")
        sw, sh = window.winfo_screenwidth(), window.winfo_screenheight()
        window.geometry(f"{sw}x{sh}+0+0")
        window.attributes("-fullscreen", True)
        window.attributes("-topmost", True)
        w, h = SIZES[wide]
        scale = max(1, min(sw // w, sh // h))
        view = tk.Label(window, borderwidth=0, highlightthickness=0)
        view.pack(expand=True)
        window.update_idletasks()
        own = key and key_state(key)
        window.focus_force()
        window.after(100)  # allow SDL to process the focus change
        window.grab_set()
        yield lambda pages: interact(window, view, scale, pages, own)
    finally:
        try:
            window.destroy()
        except tk.TclError:
            pass  # already closed by a button, Escape or the window manager


class OwnKey:
    """The key that opened a window shuts it, once pressed anew and let go: SHUT is called then. Held since it opened the
    window, it does nothing: X11 repeats a held key as pairs of let go and press, Windows as presses alone. And it is up
    again before the game has the keyboard back, which would open the page once more.

    AFTER and CANCEL are Tk's; UP says that it was let go before the window had the keyboard, which gets no word of it, and
    DOWN if it is down now (None: can't tell), for one let go just as the window got it; NOW a clock."""
    REPEAT, HELD = 60, .7  # (milliseconds between a repeat's two; seconds, the longest wait for the first repeat)

    def __init__(self, shut, after, cancel, up=False, down=lambda: None, now=time.monotonic):
        self.shut, self.after, self.cancel, self.now = shut, after, cancel, now
        self.up, self.fresh = up, False
        self.last, self.waiting = now(), None
        self.down, self.heard = down, False
        self.look()

    def look(self, ups=0):
        """Until the window hears of the key: up at two looks in a row, it was let go before."""
        down = self.down()
        if self.up or self.heard or down is None:
            return
        if not down and ups:
            self.up = True
        else:
            self.after(self.REPEAT, lambda: self.look(int(not down)))

    def pressed(self, event=None):
        self.heard = True
        if self.waiting is not None:  # (a repeat)
            self.cancel(self.waiting)
            self.waiting = None
        elif self.up or self.now() - self.last > self.HELD:
            self.fresh = True
        self.up, self.last = False, self.now()

    def released(self, event=None):
        self.heard = True
        if self.waiting is None:
            self.last, self.waiting = self.now(), self.after(self.REPEAT, self.let_go)

    def let_go(self):
        self.up, self.waiting = True, None
        if self.fresh:
            self.shut()


SCANS = {"j": 0x24, "c": 0x2E, "o": 0x18, "k": 0x25}  # the places of the pages' keys, as the game reads them (MAP_KEYS)


class Own(NamedTuple):
    ours: Callable  # whether a Tk key event is of the key
    down: Callable  # whether it is down now, None: can't tell
    up: bool        # it was not, as this was asked


def key_state(name):
    """What `Own` holds of the key NAME. DOSBox goes by a key's place and Tk by
    its letter, which another keyboard layout has elsewhere: either counts."""
    import ctypes
    scan = SCANS[name]
    try:
        if os.name == "nt":
            user = ctypes.windll.user32
            codes = {user.MapVirtualKeyW(scan, 1), ord(name.upper())} - {0}

            def down():
                return any(user.GetAsyncKeyState(code) & 0x8000 for code in codes)
        else:
            x = ctypes.CDLL("libX11.so.6")
            x.XOpenDisplay.restype = ctypes.c_void_p
            x.XKeysymToKeycode.argtypes = [ctypes.c_void_p, ctypes.c_ulong]
            x.XKeysymToKeycode.restype = ctypes.c_ubyte
            x.XQueryKeymap.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
            x.XCloseDisplay.argtypes = [ctypes.c_void_p]

            def down():
                display = x.XOpenDisplay(None)
                if not display:
                    return None
                keys = ctypes.create_string_buffer(32)
                x.XQueryKeymap(display, keys)
                now = any(keys.raw[code >> 3] >> (code & 7) & 1 for code in {scan + 8, x.XKeysymToKeycode(display, ord(name))} - {0})
                x.XCloseDisplay(display)
                return now
            codes = {scan + 8}  # (X11's code is the place's and 8; its letter Tk tells)
    except (AttributeError, OSError):
        return Own(lambda event: event.keysym.lower() == name, lambda: None, False)
    return Own(lambda event: event.keysym.lower() == name or event.keycode in codes, down, down() is False)


def interact(window, view, scale, pages, own=None):
    import tkinter as tk
    w, h = SIZES[pages.wide]
    index, drawn, buttons = pages.first, b"", []
    lit = down = None  # the button under the pointer, and the one the mouse was pressed on
    pointer = None

    def picture(data, width, height):
        return tk.PhotoImage(master=window, data=f"P6\n{width} {height}\n255\n".encode() + data, format="PPM")

    def under():
        x, y = pointer or (-1, -1)
        return next((b for b in buttons if b.left <= x <= b.right and b.top <= y <= b.bottom), None)

    def dress(button, look):
        """BUTTON as it is (None), under the pointer (0) or pressed (1), laid on the picture shown."""
        data = cut(drawn, pages.wide, button)
        if look is not None:
            data = pages.looks(button, data)[look]
        part = picture(data, button.right - button.left + 1, button.bottom - button.top + 1)
        view.picture.tk.call(view.picture, "copy", part, "-zoom", scale, "-to", button.left * scale, button.top * scale)

    def light(fresh=False):
        """The button under the pointer lit, or pressed while the mouse is held on it."""
        nonlocal lit
        now = under()
        if down is not None and now != down:
            now = None  # (held down and moved off: no other button lights up, as in the games)
        if lit is not None and lit[0] != now and not fresh:
            dress(lit[0], None)
        look = now and (now, int(down is not None))
        if look and (fresh or look != lit):
            dress(*look)
        lit = look

    def turn(target):
        nonlocal pages, index, drawn, buttons, down
        if target == CLOSE:
            window.destroy()
            return
        if target >= ASK:
            after = pages.ask(target - ASK)
            if after is None:
                window.destroy()
                return
            pages, target = after, after.first
        index, down = target, None
        drawn, buttons = pages.page(index), list(pages.buttons(index))
        view.picture = picture(drawn, w, h).zoom(scale)
        view.configure(image=view.picture)
        light(fresh=True)

    def move(event):
        nonlocal pointer
        pointer = event.x // scale, event.y // scale
        light()

    def leave(event):
        nonlocal pointer
        pointer = None
        light()

    def hold(event):
        nonlocal down
        move(event)
        down = under()
        light()

    def release(event):
        nonlocal down
        move(event)
        hit, down = under() == down and down, None
        if hit:
            turn(hit.target)
        else:
            light()

    def press(key):
        for b in buttons:
            if b.key == key:
                turn(b.target)
                break

    turn(index)
    view.bind("<Motion>", move)
    view.bind("<Leave>", leave)
    view.bind("<ButtonPress-1>", hold)
    view.bind("<ButtonRelease-1>", release)
    for key in KEYS[1:]:
        window.bind(f"<{key}>", lambda event, key=key: press(key))
    # The mouse wheel is Up and Down: Windows' event, and X11's two buttons.
    window.bind("<MouseWheel>", lambda event: press("Up" if event.delta > 0 else "Down"))
    for number, key in ((4, "Up"), (5, "Down")):
        window.bind(f"<Button-{number}>", lambda event, key=key: press(key))
    window.bind("<Escape>", lambda event: turn(CLOSE))
    if own:
        key = OwnKey(lambda: turn(CLOSE), window.after, window.after_cancel, own.up, own.down)
        window.bind("<KeyPress>", lambda event: key.pressed() if own.ours(event) else None)  # (the keys above have their bindings)
        window.bind("<KeyRelease>", lambda event: key.released() if own.ours(event) else None)
    window.wait_window()
