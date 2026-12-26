"""bye.py [LEVEL]: a scene's hook in the old slave pens: says Goodbye to the captive who speaks first, and with a
LEVEL makes the leader a thief of it (in memory), so the lock opens."""
import subprocess, sys, time
subprocess.run([sys.executable, 'click.py', '30', '173'])
time.sleep(1.5)
if len(sys.argv) > 1:
    subprocess.run([sys.executable, 'thief.py', '0', sys.argv[1]])
