#!/usr/bin/env python3
"""Runs the same command lines with two sets of programs and shows every difference.

    compare.py --reference DIR --subject DIR [--only NAME] [--random COUNT] [--seed N]

Each line of cases/NAME.cases is a line for bash. It runs twice, in two equal folders, once with
the programs of each set first in PATH. Output, errors, exit code and the files left behind must be
the same. With --random the command also runs on made up files and options.
"""

import argparse
import concurrent.futures
import os
import queue
import random
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import threading
import time

import group
import randomly

HERE = os.path.dirname(os.path.abspath(__file__))


def state(folder):
    """What a case left behind: names, kinds, rights, times that were set, contents."""
    found = []
    for root, folders, files in os.walk(os.fsencode(folder)):
        folders.sort()
        for name in sorted(folders + files):
            path = os.path.join(root, name)
            try:
                facts = os.lstat(path)
            except PermissionError:
                found.append([os.path.relpath(path, os.fsencode(folder)), "closed"])
                continue
            kind = stat.S_IFMT(facts.st_mode)
            entry = [os.path.relpath(path, os.fsencode(folder)), oct(facts.st_mode), facts.st_nlink]
            if facts.st_mtime < 1500000000:
                entry.append(facts.st_mtime_ns)
            if kind == stat.S_IFLNK:
                entry.append(os.readlink(path))
            if kind == stat.S_IFREG:
                try:
                    with open(path, "rb") as file:
                        # A file with a hole can be larger than the memory: its start and its size are enough.
                        entry.append(file.read(1 << 24))
                        if facts.st_size > 1 << 24:
                            entry.append(facts.st_size)
                except PermissionError:
                    entry.append("closed")
            found.append(entry)
    return found


def environment(programs, language):
    return {
        "PATH": programs + ":/usr/bin:/bin",
        # Messages stay in English, since only GNU translates them.
        "LANG": language,
        "LC_MESSAGES": "C",
        "TZ": "Europe/Rome",
        "HOME": "/nowhere",
    }


def clean(folder):
    for root, folders, _ in os.walk(folder):
        for name in folders:
            path = os.path.join(root, name)
            if not os.path.islink(path):
                os.chmod(path, 0o755)
    shutil.rmtree(folder, ignore_errors=True)
    # The commands may have removed the folder above too.
    os.makedirs(folder, exist_ok=True)


def run(programs, folder, line, language, together, limit):
    # Some lines wait for ever, such as those that read a pipe without another end.
    try:
        done = group.run(
            ["bash", "-c", "umask 022; " + line],
            limit=limit,
            cwd=folder,
            env=environment(programs, language),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT if together else subprocess.PIPE,
        )
    except subprocess.TimeoutExpired:
        return "never ends", b"", b""
    # Both sets are known by the same name, for commands that show PATH.
    known = programs.encode()
    return done.returncode, done.stdout.replace(known, b"PROGRAMS"), (done.stderr or b"").replace(known, b"PROGRAMS")


def in_order(result):
    """Folders are read in the order of the numbers of their files, which differ between two runs."""
    return (result[0],) + tuple(b"\n".join(sorted(part.split(b"\n"))) for part in result[1:3]) + result[3:]


def same(sets, folder, line, language, together, any_order=False):
    def turn(programs, limit):
        clean(folder)
        return run(programs, folder, line, language, together, limit) + (state(folder),)

    seen, minute = None, 0
    # Some commands show the time, so both must run in the same minute.
    while seen is None or seen[0] != seen[1] and minute != time.time() // 60:
        minute = time.time() // 60
        seen = [turn(programs, 10) for programs in sets]
        # A busy computer can make one of them late.
        if (seen[0][0] == "never ends") != (seen[1][0] == "never ends"):
            seen = [turn(programs, 60) for programs in sets]
    # Debian added this warning to the program of GNU.
    note = rb"\S+: warning: behavior of -n is non-portable[^\n]*\n"
    seen = [(one[0],) + tuple(re.sub(note, b"", part) if b"non-portable" in (part or b"") else part for part in one[1:3]) + one[3:] for one in seen]
    # What is copied before a folder meets itself depends on the numbers that its files got.
    if b"into itself" in (seen[0][1] if together else seen[0][2]):
        seen = [(one[0], b"", b"" if together else one[2], []) for one in seen]
    if any_order:
        seen = [in_order(one) for one in seen]
    if seen[0] == seen[1] or not together and randomly.is_known(*seen):
        return True
    print(f"DIFFERENT ({language}{', together' if together else ''}): {line}")
    for name, one, two in zip(("code", "output", "errors", "files"), *seen):
        if one != two:
            randomly.show_part(name, one, two)
    return False


def with_start(lines):
    """A line "every: COMMANDS" puts COMMANDS before each of the lines after it."""
    found, start = [], ""
    for line in lines:
        if line.startswith("every: "):
            start = line[7:] + "; "
        else:
            found.append(start + line)
    return found


def main():
    reader = argparse.ArgumentParser()
    reader.add_argument("--reference", required=True)
    reader.add_argument("--subject", required=True)
    reader.add_argument("--only")
    reader.add_argument("--random", type=int, default=0)
    reader.add_argument("--seed", type=int, default=1)
    reader.add_argument("--stop", type=int, default=20, help="give up after so many differences")
    reader.add_argument("--only-random", action="store_true", help="leave out the written cases")
    reader.add_argument("--languages", default="", help="more languages to use, such as it_IT.UTF-8,en_US.UTF-8")
    reader.add_argument("--jobs", type=int, default=4, help="how many lines to run at the same time")
    given = reader.parse_args()
    more = [one for one in given.languages.split(",") if one]
    randomly.LANGUAGES.extend(more * 3)
    sets = [os.path.abspath(given.reference), os.path.abspath(given.subject)]
    wrong = 0
    # A program that is missing would be found further on in PATH and compared by mistake.
    names = sorted(name[:-6] for name in os.listdir(os.path.join(HERE, "cases")))
    if given.only:
        names = given.only.split(",")
    for programs in sets:
        for name in names:
            if not os.access(os.path.join(programs, name), os.X_OK):
                sys.exit(f"{programs} has no program {name}")
    with tempfile.TemporaryDirectory() as place, concurrent.futures.ThreadPoolExecutor(given.jobs) as pool:
        spare = queue.Queue()
        for index in range(given.jobs):
            os.makedirs(os.path.join(place, str(index), "work"))
            spare.put(os.path.join(place, str(index), "work"))

        def in_folder(work, *rest):
            folder = spare.get()
            try:
                return work(folder, *rest)
            finally:
                spare.put(folder)

        for name in names:
            path = os.path.join(HERE, "cases", name + ".cases")
            with open(path, encoding="utf-8") as file:
                lines = [line.rstrip("\n") for line in file if line.strip() and line[0] != "#"]
            lines = with_start(lines) if not given.only_random else []
            source = random.Random(given.seed)
            made = getattr(randomly, "make_" + name.replace("[", "bracket"), None)
            # Commands that change files are compared by a whole line and by what it leaves behind.
            line_of = getattr(randomly, "line_" + name.replace("[", "bracket"), None)
            turns = [(written, line) for line in lines]
            if line_of:
                turns += [(drawn, line_of(source)) for _ in range(given.random)]
            elif made:
                turns += [(invented, (made, source.randrange(1 << 60))) for _ in range(given.random)]
            count = failed = 0
            for done in pool.map(lambda turn: in_folder(turn[0], sets, turn[1], more), turns):
                count += done[0]
                failed += done[1]
                if failed >= given.stop:
                    STOPPED.set()
            STOPPED.clear()
            print(f"{name}: {count} comparisons, {failed} different", flush=True)
            wrong += failed
    sys.exit(1 if wrong else 0)


# Set once there are enough differences.
STOPPED = threading.Event()


def written(folder, sets, line, more):
    """Runs a written line in each language. Returns how many comparisons that took and how many failed."""
    count = 0
    for language, together in (("C.UTF-8", False), ("C", False), ("C.UTF-8", True), *((one, False) for one in more)):
        if STOPPED.is_set():
            break
        count += 1
        if not same(sets, folder, line, language, together):
            return count, 1
    return count, 0


def drawn(folder, sets, line, more):
    if STOPPED.is_set():
        return 0, 0
    return 1, 0 if same(sets, folder, line, "C.UTF-8", False, True) else 1


def invented(folder, sets, work, more):
    if STOPPED.is_set():
        return 0, 0
    made, seed = work
    clean(folder)
    return 1, 0 if made(random.Random(seed), sets, folder, environment) else 1


if __name__ == "__main__":
    main()
