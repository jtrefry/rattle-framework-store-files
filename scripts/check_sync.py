#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Watch a program that saves, and check that each save is on the disk before
the program says so. Needs strace.

    check_sync.py bazel-bin/crash

`src/pretend.rt` tries a power cut at every step, on a disk that is not real.
This checks that the real one does the steps it is told to: that text is safe
before a name points to it, and that a name is safe before anybody relies on it.
"""

import re
import subprocess
import sys
import tempfile
from pathlib import Path

CALL = re.compile(r"^\d+ +(\w+)\((.*)\) += (-?\d+)")
CALLS = "fsync,fdatasync,rename,renameat,renameat2,unlink,unlinkat,mkdir,mkdirat,write"


def check(log):
    """How many saves were answered. Stops at the first that was not safe."""
    text, names, answered = set(), set(), 0
    for line in log.splitlines():
        call = CALL.match(line)
        if not call or call.group(3).startswith("-"):
            continue
        what, words, _ = call.groups()
        inside = re.match(r"(\d+)<([^>]*)>", words)
        paths = [Path(path) for path in re.findall(r'"([^"]*)"', words)]
        if what == "write" and inside.group(1) == "1":
            assert not text and not names, f"save {answered + 1} was answered before these were safe: {text | names}"
            answered += 1
        elif what == "write" and inside.group(1) != "2":
            text.add(Path(inside.group(2)))
        elif what in ("fsync", "fdatasync"):
            path = Path(inside.group(2))
            text.discard(path)
            names = {name for name in names if name.parent != path}
        elif what.startswith("rename"):
            assert paths[0] not in text, f"{paths[1]} got its name before its text was safe"
            names.add(paths[1])
        elif what.startswith(("unlink", "mkdir")):
            names.add(paths[0])
    return answered


def main():
    program = Path(sys.argv[1]).resolve()
    with tempfile.TemporaryDirectory() as work:
        log = Path(work, "log")
        trace = ["strace", "-f", "-y", "-qq", "-s", "0", "-e", f"trace={CALLS}", "-o", str(log)]
        # The program saves without end. Killing strace alone would leave it running.
        run = ["timeout", "-s", "KILL", "3", str(program), "write", str(Path(work, "new/data"))]
        subprocess.run([*trace, *run], stdout=subprocess.PIPE)
        answered = check(log.read_text())
    assert answered >= 10, f"only {answered} saves in 3 seconds"
    print(f"{answered} saves, each safe from a power cut before it was answered")


if __name__ == "__main__":
    main()
