"""How long process_iter() takes with and without what it remembers, and a whole kill by name."""

import statistics
import subprocess
import sys
import time

import psutil

from windows_mcp.process.service import kill_process


def ms(call, count=30):
    times = []
    for _ in range(count):
        started = time.perf_counter()
        call()
        times.append((time.perf_counter() - started) * 1000)
    return f"median {statistics.median(times):6.1f} ms, highest {max(times):6.1f} ms"


def iterate():
    return list(psutil.process_iter(["pid", "name"]))


def cleared():
    psutil.process_iter.cache_clear()
    return iterate()


more = []
for extra in (0, 300):
    for _ in range(extra):
        more.append(
            subprocess.Popen([sys._base_executable, "-S", "-c", "import time; time.sleep(600)"],
                             creationflags=subprocess.DETACHED_PROCESS)
        )
    time.sleep(5 if extra else 1)
    iterate()
    admin = __import__("ctypes").windll.shell32.IsUserAnAdmin()
    print(f"psutil {psutil.__version__}, admin {admin}, {len(psutil.pids())} processes")
    print("  process_iter, remembered:", ms(iterate))
    print("  process_iter, cleared:   ", ms(cleared))
    print("  kill by name, no match:  ", ms(lambda: kill_process(name="probe-nothing")), flush=True)
for p in more:
    p.kill()
