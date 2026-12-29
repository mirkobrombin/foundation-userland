#!/usr/bin/env python3
"""Runs the same command lines with two sets of programs and shows every difference.

    compare.py --reference DIR --subject DIR [--only NAME] [--random COUNT] [--seed N]

Each line of cases/NAME.cases is a line for bash. It runs twice, in two equal folders, once with
the programs of each set first in PATH. Output, errors, exit code and the files left behind must be
the same. With --random the command also runs on made up files and options.
"""

import argparse
import os
import random
import shutil
import stat
import subprocess
import sys
import tempfile

import randomly

HERE = os.path.dirname(os.path.abspath(__file__))


def state(folder):
    """What a case left behind: names, kinds, rights, times that were set, contents."""
    found = []
    for root, folders, files in os.walk(os.fsencode(folder)):
        folders.sort()
        for name in sorted(folders + files):
            path = os.path.join(root, name)
            facts = os.lstat(path)
            kind = stat.S_IFMT(facts.st_mode)
            entry = [os.path.relpath(path, os.fsencode(folder)), oct(facts.st_mode), facts.st_nlink]
            if facts.st_mtime < 1500000000:
                entry.append(facts.st_mtime_ns)
            if kind == stat.S_IFLNK:
                entry.append(os.readlink(path))
            if kind == stat.S_IFREG:
                try:
                    with open(path, "rb") as file:
                        entry.append(file.read())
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
    os.mkdir(folder)


def run(programs, folder, line, language, together):
    done = subprocess.run(
        ["bash", "-c", "umask 022; " + line],
        cwd=folder,
        env=environment(programs, language),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT if together else subprocess.PIPE,
        timeout=60,
    )
    return done.returncode, done.stdout, done.stderr


def same(sets, folder, line, language, together):
    seen = []
    for programs in sets:
        clean(folder)
        result = run(programs, folder, line, language, together)
        seen.append(result + (state(folder),))
    if seen[0] == seen[1]:
        return True
    print(f"DIFFERENT ({language}{', together' if together else ''}): {line}")
    for name, one, two in zip(("code", "output", "errors", "files"), *seen):
        if one != two:
            randomly.show_part(name, one, two)
    return False


def main():
    reader = argparse.ArgumentParser()
    reader.add_argument("--reference", required=True)
    reader.add_argument("--subject", required=True)
    reader.add_argument("--only")
    reader.add_argument("--random", type=int, default=0)
    reader.add_argument("--seed", type=int, default=1)
    reader.add_argument("--stop", type=int, default=20, help="give up after so many differences")
    reader.add_argument("--languages", default="", help="more languages to use, such as it_IT.UTF-8,en_US.UTF-8")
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
    with tempfile.TemporaryDirectory() as place:
        folder = os.path.join(place, "work")
        os.mkdir(folder)
        for name in names:
            count = failed = 0
            path = os.path.join(HERE, "cases", name + ".cases")
            with open(path, encoding="utf-8") as file:
                lines = [line.rstrip("\n") for line in file if line.strip() and line[0] != "#"]
            for line in lines:
                for language, together in (
                    ("C.UTF-8", False), ("C", False), ("C.UTF-8", True), *((one, False) for one in more)
                ):
                    count += 1
                    if not same(sets, folder, line, language, together):
                        failed += 1
                        break
                if wrong + failed >= given.stop:
                    break
            source = random.Random(given.seed)
            made = getattr(randomly, "make_" + name.replace("[", "bracket"), None)
            for _ in range(given.random if made else 0):
                if wrong + failed >= given.stop:
                    break
                count += 1
                failed += not made(source, sets, folder, environment)
            print(f"{name}: {count} comparisons, {failed} different")
            wrong += failed
    sys.exit(1 if wrong else 0)


if __name__ == "__main__":
    main()
