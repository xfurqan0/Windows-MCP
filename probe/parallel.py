"""Kill by name from eight threads at once. Each has programs with a name of its own."""

import collections
import os
import shutil
import subprocess
import tempfile
import threading
import time
from pathlib import Path

from windows_mcp.process.service import kill_process

folder = Path(tempfile.mkdtemp())
results = collections.Counter()
until = time.monotonic() + 60


def work(number):
    name = f"probe-parallel-{number}.exe"
    shutil.copy(os.environ["COMSPEC"], folder / name)
    while time.monotonic() < until:
        process = subprocess.Popen(
            [folder / name],
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            creationflags=subprocess.DETACHED_PROCESS,
        )
        try:
            right = kill_process(name=name) == f"Terminated: {name} (PID {process.pid})"
            results["right" if right else "wrong answer"] += 1
        except Exception as e:
            results[repr(e)] += 1
        process.kill()
        process.communicate()


threads = [threading.Thread(target=work, args=(n,)) for n in range(8)]
for t in threads:
    t.start()
for t in threads:
    t.join()
print(dict(results))
