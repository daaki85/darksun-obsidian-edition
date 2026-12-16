"""Open the calendar from a date press. Only the running game's window gets it."""
import os
from pathlib import Path
import struct
import tempfile
from contextlib import contextmanager

from . import calendarboard as board, freeze, gff

_session = None
_pid = None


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


def packet(pages):
    """TYR1, wide, current month, four button rectangles and twelve RGB pages."""
    return (b"TYR1" + bytes((pages.wide, pages.today))
            + b"".join(struct.pack("<4H", *r) for r in board.buttons(pages.wide))
            + b"".join(pages.page(i) for i in range(len(board.MONTHS))))


def show(log):
    from . import launch, ravlog
    gd = log.game
    guest = getattr(log.guest, "guest", log.guest)
    proc = guest.proc
    native = freeze.is_recompiled(guest.read)
    folder = ravlog.wotr_folder(log.game_dir) if gd.sequel else launch.find_game_dir(log.game_dir, native)
    if not folder:
        raise FileNotFoundError("Cannot find the game folder for the Calendar of Tyr")
    if native and _session and proc.pid == _pid:
        path = Path(_session.name) / "calendar"
        if path.exists():
            with path.open("rb") as f:
                mode = f.read(1)
            if mode == b"T":
                return  # an opening is already pending
            if mode in (b"W", b"C"):
                clock = gd.game_time()
                if clock is not None:
                    pages = board.Board(folder, mode == b"W", clock, gd.sequel)
                    gff.write_atomic(str(path), packet(pages))
                return
    # DOSBox, or an older Recompiled without a calendar receiver. Prepare
    # the art before suspending. Always release, including on window errors.
    wide = native and launch.recompiled_wide(settings=launch.load_settings())
    board.background(folder, wide)
    with display(wide) as present, paused(proc):
        clock = gd.game_time()
        if clock is not None:
            present(board.Board(folder, wide, clock, gd.sequel))


@contextmanager
def paused(proc):
    if not proc.suspend():
        raise OSError("Cannot pause the game for the calendar")
    try:
        yield
    finally:
        proc.resume()


@contextmanager
def display(wide):
    """Give DOSBox the focus loss before suspension so SDL releases its mouse grab."""
    import tkinter as tk
    window = tk.Toplevel() if tk._default_root is not None else tk.Tk()
    try:
        window.title("The Calendar of Tyr")
        window.configure(bg="black")
        sw, sh = window.winfo_screenwidth(), window.winfo_screenheight()
        window.geometry(f"{sw}x{sh}+0+0")
        window.attributes("-fullscreen", True)
        window.attributes("-topmost", True)
        w, h = board.SIZES[wide]
        scale = max(1, min(sw // w, sh // h))
        view = tk.Label(window, borderwidth=0, highlightthickness=0)
        view.pack(expand=True)
        window.update_idletasks()
        window.focus_force()
        window.after(100)  # allow SDL to process the focus change
        window.grab_set()
        yield lambda pages: interact(window, view, scale, pages)
    finally:
        try:
            window.destroy()
        except tk.TclError:
            pass  # already closed by Done, Escape or the window manager


def interact(window, view, scale, pages):
    import tkinter as tk
    w, h = board.SIZES[pages.wide]
    index = pages.today

    def action(button):
        nonlocal index
        if button == 3:
            window.destroy()
            return
        index = pages.today if button == 1 else (index + button - 1) % len(board.MONTHS)
        data = f"P6\n{w} {h}\n255\n".encode() + pages.page(index)
        view.picture = tk.PhotoImage(master=window, data=data, format="PPM").zoom(scale)
        view.configure(image=view.picture)

    def click(event):
        x, y = event.x // scale, event.y // scale
        for i, (l, t, r, b) in enumerate(board.buttons(pages.wide)):
            if l <= x <= r and t <= y <= b:
                action(i)
                break

    action(1)
    view.bind("<ButtonRelease-1>", click)
    for i, key in enumerate(("Left", "Home", "Right", "Escape")):
        window.bind("<" + key + ">", lambda event, i=i: action(i))
    window.wait_window()
