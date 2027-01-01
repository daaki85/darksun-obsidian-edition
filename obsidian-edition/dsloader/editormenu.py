"""Area editor menu. All bitmaps, lettering and textures come from the open game."""
import tkinter as tk
from tkinter import messagebox, ttk

from PIL import Image, ImageTk

from . import art, regionmap

INK, GOLD, AMBER = "#fff1d2", "#ffec61", "#ffb440"
NIGHT, WELL, EDGE = "#1e1c38", "#13122a", "#646284"


def stretch(image, width, height, x, y):
    """Tile the middle of each edge. Keep the carved corners at their original scale."""
    result = Image.new("RGBA", (width, height))
    for a, b, u, v in ((0, x, 0, x), (x, image.width-x, x, width-x),
                       (image.width-x, image.width, width-x, width)):
        for c, d, t, z in ((0, y, 0, y), (y, image.height-y, y, height-y),
                           (image.height-y, image.height, height-y, height)):
            if a == x and c == y:
                continue
            tile = image.crop((a, c, b, d))
            for xx in range(u, v, tile.width):
                for yy in range(t, z, tile.height):
                    result.paste(tile.crop((0, 0, min(tile.width, v-xx), min(tile.height, z-yy))), (xx, yy))
    return result


class Page:
    """The middle of a dialog, between its title and its buttons. It scrolls where the screen is too low for the whole
    window, so that the buttons are always in sight: pack those first, at the bottom of PANEL."""

    def __init__(self, window, panel):
        self.window = window
        frame = tk.Frame(panel, bg=NIGHT)
        frame.pack(fill="both", expand=True, pady=8)
        self.canvas = canvas = tk.Canvas(frame, bg=NIGHT, highlightthickness=0, yscrollincrement=2)
        self.scrollbar = ttk.Scrollbar(frame, command=canvas.yview)
        canvas.configure(yscrollcommand=self.scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        self.body = tk.Frame(canvas, bg=NIGHT)
        inside = canvas.create_window(0, 0, anchor="nw", window=self.body)
        self.body.bind("<Configure>", lambda e: self.measured())
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(inside, width=e.width))
        window.bind("<MouseWheel>", lambda e: self.wheel(e, -24 if e.delta > 0 else 24))
        if window.tk.call("tk", "windowingsystem") == "x11":
            window.bind("<Button-4>", lambda e: self.wheel(e, -24))
            window.bind("<Button-5>", lambda e: self.wheel(e, 24))

    def measured(self):
        width, height = self.body.winfo_reqwidth(), self.body.winfo_reqheight()
        self.canvas.configure(width=width, height=height, scrollregion=(0, 0, width, height))

    def wheel(self, event, step):
        # (a list or a text under the pointer turns by itself)
        if self.scrollbar.winfo_manager() and event.widget.winfo_class() not in ("Listbox", "Text", "TCombobox"):
            self.canvas.yview_scroll(step, "units")

    def fit(self):
        """Give the page a scrollbar where the window with all of it is higher than the screen."""
        self.scrollbar.pack_forget()
        self.window.update_idletasks()
        self.measured()
        self.window.update_idletasks()
        if self.window.winfo_reqheight() > Menu.available_height(self.window):
            self.scrollbar.pack(side="right", fill="y", before=self.canvas)
        self.canvas.yview_moveto(0)


class Lettering(art.Font):
    """The game's FONT 100, with the two signs it draws as something else: its @ is a second % and its | a rune."""
    OWN = {"@": (".......", ".###...", "#-..#..", "#-##-#.", "#-##-#-", "#--.##-", ".###--.", "..---..", "......."),
           "|": ("...", ".#.", ".#-", ".#-", ".#-", ".#-", ".#-", ".#-", "..-")}
    CODES = {"#": art.FONT_INK, "-": art.FONT_SHADOW, ".": 0}

    def glyph(self, ch):
        rows = self.OWN.get(ch)
        if not rows:
            return super().glyph(ch)
        return len(rows[0]), bytes(self.CODES[c] for row in rows for c in row)


class Menu:
    def __init__(self, stock):
        res = stock.resources
        self.names = stock.names
        self.font = Lettering(res["FONT", 100])
        self.rav = stock.game == "wotr"

        def picture(number, kind="BMP "):
            return regionmap.picture(regionmap.first_frame(res[kind, number]), res["PAL ", 1000])

        self.frame = picture(10003)
        self.rim = picture(10001).crop((0, 0, 187, 18))
        self.button_art = picture(20080)
        self.texture = self.button_art.crop((9, 5, 30, 18))
        # Reassemble AREA EDITOR from VIEW CHARACTER and LOAD in the same face.
        view = picture(20079)
        load = picture(18101 if self.rav else 6030, "ICON")
        parts = {"A": (view, 103, 117), "R": (view, 118, 131), "E": (view, 35, 47),
                 "I": (view, 27, 34), "T": (view, 159, 170),
                 "D": (load, 48, 60), "O": (load, 21, 33)}
        title = Image.new("RGBA", (158, 15))
        x = 0
        for ch in "AREA EDITOR":
            if ch == " ":
                x += 8
                continue
            source, left, right = parts[ch]
            letter = source.crop((left, 5, right, 19))
            for i in range(letter.width):
                for j in range(letter.height):
                    r, g, b, _ = letter.getpixel((i, j))
                    if r > b + 35:
                        title.putpixel((x+i+1, j+1), (0, 0, 0, 255))
                        title.putpixel((x+i, j), (r, g, b, 255))
            x += letter.width + 2
        self.title = title.crop((0, 0, x, 15)).resize((x*2, 30), Image.Resampling.NEAREST)
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(".", background=NIGHT, foreground=INK, bordercolor=EDGE,
                        lightcolor=EDGE, darkcolor=WELL, troughcolor=WELL, arrowcolor=INK)
        style.configure("TScrollbar", background=EDGE, arrowsize=16)
        style.map("TScrollbar", background=[("active", "#9188ac")])
        style.configure("TCombobox", fieldbackground=WELL, padding=4)
        style.map("TCombobox", fieldbackground=[("readonly", WELL)], foreground=[("readonly", GOLD)],
                  selectbackground=[("readonly", WELL)], selectforeground=[("readonly", GOLD)])
        # Tk's file windows and message boxes on Linux. The theme's button is nearly white under the pointer
        for name in (".", "TButton", "TMenubutton", "Toolbutton"):
            style.map(name, background=[("disabled", NIGHT), ("pressed", WELL), ("active", EDGE)],
                      foreground=[("disabled", EDGE), ("active", INK)])
        # Tk 9 draws the list in the Treeview's colours, whose ground is white if not set
        style.configure("Treeview", background=WELL, fieldbackground=WELL, foreground=INK)
        style.configure("TNotebook", background=NIGHT)
        style.configure("TNotebook.Tab", background=NIGHT, foreground=INK, padding=(12, 4))
        style.map("TNotebook.Tab", background=[("selected", EDGE), ("active", WELL)],  # (clam's are pale: words unread)
                  foreground=[("selected", GOLD)])
        style.configure("TEntry", fieldbackground=WELL, foreground=GOLD, insertcolor=INK,
                        selectbackground=EDGE, selectforeground=INK)
        style.map("TEntry", selectbackground=[("focus", EDGE)], selectforeground=[("focus", INK)])

    def text(self, label, colour=INK):
        """Draw the installed game's 9-pixel FONT 100 at double size."""
        rgb = bytes.fromhex(colour[1:])
        rows = self.font.render(label, tuple(rgb), (0, 0, 0))
        im = Image.new("RGBA", (len(rows[0]), self.font.height))
        im.putdata([(*p, 255) if p else (0, 0, 0, 0) for row in rows for p in row])
        return im.resize((im.width*2, im.height*2), Image.Resampling.NEAREST)

    @staticmethod
    def entry(parent, width, variable=None):
        return tk.Entry(parent, textvariable=variable, width=width, bg=WELL, fg=GOLD, insertbackground=INK,
                        font=("Helvetica", -17), highlightbackground=EDGE, highlightcolor=GOLD, relief="flat")

    def label(self, parent, text, colour=INK):
        widget = tk.Label(parent, bg=NIGHT, bd=0, padx=0, pady=0)
        self.caption(widget, text, colour)
        return widget

    def shortened(self, parent, text, colour, width):
        """Fit a row to the game font. Hover shows the original, including Unicode."""
        widths = [2 * self.font.glyph(ch)[0] for ch in text]
        if sum(widths) <= width:
            return self.label(parent, text, colour)
        # Keep the extension and the "needs both games" warning visible.
        left, right = 0, len(text)
        room = width - 6 * self.font.glyph(".")[0]
        while left < right and room >= widths[right-1] and room > width*2//3:
            right -= 1
            room -= widths[right]
        while left < right and room >= widths[left]:
            room -= widths[left]
            left += 1
        label = self.label(parent, text[:left] + "..." + text[right:], colour)
        self.tip(label, text, width)
        return label

    def tip(self, label, text, width=500):
        """TEXT in a small box by LABEL while the pointer is on it."""
        tip = tk.Toplevel(label, bg=EDGE)
        tip.withdraw()
        tip.overrideredirect(True)
        tk.Label(tip, text=text, bg=WELL, fg=INK, font=("Helvetica", -15),
                 wraplength=width, justify="left", padx=6, pady=4).pack(padx=1, pady=1)

        def hover(event):
            tip.update_idletasks()
            x = min(label.winfo_rootx(), label.winfo_screenwidth()-tip.winfo_reqwidth())
            y = label.winfo_rooty() + label.winfo_height()
            if y + tip.winfo_reqheight() > label.winfo_screenheight():
                y = label.winfo_rooty() - tip.winfo_reqheight()
            tip.geometry(f"+{max(0, x)}+{max(0, y)}")
            tip.deiconify()
            tip.lift()

        label.bind("<Enter>", hover)
        label.bind("<Leave>", lambda e: tip.withdraw())

    def caption(self, widget, text, colour=INK):
        widget.picture = ImageTk.PhotoImage(self.text(text, colour))
        widget.configure(image=widget.picture)

    def panel(self, parent, banner=False, **kwargs):
        """A flexible stone surround. Only the frame repaints on resize."""
        pad = 8 if not banner else 0
        box = tk.Frame(parent, bg=NIGHT, padx=pad, pady=pad, **kwargs)
        border = tk.Label(box, bg=NIGHT, bd=0)
        border.place(x=-pad, y=-pad, relwidth=1, relheight=1, width=2*pad, height=2*pad)

        def resize(event):
            w, h = event.width, event.height
            if w < 100 or h < 40:
                return
            if banner:
                frame = stretch(self.frame, w, h, 48, 20)
            else:
                frame = stretch(self.rim, w, h, 10, 6)
            border.picture = ImageTk.PhotoImage(frame)
            border.configure(image=border.picture)
        box.bind("<Configure>", resize)
        return box

    def dialog(self, root, title):
        window = tk.Toplevel(root, bg=WELL)
        window.title(title)
        window.transient(root)
        window.resizable(False, False)
        panel = self.panel(window)
        panel.pack(fill="both", expand=True)
        self.label(panel, title, AMBER).pack(padx=14, pady=(10, 6))
        window.bind("<Escape>", lambda e: window.destroy())
        body = tk.Frame(panel, bg=NIGHT)
        body.pack(padx=10, pady=(4, 10))
        return window, body

    @staticmethod
    def asks(window, written):
        """Escape and the title bar's X ask before they drop what differs in WINDOW from now. WRITTEN gives what it says."""
        opened = written()

        def close():
            if written() == opened or messagebox.askyesno("Unsaved changes", "Discard your changes here?", parent=window):
                window.destroy()
        window.bind("<Escape>", lambda e: close())
        window.protocol("WM_DELETE_WINDOW", close)

    @staticmethod
    def available_height(window):
        return window.winfo_screenheight() - 88

    @staticmethod
    def show(window):
        root = window.master
        window.update_idletasks()
        # Leave space for window decorations and a desktop taskbar.
        right, bottom = window.winfo_screenwidth()-12, window.winfo_screenheight()-48
        w, h = min(window.winfo_reqwidth(), right-12), min(window.winfo_reqheight(), Menu.available_height(window))
        x = root.winfo_rootx() + (root.winfo_width() - w) // 2
        y = root.winfo_rooty() + (root.winfo_height() - h) // 2
        window.geometry(f"{w}x{h}+{max(12, min(x, right-w))}+{max(40, min(y, bottom-h))}")
        Menu.hold(window)

    @staticmethod
    def hold(window):
        """Keep the clicks in WINDOW. The window it opened over gets them back when it closes, however it is closed:
        left without them, the map behind can change while that window still holds the old one."""
        under = Menu.holding(window)
        window.grab_set()
        if under and under != str(window):
            def back(event):
                if event.widget is window and int(window.tk.call("winfo", "exists", under)):
                    window.tk.call("grab", "set", under)
            window.bind("<Destroy>", back, add="+")

    @staticmethod
    def holding(widget):
        """The path of the window that has the clicks, or "" (Tk's own drop-down lists have no tkinter widget)."""
        return str(widget.tk.call("grab", "current", str(widget)))

    def ask(self, root, title, prompt, initial, choices=None):
        window, body = self.dialog(root, title)
        self.label(body, prompt).pack(pady=6)
        if choices:
            for i in range(0, len(choices), 9):
                self.label(body, "  ".join(map(str, choices[i:i+9])), GOLD).pack(pady=2)
        entry = self.entry(body, 26)
        entry.pack(padx=20, pady=12, ipady=3)
        entry.insert(0, str(initial))
        entry.selection_range(0, "end")
        result = None

        def accept():
            nonlocal result
            value = entry.get()
            if choices:
                if value.strip() not in map(str, choices):
                    entry.selection_range(0, "end")
                    window.bell()
                    return
                value = int(value)
            result = value
            window.destroy()

        self.button(body, "Cancel", window.destroy).pack(side="left", padx=10)
        self.button(body, "Apply", accept).pack(side="right", padx=10)
        window.bind("<Return>", lambda e: accept())
        self.show(window)
        entry.focus_set()
        root.wait_window(window)
        return result

    def lettering(self, text, colour, x, y):
        """TEXT in the game's font on the window's own colour, with X and Y clear round it."""
        words = self.text(text, colour)
        face = Image.new("RGB", (words.width + 2*x, words.height + 2*y), NIGHT)
        face.paste(words, (x, y), words)
        return ImageTk.PhotoImage(face)

    @staticmethod
    def explain(widget, text, delay=500):
        """Show TEXT by WIDGET when the pointer rests on it."""
        held = {"timer": None, "tip": None}

        def hide(event=None):
            if held["timer"]:
                widget.after_cancel(held["timer"])
            if held["tip"]:
                held["tip"].destroy()
            held.update(timer=None, tip=None)

        def show():
            held["timer"] = None
            tip = held["tip"] = tk.Toplevel(widget, bg=EDGE)
            tip.withdraw()
            tip.overrideredirect(True)
            tk.Label(tip, text=text, bg=WELL, fg=INK, font=("Helvetica", -15), justify="left", wraplength=420,
                     padx=8, pady=5).pack(padx=1, pady=1)
            tip.update_idletasks()
            x = min(widget.winfo_rootx(), widget.winfo_screenwidth() - tip.winfo_reqwidth() - 4)
            y = widget.winfo_rooty() + widget.winfo_height() + 4
            if y + tip.winfo_reqheight() > widget.winfo_screenheight():
                y = widget.winfo_rooty() - tip.winfo_reqheight() - 4
            tip.geometry(f"+{max(0, x)}+{max(0, y)}")
            tip.deiconify()
            tip.lift()

        def wait(event):
            hide()
            held["timer"] = widget.after(delay, show)
        widget.bind("<Enter>", wait, add="+")
        for gone in ("<Leave>", "<ButtonPress>", "<Destroy>"):
            widget.bind(gone, hide, add="+")

    def button(self, parent, text, command, width=0, active=False, tip=None):
        """Use the USE button's ends and repeat its blank stone under the label."""
        width = max(width, self.text(text, INK).width + 24, 36)
        button = tk.Button(parent, text=text, command=command, bd=0, highlightthickness=1,
                           bg=NIGHT, activebackground=NIGHT, highlightcolor=GOLD, relief="flat",
                           overrelief="flat", padx=0, pady=0, cursor="hand2")
        self.mark(button, active, width)
        button.bind("<Enter>", lambda e: button.configure(image=button.images[1]))
        button.bind("<Leave>", lambda e: button.configure(image=button.images[0]))
        button.bind("<Return>", lambda e: button.invoke())
        if tip:
            self.explain(button, tip)
        return button

    def mark(self, button, active, width=None):
        """Draw BUTTON as the chosen one of its row, or as one of the others."""
        text, width = button["text"], width or button.images[0].width()
        normal = self.text(text, AMBER if active else INK)
        base = Image.new("RGBA", (width, 36), WELL)
        stone = self.texture.resize((42, 26), Image.Resampling.NEAREST)
        for x in range(8, width-8, 42):
            base.paste(stone.crop((0, 0, min(42, width-8-x), 26)), (x, 5))
        shade = "#13102c9c" if not active else "#30152fa0"
        base.alpha_composite(Image.new("RGBA", base.size, shade))
        base.alpha_composite(stretch(self.button_art, width, 36, 10, 5))
        images = []
        for lettering in (normal, self.text(text, GOLD)):
            face = base.copy()
            face.alpha_composite(lettering, ((width-lettering.width)//2, 9))
            images.append(ImageTk.PhotoImage(face))
        button.configure(image=images[0], highlightbackground=AMBER if active else NIGHT)
        button.images = images
