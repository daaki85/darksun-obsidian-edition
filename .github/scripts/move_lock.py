"""What a player can do on Windows with a lock file this account can't read: move, delete, give the right back."""
import getpass, os, shutil, subprocess, sys, tempfile
me = os.environ["USERNAME"]
def cacls(*a): return subprocess.run(["icacls", *a], capture_output=True, text=True)
def ps(line): return subprocess.run(["powershell", "-NoProfile", "-Command", line], capture_output=True, text=True)
STATES = {
    "deny R,W": lambda p, d: cacls(p, "/deny", f"{me}:(R,W)"),
    "deny R": lambda p, d: cacls(p, "/deny", f"{me}:(R)"),
    "deny RD,WD (data alone)": lambda p, d: cacls(p, "/deny", f"{me}:(RD,WD)"),
    "deny F": lambda p, d: cacls(p, "/deny", f"{me}:(F)"),
    "no rights at all, own file": lambda p, d: cacls(p, "/inheritance:r"),
    "no rights, folder with modify only": lambda p, d: (cacls(d, "/inheritance:r", "/grant", f"{me}:(OI)(CI)(M)"), cacls(p, "/inheritance:r")),
    "SYSTEM's file, no rights": lambda p, d: (cacls(p, "/inheritance:r", "/grant", "SYSTEM:(F)"), cacls(p, "/setowner", "SYSTEM")),
}
def way_rename(p, to): os.rename(p, to)
def way_delete(p, to): os.remove(p)
def way_reset(p, to):
    r = cacls(p, "/reset"); assert not r.returncode, r.stderr.strip() or r.stdout.strip()
    open(p, "r+b").close()
def way_ps_move(p, to):
    r = ps(f"Move-Item -LiteralPath '{p}' -Destination '{to}' -ErrorAction Stop"); assert not r.returncode, r.stderr.strip()[:150]
def way_grant(p, to):
    r = cacls(p, "/grant", f"{me}:(R,W)"); open(p, "r+b").close()
for state, do in STATES.items():
    for way in (way_rename, way_ps_move, way_delete, way_reset, way_grant):
        d = tempfile.mkdtemp(); g = os.path.join(d, "Dark Sun"); os.mkdir(g); p = os.path.join(g, "obsidian-edition.lock"); open(p, "w").write("{}")
        do(p, g)
        try: open(p, "rb").close(); read = "READS"
        except OSError as e: read = f"no read ({e.winerror})"
        try: way(p, os.path.join(d, "away")); said = "works"
        except Exception as e: said = f"{type(e).__name__} {str(e)[:110]!r}"
        print(f"{state:36} {read:14} {way.__name__:12} {said}", flush=True)
