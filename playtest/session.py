"""session.py start|stop PIDFILE [COMMAND ...]: manage processes started by the playtest kit.
The plain PID is also read by live.py. Its companion record identifies the boot and process
start time, so a stale or externally created PID file cannot authorize stopping another run."""
import fcntl
import os
from pathlib import Path
import select
import signal
import subprocess
import sys


def identity(pid):
    stat = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
    return (Path("/proc/sys/kernel/random/boot_id").read_text().strip(), str(pid), stat[19])


def stop(path):
    owner = path.with_suffix(".owner")
    if not owner.exists():
        return
    record = owner.read_text().split()
    pid = int(record[1])
    try:
        # Hold a reference to this process while checking its identity.
        fd = os.pidfd_open(pid)
    except ProcessLookupError:
        fd = None
    if fd is not None:
        try:
            if list(identity(pid)) == record:
                closed = select.poll()
                closed.register(fd, select.POLLIN)
                signal.pidfd_send_signal(fd, signal.SIGTERM)
                if not closed.poll(2000):
                    signal.pidfd_send_signal(fd, signal.SIGKILL)
                    if not closed.poll(2000):
                        raise RuntimeError(f"process {pid} has not exited")
        except (FileNotFoundError, ProcessLookupError):
            pass
        finally:
            os.close(fd)
    owner.unlink()
    if path.exists() and path.read_text().strip() == str(pid):
        path.unlink()


def manage(action, path, command):
    if action == "stop":
        stop(path)
        return
    if action != "start" or not command:
        raise SystemExit(__doc__)
    if path.with_suffix(".owner").exists():
        raise SystemExit(f"stop the previous session recorded in {path} first")
    if path.exists():
        old_pid = int(path.read_text().strip())
        if Path(f"/proc/{old_pid}").exists():
            raise SystemExit(f"{path} already points to an unmanaged process")
    proc = subprocess.Popen(command, start_new_session=True, stdin=subprocess.DEVNULL)
    try:
        record = identity(proc.pid)
        path.with_suffix(".owner").write_text(" ".join(record))
        path.write_text(str(proc.pid) + "\n")
    except BaseException:
        proc.kill()
        proc.wait()
        raise


if __name__ == "__main__":
    action, filename, *command = sys.argv[1:]
    path = Path(filename)
    with path.with_suffix(".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        manage(action, path, command)
