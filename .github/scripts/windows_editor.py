"""Smoke test the shipping batch file from a different working directory."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def exercise():
    # Called in the real batch file's Python process by the temporary sitecustomize.
    import __main__
    from tkinter import filedialog
    from dsloader import areas, gff, icons, ravager
    app = __main__.editor
    stock = app.stock
    assert stock and stock.game == os.environ["SMOKE_GAME"]
    dst = next(slot.number for slot in areas.slots(stock) if slot.free)
    app.start(stock, dict(app.layout, area=dst))
    app.switch("Objects")
    app.art_source("isles")
    app.brush.set("Dirssa")
    app.find()
    from types import SimpleNamespace
    app.press(SimpleNamespace(x=4, y=4))
    assert app.layout["objects"][-1][1][-1]["art"] == "grey-isles/dirssa"
    filedialog.asksaveasfilename = lambda **kw: str(areas.LAYOUTS / stock.game / "smoke.json")
    app.save()
    assert app.path.is_file()
    dos = Path("working copy")
    dos.mkdir(exist_ok=True)
    rav = stock.game == "wotr"
    shutil.copy(stock.files["GPLDATA.GFF"], dos / (ravager.SCRIPT_COPY if rav else "GPLDATA.GFF"))
    shutil.copy(stock.files[ravager.OBJECTS_FILE if rav else icons.OBJECTS_FILE],
                dos / (ravager.OBJECTS_COPY if rav else icons.OBJECTS_FILE))
    assert areas.install(stock.folder, dos, stock.game) is None and not areas.LEFT_OUT
    chunks = gff.read_gff((dos / stock.filename(dst, True)).read_bytes())
    assert ("ETAB", dst) in chunks
    Path(stock.game + ".ok").touch()


# Schedule the exercise after the editor's own after_idle folder callback.
HOOK = """
import sys, tkinter as tk
from windows_editor import exercise
original = tk.Tk.mainloop
def start(root):
    def ready():
        try:
            root.update_idletasks()
            exercise()
        finally:
            root.destroy()
    root.after(200, ready)
    original(root)
def fail(root, kind, error, tb):
    sys.excepthook(kind, error, tb)
    root.destroy()
tk.Tk.report_callback_exception = fail
tk.Tk.mainloop = start
"""


def smoke(temp, games):
    mod = temp / "Area Editor test"
    for directory in ("dsloader", "art", "dos"):
        shutil.copytree(directory, mod / directory)
    batch = mod / "Area Editor.bat"
    shutil.copy(batch.name, batch)
    env = dict(os.environ, PYTHONPATH=str(temp))
    command = ["cmd.exe", "/d", "/c", "call", str(batch)]
    pil = temp / "PIL"
    pil.mkdir()
    (pil / "__init__.py").write_text("raise ImportError('no Pillow')")
    result = subprocess.run(command, env=env, cwd=temp, input="\n", capture_output=True,
                            text=True, timeout=60)
    # The launcher tries to install Pillow; the shadowing package keeps the import failing,
    # so it must end on the fallback command.
    assert result.returncode == 1 and "Installing it now" in result.stdout
    assert "pip install Pillow" in result.stdout
    shutil.rmtree(pil)
    shutil.copy(__file__, temp / "windows_editor.py")
    (temp / "sitecustomize.py").write_text(HOOK)
    for game, folder in (("sl", "sl"), ("wotr", "rav")):
        subprocess.run(command + [str(games / folder)], env=dict(env, SMOKE_GAME=game),
                       cwd=temp, input="\n", text=True, check=True, timeout=120)
        assert (mod / (game + ".ok")).is_file(), game


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        smoke(Path(tmp), Path(sys.argv[1]).resolve())
