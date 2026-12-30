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
    ("grep -c, a common word", "-c", "the"),
    ("grep -v, a common word", "-v", "the"),
    ("grep -x, no match", "-x", "the"),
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


# Commands that read no large file. Most of them only start, print a line and end.
SHORT = [
    ["echo", "some", "words"], ["printf", "%s %d\\n", "a", "12"], ["pwd"], ["basename", "/usr/bin/sort", ".c"], ["dirname", "/usr/bin/sort"],
    ["sleep", "0"], ["env"], ["env", "true"], ["printenv", "PATH"], ["nproc"], ["whoami"], ["id"], ["groups"], ["hostid"], ["uname", "-r"],
    ["arch"], ["sync", "/"], ["nice"], ["nice", "true"], ["test", "-f", "/etc/passwd"], ["[", "1", "-lt", "2", "]"],
    ["expr", "12", "*", "3"], ["expr", "abc", ":", "a\\(.*\\)"], ["factor", "720720"], ["seq", "3"],
]


def short_cases(folder):
    null = os.open(os.devnull, os.O_WRONLY)
    for words in SHORT:
        yield "start: " + " ".join(words), words, null, 200
    yield "yes, 4 GB", ["yes"], 4000000000, 1
    yield "seq 100000000", ["seq", "100000000"], "pipe", 1
    yield "seq 2 7 100000000", ["seq", "2", "7", "100000000"], "pipe", 1
    yield "seq 0 0.1 1000000", ["seq", "0", "0.1", "1000000"], "pipe", 1
    yield "seq -w 10000000", ["seq", "-w", "10000000"], "pipe", 1
    yield "seq -f %.3f 1000000", ["seq", "-f", "%.3f", "1000000"], "pipe", 1
    yield "seq -f %e 1000000", ["seq", "-f", "%e", "1000000"], "pipe", 1
    yield "seq -f %.1f 0 0.25 200000", ["seq", "-f", "%.1f", "0", "0.25", "200000"], "pipe", 1
    yield "seq 1e-3 1e-3 3000", ["seq", "1e-3", "1e-3", "3000"], "pipe", 1
    few, many, large = (os.path.join(folder, name) for name in ("few", "many", "large"))
    source = random.Random(9)
    with open(few, "w") as file:
        file.write("\n".join(map(str, range(1, 1000001))) + "\n")
    with open(many, "w") as file:
        file.write("\n".join(str(source.randrange(1 << 64)) for _ in range(3000)) + "\n")
    with open(large, "w") as file:
        file.write("\n".join(str(source.randrange(1 << 90)) for _ in range(40)) + "\n")
    yield "factor of 1 to 1000000", ["factor", "<" + few], "pipe", 1
    yield "factor of 3000 numbers of 64 bits", ["factor", "<" + many], "pipe", 1
    yield "factor of 40 numbers of 90 bits", ["factor", "<" + large], "pipe", 1
    yield "factor of two primes of 40 bits", ["factor", "1208925819615728686333009"], null, 3
    yield "printf with 100000 words", ["printf", "%s %d %x\\n"] + ["17"] * 100000, "pipe", 5
    for form, word in (
        ("%s", "word"), ("%12s", "word"), ("%-8.2s", "word"), ("%d", "12345"), ("%08d", "12345"), ("%+12.6d", "-12345"),
        ("%x", "48879"), ("%#10x", "48879"), ("%f", "17.25"), ("%.2f", "1234.567"), ("%12.3f", "3.14159"),
        ("%e", "12345.678"), ("%14.3e", "0.00012345"), ("%g", "0.0001234"), ("%-16.10g", "1234567.891"),
    ):
        yield f"printf '{form}' with 30000 words", ["printf", form + "\\n"] + [word] * 30000, "pipe", 5
        yield f"start: printf '{form}' {word}", ["printf", form + "\\n", word], "pipe", 100
    yield "echo with 100000 words", ["echo"] + ["word"] * 100000, "pipe", 5
    yield "expr with 100 digits", ["expr", "9" * 100, "*", "7" * 100], null, 200


# Commands that work through text. A word with a name in braces is a file that text_cases makes.
TEXT = [
    ["head", "-n", "500000", "{lines}"], ["head", "-c", "30M", "{lines}"], ["head", "-n", "-10", "{lines}"],
    ["tail", "{lines}"], ["tail", "-n", "500000", "{lines}"], ["tail", "-n", "+500000", "{lines}"], ["tail", "-n", "10", "<{lines}"],
    ["tee", "<{lines}"], ["tac", "{lines}"], ["tac", "-s", "e", "{lines}"], ["tac", "-r", "-s", "[xyz]", "{small}"],
    ["od", "{part}"], ["od", "-tx1", "{part}"], ["od", "-c", "{part}"], ["od", "-tx1z", "{part}"], ["od", "-td4", "{part}"], ["od", "-tx8", "{part}"],
    ["od", "-tf4", "{small}"], ["od", "-tf8", "{small}"], ["od", "-tfL", "{small}"], ["od", "{zeros}"], ["od", "-S", "8", "{part}"],
    ["cut", "-c1-20", "{lines}"], ["cut", "-b1-20", "{lines}"], ["cut", "-f2", "{table}"], ["cut", "-f1,3-4", "{table}"], ["cut", "-d ", "-f2", "{lines}"],
    ["paste", "{lines}", "{table}"], ["paste", "-s", "{lines}"], ["paste", "-d,", "-", "-", "<{lines}"],
    ["tr", "a-z", "A-Z", "<{lines}"], ["tr", "-d", "e", "<{lines}"], ["tr", "-s", " ", "<{lines}"], ["tr", "-cd", "[:alnum:]", "<{lines}"],
    ["uniq", "{sorted}"], ["uniq", "-c", "{sorted}"], ["uniq", "-d", "{few}"], ["uniq", "-i", "{few}"],
    ["comm", "{sorted}", "{other}"], ["comm", "-12", "{sorted}", "{other}"],
    ["nl", "{lines}"], ["nl", "-ba", "{lines}"], ["fold", "{lines}"], ["fold", "-s", "-w", "40", "{lines}"], ["fold", "-b", "-w", "40", "{lines}"],
    ["expand", "{table}"], ["unexpand", "-a", "{lines}"], ["join", "{keys}", "{values}"], ["join", "-t,", "-a1", "{keys}", "{values}"],
    ["base64", "{lines}"], ["base64", "-d", "{coded64}"], ["base32", "{lines}"], ["base32", "-d", "{coded32}"],
    ["basenc", "--base16", "{lines}"], ["basenc", "--base64url", "{lines}"], ["basenc", "--z85", "{even}"],
    ["tsort", "{pairs}"], ["shuf", "{lines}"], ["shuf", "-n", "10", "{lines}"], ["shuf", "-i", "1-1000000"], ["shuf", "-r", "-n", "1000000", "{few}"],
    ["sum", "{lines}"], ["sum", "-s", "{lines}"], ["md5sum", "{lines}"], ["b2sum", "{lines}"],
    ["split", "-l", "100000", "{lines}", "{memory}/part."], ["split", "-b", "1M", "{lines}", "{memory}/part."],
    ["split", "-C", "1M", "{lines}", "{memory}/part."], ["split", "-n", "l/20", "{lines}", "{memory}/part."], ["split", "-n", "r/20", "{lines}", "{memory}/part."],
    ["csplit", "-s", "-f", "{memory}/part.", "{lines}", "100000", "{{3}}"], ["csplit", "-s", "-f", "{memory}/part.", "{lines}", "/^zzz/", "{{*}}"],
    ["numfmt", "--to=si", "<{amounts}"], ["numfmt", "--from=si", "<{units}"], ["numfmt", "--to=iec", "--field=2", "--format=%.2f", "<{pairs}"],
    ["pr", "{lines}"], ["pr", "-t", "-n", "{lines}"], ["pr", "-3", "{lines}"], ["pr", "-m", "-t", "{lines}", "{table}"], ["pr", "-e", "-t", "{table}"],
]


def text_cases(folder):
    import base64
    source = random.Random(9)
    data = text(50000000, 50000000)
    lines = data.split(b"\n")
    table = b"\n".join(line.replace(b" ", b"\t") for line in lines)
    ordered = sorted(lines)
    made = {
        "lines": data, "table": table, "part": data[:10000000], "small": data[:1000000], "even": data[:49999988], "zeros": bytes(200000000),
        "sorted": b"\n".join(ordered) + b"\n", "other": b"\n".join(ordered[index] for index in range(0, len(ordered), 3)) + b"\n",
        "few": b"".join(b"%d words\n" % (number // 5) for number in range(1000000)),
        "keys": b"".join(b"%08d some words\n" % number for number in range(500000)),
        "values": b"".join(b"%08d other words\n" % number for number in range(0, 1000000, 2)),
        "coded64": base64.encodebytes(data), "coded32": b"\n".join(base64.b32encode(data[at:at + 45]) for at in range(0, len(data), 45)) + b"\n",
        "amounts": b"".join(b"%d\n" % source.randrange(10 ** source.randrange(1, 16)) for _ in range(500000)),
        "units": b"".join(b"%d.%d%c\n" % (source.randrange(1000), source.randrange(10), source.choice(b"KMGT")) for _ in range(500000)),
        "pairs": b"".join(b"%d %d\n" % tuple(sorted(source.sample(range(100000), 2))) for _ in range(200000)),
    }
    # Files in memory: the time to write 50 MB to a disk changes from run to run more than that of the command.
    memory = tempfile.TemporaryDirectory(dir="/dev/shm" if os.path.isdir("/dev/shm") else folder)
    places = {"folder": folder, "memory": memory.name}
    for name, content in made.items():
        places[name] = os.path.join(folder, name)
        with open(places[name], "wb") as file:
            file.write(content)
    null = os.open(os.devnull, os.O_WRONLY)
    for words in TEXT:
        title = " ".join(words).replace("{memory}/", "").replace("{", "").replace("}", "")
        yield title, [word.format(**places) if "{" in word else word for word in words], null, 1
    for name in sorted({words[0] for words in TEXT}):
        words = {
            "tr": ["a", "b", "<{small}"], "tee": ["<{small}"], "comm": ["{tiny}", "{tiny}"], "join": ["{tiny}", "{tiny}"], "basenc": ["--base16", "{tiny}"],
            "split": ["{tiny}", "{memory}/part."], "tsort": ["{tiny}"], "cut": ["-c1", "{tiny}"],
            "csplit": ["-s", "-f", "{memory}/part.", "{tiny}", "2"], "numfmt": ["--to=si", "1500"],
        }.get(name, ["{tiny}"])
        places["tiny"] = places["small"] = os.path.join(folder, "tiny")
        with open(places["tiny"], "wb") as file:
            file.write(b"a b\nc d\n")
        yield "start: " + name, [name] + [word.format(**places) for word in words], null, 200


def file_cases(folder):
    """Commands that change files or ask about them. Before each run the files are made again."""
    tree, spare = (os.path.join(folder, name) for name in ("tree", "spare"))
    for number in range(66):
        inner = os.path.join(tree, str(number % 6), str(number))
        os.makedirs(inner)
        for index in range(50):
            open(os.path.join(inner, f"{index}.txt"), "w").close()
    names = [os.path.join(folder, "names", str(number)) for number in range(3000)]
    links = [os.path.join(folder, "links", str(number)) for number in range(3000)]
    os.mkdir(os.path.dirname(links[0]))
    for name, link in zip(names, links):
        os.symlink(name, link)

    def empty():
        shutil.rmtree(os.path.dirname(names[0]), ignore_errors=True)
        os.mkdir(os.path.dirname(names[0]))

    def folders():
        empty()
        for name in names:
            os.mkdir(name)

    def files():
        empty()
        for name in names:
            open(name, "w").close()

    def copied():
        shutil.rmtree(spare, ignore_errors=True)
        shutil.copytree(tree, spare)

    def nothing():
        pass

    user, group = str(os.getuid()), str(os.getgid())
    yield "mkdir of 3000 folders", ["mkdir"] + names, empty, 1
    yield "mkdir -m 750 of 3000 folders", ["mkdir", "-m", "750"] + names, empty, 1
    yield "mkdir -p of 3000 paths", ["mkdir", "-p"] + [name + "/a/b" for name in names], empty, 1
    yield "rmdir of 3000 folders", ["rmdir"] + names, folders, 1
    yield "mkfifo of 3000 pipes", ["mkfifo"] + names, empty, 1
    yield "rm of 3000 files", ["rm"] + names, files, 1
    yield "rm -r of 3300 files", ["rm", "-r", spare], copied, 1
    yield "readlink of 3000 links", ["readlink"] + links, files, 1
    yield "readlink -f of 3000 links", ["readlink", "-f"] + links, files, 1
    yield "realpath of 3000 names", ["realpath"] + links, files, 1
    yield "chmod of 3000 files", ["chmod", "640"] + names, files, 1
    yield "chmod -R of 3300 files", ["chmod", "-R", "u+x,g-w", tree], nothing, 1
    yield "chown -R of 3300 files", ["chown", "-R", user, tree], nothing, 1
    yield "chgrp -R of 3300 files", ["chgrp", "-R", group, tree], nothing, 1
    there = os.path.join(folder, "there")

    def apart():
        files()
        shutil.rmtree(there, ignore_errors=True)
        os.mkdir(there)

    yield "mv of 3000 files into a folder", ["mv"] + names + [there], apart, 1
    yield "ln of 3000 files into a folder", ["ln"] + names + [there], apart, 1
    yield "ln -s of 3000 files into a folder", ["ln", "-s"] + names + [there], apart, 1
    yield "touch of 3000 new files", ["touch"] + names, empty, 1
    yield "touch of 3000 files", ["touch"] + names, files, 1
    yield "truncate of 3000 files", ["truncate", "-s", "100"] + names, files, 1
    null = os.open(os.devnull, os.O_WRONLY)
    file, link, pipe = (os.path.join(folder, name) for name in ("file", "link", "pipe"))
    open(file, "w").close()
    os.symlink(file, link)
    for words in (["chmod", "644", file], ["chown", user, file], ["chgrp", group, file], ["readlink", link], ["realpath", link], ["mkdir", "-p", folder],
                  ["rm", "-f", pipe], ["touch", file], ["ln", "-f", file, file + "2"]):
        yield "start: " + words[0], words, null, 200
    yield "start: touch -d", ["touch", "-d", "2 days ago 14:30", file], null, 200
    yield "start: truncate", ["truncate", "-s", "100", file], null, 200
    yield "start: mktemp", ["mktemp", "-u"], null, 200
    for name in ("mkfifo", "mknod", "mv", "rmdir"):
        yield "start: " + name, [name, "--version"], null, 200
    # 50000 times, one in each line of a file.
    times = os.path.join(folder, "times")
    with open(times, "w") as out:
        out.writelines("@%d\n" % (place * 30011) for place in range(50000))
    yield "date -f of 50000 times", ["date", "-f", times], null, 1
    yield "date -f of 50000 times with a format", ["date", "-f", times, "+%Y-%m-%d %H:%M:%S.%N"], null, 1
    yield "start: date", ["date"], null, 200
    yield "start: date -d", ["date", "-d", "2005-06-07 10:11 +0200 3 days ago"], null, 200


def once(programs, words, out, times):
    program = os.path.join(programs, words[0])
    environment = {"LC_ALL": LANGUAGE, "PATH": "/usr/bin", "TERM": "xterm"}
    reader = None
    if isinstance(out, int) and out > 1000000:
        return first_bytes([program] + words[1:], environment, out)
    if out == "fresh":
        # The last word is a folder that must not be there.
        shutil.rmtree(words[-1], ignore_errors=True)
        out = os.open(os.devnull, os.O_WRONLY)
    if callable(out):
        out()
        out = os.open(os.devnull, os.O_WRONLY)
    if out == "pipe":
        reader = subprocess.Popen(["cat"], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL)
        target = reader.stdin.fileno()
    else:
        target = out if isinstance(out, int) else os.open(out, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    actions = [(os.POSIX_SPAWN_DUP2, target, 1)]
    if words[-1].startswith("<"):
        actions.append((os.POSIX_SPAWN_OPEN, 0, words[-1][1:], os.O_RDONLY, 0))
        words = words[:-1]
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


def first_bytes(words, environment, count):
    """The time until so many bytes came from a program that goes on for ever."""
    start = time.perf_counter()
    child = subprocess.Popen(words, env=environment, stdout=subprocess.PIPE)
    null = os.open(os.devnull, os.O_WRONLY)
    while count > 0:
        count -= os.splice(child.stdout.fileno(), null, 1 << 20)
    os.close(null)
    child.stdout.close()
    child.wait()
    return (time.perf_counter() - start) * 1000


def main():
    reader = argparse.ArgumentParser()
    reader.add_argument("sets", nargs="+", metavar="NAME=DIR")
    reader.add_argument("--turns", type=int, default=9)
    reader.add_argument("--core", type=int)
    reader.add_argument("--only", default="", help="only cases with one of these texts, with commas between them")
    reader.add_argument("--language", default="C.UTF-8")
    reader.add_argument("--short", action="store_true", help="only commands that read no large file")
    reader.add_argument("--text", action="store_true", help="only commands that work through text")
    reader.add_argument("--files", action="store_true", help="only commands that change files or ask about them")
    given = reader.parse_args()
    global LANGUAGE
    LANGUAGE = given.language
    if given.core is not None:
        os.sched_setaffinity(0, {given.core})
    sets = [one.split("=", 1) for one in given.sets]
    print("| case | " + " | ".join(name for name, _ in sets) + " |")
    print("| --- |" + " ---: |" * len(sets))
    with tempfile.TemporaryDirectory(dir=os.environ.get("TIME_DIR")) as folder:
        for title, words, out, times in (short_cases if given.short else text_cases if given.text else file_cases if given.files else cases)(folder):
            if not any(one in title for one in given.only.split(",")):
                continue
            if len(sets) > 1 and not any(os.path.exists(os.path.join(place, words[0])) for _, place in sets[1:]):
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
