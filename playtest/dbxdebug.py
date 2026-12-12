"""dbxdebug.py start DOSBOX-X [GAMEDIR] | cmd COMMAND... | stop: the game in a heavy-debug DOSBox-X whose own debugger a script drives (break on code, an interrupt or a memory change; registers; memory dumps).
DOSBOX-X is a build with the debugger (`./configure --enable-sdl2 --enable-debug=heavy`; RESEARCH-CODE.md,
"DOSBox-X's debugger driven by a script"). GAMEDIR (default $WORK/inst) is mounted as C: and DSUN.EXE run: the
stock game, no Loader and no dice log; use a copy when the game must not write its own folder.
`start` writes $WORK/dbxdebug/dosbox-x.conf (mcp_server=PORT, sound and MIDI off: MIDI's TiMidity handler takes
port 7777 first and the emulator hangs), starts a listener (this file, `serve`) and DOSBox-X under `script`
(the debugger wants a terminal) on PT_DISPLAY (default :57; an Xvfb is started there if none). DOSBox-X dials
the listener; `cmd` sends one debugger command through it and prints the reply, e.g.
  python3 dbxdebug.py cmd EV CS IP DS        (registers)
  python3 dbxdebug.py cmd BPINT 21 3D        (stop at the next DOS file open; then `cmd RUN`)
  python3 dbxdebug.py cmd BPM 4B7A:9E18      (stop when the byte changes)
  python3 dbxdebug.py cmd MEMDUMP 493F:8C 20 (writes MEMDUMP.TXT in $WORK/dbxdebug)
A breakpoint's hit sends nothing: poll `cmd EV CS IP` (CS:IP stays put while stopped). `stop` ends the
DOSBox-X and the listener it started (their pids in $WORK/dbxdebug). Game addresses in our docs are DSUN.EXE
file offsets: find an overlay's code at its run-time segment by its bytes first.
"""
import os
import select
import signal
import socket
import subprocess
import sys
import time

import paths

DIR = os.path.join(paths.WORK, 'dbxdebug')
SOCK = os.path.join(DIR, 'cmd.sock')
PORT = int(os.environ.get('PT_DBX_PORT', '7799'))
DISPLAY = os.environ.get('PT_DISPLAY', ':57')
CONF = """[sdl]
output=surface
[dosbox]
machine=svga_s3
memsize=16
mcp_server={port}
[cpu]
cycles=fixed 20000
[mixer]
nosound=true
[sblaster]
sbtype=none
[speaker]
pcspeaker=false
[midi]
mpu401=none
mididevice=none
[autoexec]
mount c "{game}"
c:
DSUN.EXE
"""


def serve() -> None:
    """Accept DOSBox-X's connection on PORT and pass commands from SOCK to it, one at a time."""
    tcp = socket.socket()
    tcp.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    tcp.bind(('127.0.0.1', PORT))
    tcp.listen(1)
    dbx, _ = tcp.accept()
    dbx.settimeout(None)
    tcp.settimeout(10)  # (a DOSBox-X that went away: the next request waits this long for it to dial again)
    if os.path.exists(SOCK):
        os.remove(SOCK)
    unix = socket.socket(socket.AF_UNIX)
    unix.bind(SOCK)
    unix.listen(4)
    number, pending = 0, b''
    while True:
        client, _ = unix.accept()
        with client:
            line = client.makefile('rb').readline().decode().strip()
            number += 1
            if line.split(' ', 1)[0] not in ('PING', 'BREAK', 'EXEC'):
                line = 'EXEC ' + line
            if dbx is None:  # (gone at the last request: answered at once then, taken back now if it dialled)
                try:
                    dbx, _ = tcp.accept()
                    pending = b''
                except socket.timeout:
                    client.sendall(b'(DOSBox-X not connected)\n')
                    continue
            dbx.sendall(f'REQ {number} {line}\n'.encode())
            reply, begin, end = [], f'BEGIN {number}'.encode(), f'END {number}'.encode()
            started = False  # (a late reply to an earlier request, after its 10 s, skipped up to this one's BEGIN)
            deadline = time.time() + 10
            while time.time() < deadline:
                ready, _, _ = select.select([dbx], [], [], 0.2)
                if not ready:
                    continue
                data = dbx.recv(65536)
                if not data:  # DOSBox-X gone: this request answered now, the next one waits for it to dial again
                    reply.append(b'(DOSBox-X disconnected)')
                    dbx = None
                    break
                pending += data
                done = False
                while b'\n' in pending:
                    got, pending = pending.split(b'\n', 1)
                    if got == begin:
                        started = True
                    elif started and got == end:
                        done = True
                        break
                    elif started:
                        reply.append(got)
                if done:
                    break
            else:
                reply.append(b'(no reply in 10 s)')
            client.sendall(b'\n'.join(reply) + b'\n')


def cmd(words) -> None:
    """Send one debugger command; print its reply."""
    s = socket.socket(socket.AF_UNIX)
    s.connect(SOCK)
    s.sendall((' '.join(words) + '\n').encode())
    s.shutdown(socket.SHUT_WR)
    out = b''
    while True:
        data = s.recv(65536)
        if not data:
            break
        out += data
    sys.stdout.write(out.decode(errors='replace'))


def start(program: str, game: str) -> None:
    """The listener, then DOSBox-X with the debugger's control port, on DISPLAY."""
    stop()
    os.makedirs(DIR, exist_ok=True)
    conf = os.path.join(DIR, 'dosbox-x.conf')
    with open(conf, 'w') as f:
        f.write(CONF.format(port=PORT, game=os.path.abspath(game)))
    env = dict(os.environ, DISPLAY=DISPLAY, SDL_AUDIODRIVER='dummy', TERM='xterm')
    if not os.path.exists('/tmp/.X11-unix/X' + DISPLAY.lstrip(':')):
        subprocess.Popen(['Xvfb', DISPLAY, '-screen', '0', '1024x768x24'], start_new_session=True,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1)
    listener = subprocess.Popen([sys.executable, os.path.abspath(__file__), 'serve'], start_new_session=True,
                                stdout=subprocess.DEVNULL, stderr=open(os.path.join(DIR, 'serve.err'), 'w'))
    time.sleep(0.5)
    emulator = subprocess.Popen(['script', '-qfc', f'"{program}" -conf "{conf}"', os.path.join(DIR, 'dosbox-x.tty')],
                                cwd=DIR, env=env, start_new_session=True, stdin=subprocess.DEVNULL,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for name, proc in (('serve.pid', listener), ('dosbox-x.pid', emulator)):
        with open(os.path.join(DIR, name), 'w') as f:
            f.write(str(proc.pid))
    for _ in range(60):
        if os.path.exists(SOCK):
            print(f'DOSBox-X connected; display {DISPLAY}; folder {DIR}')
            return
        time.sleep(0.5)
    print(f'DOSBox-X did not connect in 30 s: see {DIR}/dosbox-x.tty')


def children(pid: int):
    """The pids whose parent is PID."""
    out = []
    for entry in os.listdir('/proc'):
        if entry.isdigit():
            try:
                stat = open(f'/proc/{entry}/stat').read()
            except OSError:
                continue
            if int(stat.rsplit(')', 1)[1].split()[1]) == pid:
                out.append(int(entry))
    return out


def ours(pid: int, mark: bytes) -> bool:
    """PID is still the process this tool started (its command line holds MARK), not another that took its
    number after a restart: only that one is killed."""
    try:
        return mark in open(f'/proc/{pid}/cmdline', 'rb').read()
    except OSError:
        return False


def stop() -> None:
    """End the DOSBox-X (killed outright: a TERM brings up a quit question that waits on its terminal for
    ever), its `script` session and the listener this tool started, and the listener's socket."""
    for name, mark in (('dosbox-x.pid', b'dosbox-x.tty'), ('serve.pid', b'dbxdebug.py')):
        path = os.path.join(DIR, name)
        if not os.path.exists(path):
            continue
        pid = int(open(path).read())
        os.remove(path)
        if not ours(pid, mark):
            continue
        for victim in children(pid) + [pid]:
            try:
                os.kill(victim, signal.SIGKILL)
            except ProcessLookupError:
                pass
    if os.path.exists(SOCK):
        os.remove(SOCK)


if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] not in ('start', 'serve', 'cmd', 'stop'):
        sys.exit(__doc__ or 'dbxdebug.py start DOSBOX-X [GAMEDIR] | cmd COMMAND... | stop')
    if sys.argv[1] == 'start':
        start(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else paths.GAME)
    elif sys.argv[1] == 'serve':
        serve()
    elif sys.argv[1] == 'cmd':
        cmd(sys.argv[2:])
    else:
        stop()
