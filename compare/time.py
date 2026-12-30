#!/usr/bin/env python3
"""Times the same work with several sets of programs, taking turns.

    time.py [--turns N] [--core N] [--only TEXT] NAME=DIR...

Each case runs once per set in every turn, on one core, and the table shows the median of all turns
in milliseconds. The first set is the one the others are compared with. The start of a program is
measured with programs that do nothing else.
"""

import argparse
import os
import random
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

LANGUAGE = "C.UTF-8"


def text(size, fresh=4000000):
    """English like words of different lengths, some accents, lines of about seventy bytes.

    After `fresh` bytes they start again."""
    source = random.Random(7)
    words = ["".join(source.choice("etaoinshrdlucmfwypvbgkjqxz") for _ in range(source.randrange(2, 11)))
             for _ in range(3000)] + ["perch\u00e9", "caff\u00e8", "\u00fcber", "na\u00efve"]
    lines = []
    length = 0
    while length < fresh:
        line = " ".join(source.choice(words) for _ in range(source.randrange(4, 18))) + "\n"
        lines.append(line)
        length += len(line)
    part = "".join(lines).encode()
    return (part * (size // len(part) + 1))[:size]


# Words and patterns that are common, rare or not there at all.
GREP = [
    ("grep, a rare word", "-c", "perch\u00e9"),
    ("grep, no match", "-c", "nowhere"),
    ("grep -i, no match", "-ci", "nowhere"),
    ("grep -w", "-cw", "the"),
    ("grep, a class", "-c", "[0-9][0-9]"),
    ("grep, any between", "-c", "a.*b.*c"),
    ("grep, a line", "-c", "^a.*z$"),
    ("grep -E, three words", "-cE", "(foo|bar|baz)"),
    ("grep -F, three words", "-cF", "-e", "foo", "-e", "bar", "-e", "baz"),
    ("grep, a group again", "-c", "\\(ab\\).*\\1"),
    ("grep, most lines", "e"),
    ("grep -v", "-v", "e"),
    ("grep -n", "-n", "ea"),
    ("grep -o", "-o", "q[a-z]*"),
    ("grep --color", "--color=always", "ea"),
]


def cases(folder):
    big, plain, small = (os.path.join(folder, name) for name in ("big", "plain", "small"))
    data = text(200000000)
    with open(big, "wb") as file:
        file.write(data)
    with open(plain, "wb") as file:
        file.write(data.decode(errors="ignore").encode("ascii", "ignore"))
    with open(small, "wb") as file:
        file.write(data[:2000])
    null = os.open(os.devnull, os.O_WRONLY)
    copy = os.path.join(folder, "copy")
    yield "start: true", ["true"], null, 200
    yield "start: cat of 2 kB", ["cat", small], null, 200
    yield "start: wc of 2 kB", ["wc", small], null, 200
    tree = os.path.join(folder, "tree")
    source = random.Random(5)
    for number in range(60):
        inner = os.path.join(tree, str(number % 6), str(number))
        os.makedirs(inner, exist_ok=True)
        for index in range(50):
            with open(os.path.join(inner, f"{index}.txt"), "wb") as file:
                file.write(data[: source.choice((20, 200, 1000, 2000, 8000, 20000))])
    made = os.path.join(folder, "made")
    yield "start: cp of 2 kB", ["cp", small, copy], null, 200
    yield "cp -r of 3000 files", ["cp", "-r", tree, made], "fresh", 1
    yield "cp -a of 3000 files", ["cp", "-a", tree, made], "fresh", 1
    many = os.path.join(folder, "many")
    os.mkdir(many)
    names = text(400000).decode(errors="ignore").split()
    for index in range(20000):
        with open(os.path.join(many, f"{names[index]}-{index}"), "wb") as file:
            file.write(data[: source.choice((0, 20, 200))])
    yield "start: ls of 6 names", ["ls", tree], null, 200
    yield "ls of 20000 files", ["ls", many], null, 3
    yield "ls -l of 20000 files", ["ls", "-l", many], null, 1
    yield "ls --color of 20000 files", ["ls", "--color=always", "-C", "-w", "100", many], null, 1
    yield "ls -t of 20000 files", ["ls", "-t", many], null, 1
    yield "ls -lR of 3000 files", ["ls", "-lR", tree], null, 5
    yield "cat to a file", ["cat", big], copy, 1
    yield "cat to a pipe", ["cat", big], "pipe", 1
    yield "cat -n", ["cat", "-n", big], null, 1
    yield "cat -A", ["cat", "-A", big], null, 1
    yield "wc", ["wc", big], null, 1
    yield "wc, ASCII only", ["wc", plain], null, 1
    yield "wc -l", ["wc", "-l", big], null, 1
    yield "wc -m", ["wc", "-m", big], null, 1
    yield "wc -L", ["wc", "-L", big], null, 1
    for title, *words in GREP:
        yield title, ["grep", *words, big], "pipe", 1
    yield "start: grep of 2 kB", ["grep", "-c", "e", small], null, 200
    yield "grep -r, 3000 files", ["grep", "-r", "zebra\\|e", tree], "pipe", 5
    lines, numbers = os.path.join(folder, "lines"), os.path.join(folder, "numbers")
    data = text(50000000, 50000000)
    with open(lines, "wb") as file:
        file.write(data)
    source = random.Random(3)
    with open(numbers, "w") as file:
        for _ in range(1000000):
            file.write(f"{source.randrange(-1000000, 1000000)} {source.randrange(1000)}\n")
    with open(os.path.join(folder, "ordered"), "wb") as file:
        file.write(b"\n".join(sorted(data.split(b"\n"))) + b"\n")
    yield "start: sort of 2 kB", ["sort", small], null, 200
    yield "sort", ["sort", lines], null, 1
    yield "sort -r", ["sort", "-r", lines], null, 1
    yield "sort -u", ["sort", "-u", lines], null, 1
    yield "sort -f", ["sort", "-f", lines], null, 1
    yield "sort -k2,2", ["sort", "-k2,2", lines], null, 1
    yield "sort -n", ["sort", "-n", numbers], null, 1
    yield "sort -k2,2n -k1,1nr", ["sort", "-k2,2n", "-k1,1nr", numbers], null, 1
    yield "sort, numbers as text", ["sort", numbers], null, 1
    yield "sort -c, sorted before", ["sort", "-c", os.path.join(folder, "ordered")], null, 1


def once(programs, words, out, times):
    program = os.path.join(programs, words[0])
    environment = {"LC_ALL": LANGUAGE, "PATH": "/usr/bin", "TERM": "xterm"}
    reader = None
    if out == "fresh":
        # The last word is a folder that must not be there.
        shutil.rmtree(words[-1], ignore_errors=True)
        out = os.open(os.devnull, os.O_WRONLY)
    if out == "pipe":
        reader = subprocess.Popen(["cat"], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL)
        target = reader.stdin.fileno()
    else:
        target = out if isinstance(out, int) else os.open(out, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    actions = [(os.POSIX_SPAWN_DUP2, target, 1)]
    start = time.perf_counter()
    for _ in range(times):
        child = os.posix_spawn(program, words, environment, file_actions=actions)
        _, state = os.waitpid(child, 0)
        if state not in (0, 256 if words[0] == "grep" else 0):
            sys.exit(f"{program} {words} failed with {state}")
    spent = time.perf_counter() - start
    if reader:
        reader.stdin.close()
        reader.wait()
    elif not isinstance(out, int):
        os.close(target)
    return spent / times * 1000


def main():
    reader = argparse.ArgumentParser()
    reader.add_argument("sets", nargs="+", metavar="NAME=DIR")
    reader.add_argument("--turns", type=int, default=9)
    reader.add_argument("--core", type=int)
    reader.add_argument("--only", default="")
    reader.add_argument("--language", default="C.UTF-8")
    given = reader.parse_args()
    global LANGUAGE
    LANGUAGE = given.language
    if given.core is not None:
        os.sched_setaffinity(0, {given.core})
    sets = [one.split("=", 1) for one in given.sets]
    print("| case | " + " | ".join(name for name, _ in sets) + " |")
    print("| --- |" + " ---: |" * len(sets))
    with tempfile.TemporaryDirectory(dir=os.environ.get("TIME_DIR")) as folder:
        for title, words, out, times in cases(folder):
            if given.only not in title:
                continue
            spent = [[] for _ in sets]
            for turn in range(given.turns):
                order = list(range(len(sets)))
                random.Random(turn).shuffle(order)
                for index in order:
                    if not os.path.exists(os.path.join(sets[index][1], words[0])):
                        continue
                    spent[index].append(once(sets[index][1], words, out, times))
            print(f"| {title} | " + " | ".join(f"{statistics.median(one):.2f}" if one else "" for one in spent) + " |", flush=True)


if __name__ == "__main__":
    main()
