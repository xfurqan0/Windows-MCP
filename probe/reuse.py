"""End a program by name after Windows gave it the PID of an earlier one: reuse.py <seconds per case>"""

import collections
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from windows_mcp.process.service import kill_process

folder = Path(tempfile.mkdtemp())
EARLIER, PROGRAM = "probe-earlier.exe", "probe-program.exe"
for name in (EARLIER, PROGRAM):
    shutil.copy(os.environ["COMSPEC"], folder / name)


def start(name):
    return subprocess.Popen(
        [folder / name],
        stdin=subprocess.PIPE,
        stdout=subprocess.DEVNULL,
        creationflags=subprocess.DETACHED_PROCESS,
    )


def end(process):
    process.kill()
    process.communicate()


def program_with_earlier_pid(earlier_name):
    earlier = [start(earlier_name) for _ in range(150)]
    kill_process(name="probe-nothing")  # an earlier call of the tool
    pids = {p.pid for p in earlier}
    for p in earlier:
        end(p)
    earlier.clear()
    del p
    for _ in range(4000):
        process = start(PROGRAM)
        if process.pid in pids:
            return process
        end(process)
    raise SystemExit("no PID came back")


def answer(name, process):
    text = kill_process(name=name).replace(str(process.pid), "N")
    time.sleep(0.2)
    return f"{text!r}, {'still running' if process.poll() is None else 'ended'}"


for case, earlier, asked in (
    ("other name before, asked for the program", EARLIER, PROGRAM),
    ("same name before, asked for the program", PROGRAM, PROGRAM),
    ("other name before, asked for the earlier name", EARLIER, EARLIER),
):
    results = collections.Counter()
    until = time.monotonic() + int(sys.argv[1])
    while time.monotonic() < until:
        process = program_with_earlier_pid(earlier)
        first = answer(asked, process)
        second = answer(asked, process) if "still" in first else "-"
        third = answer(asked, process) if "still" in second else "-"
        results[(first, second, third)] += 1
        end(process)
    print(f"\n{case}:")
    for (first, second, third), count in results.items():
        print(f"  {count} times\n    1. {first}\n    2. {second}\n    3. {third}", flush=True)
