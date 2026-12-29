"""Made up files and options for compare.py."""

import os
import subprocess

PIECES = [
    b"a", b"word", b" ", b"  ", b"\t", b"\n", b"\n\n", b"\n\n\n", b"\r", b"\r\n", b"\x00", b"\x01", b"\x0b",
    b"\x0c", b"\x1b", b"\x7f", b"\x80", b"\xa0", b"\xff", b"\xc3", b"\xe2\x82", b"\xf0\x9f", b"\xed\xa0\x80",
    "\u00e8".encode(), "\u00a0".encode(), "\u2003".encode(), "\u200b".encode(), "\u20ac".encode(),
    "\u3042".encode(), "\u3000".encode(), "\U0001f600".encode(), "e\u0301".encode(), "\u0085".encode(),
    "\u2060".encode(), "\ufeff".encode(), b"a longer run of plain text, as most files have", b"M-", b"^",
]


def content(source, most=60):
    kind = source.random()
    if kind < 0.05:
        return b""
    if kind < 0.15:
        return source.randbytes(source.randrange(300))
    pieces = source.sample(PIECES, source.randrange(1, 12)) if kind < 0.8 else PIECES
    text = b"".join(source.choice(pieces) for _ in range(source.randrange(most)))
    if kind > 0.97:
        # Longer than what a program reads at once. It holds no broken characters and no wide spaces:
        # GNU wc 9.7 counts a word too many when one of those is cut where it reads the next part.
        text = "".join(one for one in text.decode(errors="ignore") if one < "\x80" or not one.isspace()
                       and one != "\u2060").encode()
        text = text * (300000 // (len(text) + 1) + 1) + text[:7]
    return text


def options(source, letters, many=4):
    return ["-" + "".join(source.choice(letters) for _ in range(source.randrange(1, many)))] \
        if source.random() < 0.85 else []


def show_part(part, one, two):
    if not isinstance(one, bytes):
        one, two = repr(one).encode(), repr(two).encode()
    at = 0
    while at < min(len(one), len(two)) and one[at] == two[at]:
        at += 1
    at = max(0, at - 60)
    print(f"  {part}\n    reference {one[at:at + 200]}\n    subject   {two[at:at + 200]}")


def both(sets, folder, environment, name, words, language, given=None, show=True):
    seen = []
    for programs in sets:
        done = subprocess.run(
            [name] + words, executable=os.path.join(programs, name), cwd=folder,
            env=environment(programs, language), input=given if given is not None else b"",
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60,
        )
        seen.append((done.returncode, done.stdout, done.stderr))
    if seen[0] == seen[1]:
        return True
    if show:
        print(f"DIFFERENT ({language}): {name} {words}")
        for part, one, two in zip(("code", "output", "errors"), *seen):
            if one != two:
                show_part(part, one, two)
        for word in words:
            path = os.path.join(folder, word) if isinstance(word, str) else None
            if path and os.path.isfile(path):
                with open(path, "rb") as file:
                    print(f"  {word}: {file.read(300)}")
        if given:
            print(f"  input: {given[:300]}")
    return False


def put(folder, name, data):
    with open(os.path.join(folder, name), "wb") as file:
        file.write(data)


# More languages can be added by compare.py. The computer must have them.
LANGUAGES = ["C.UTF-8", "C.UTF-8", "C"]


def language(source):
    return source.choice(LANGUAGES)


def over_files(source, sets, folder, environment, name, letters):
    names = []
    for index in range(source.randrange(4)):
        put(folder, f"f{index}", content(source))
        names.append(f"f{index}")
    if source.random() < 0.2:
        names.insert(source.randrange(len(names) + 1), "-")
    return both(sets, folder, environment, name, options(source, letters) + names, language(source), content(source))


def make_cat(source, sets, folder, environment):
    return over_files(source, sets, folder, environment, "cat", "AbeEnstTuv")


def make_wc(source, sets, folder, environment):
    return over_files(source, sets, folder, environment, "wc", "cmlLw")


WORDS = [
    b"a", b"B", b"b", b"ab", b"aB", b"A", b"z", b"-", b"_", b".", b"..", b"~", b"a~", b"a.b", b".a", b"#", b"1", b"2",
    b"10", b"9", b"09", b"010", b"1.5", b"1.50", b"-1", b"-10", b"+2", b"1e2", b"1K", b"2M", b"1.5G", b"-1K", b"0",
    b"-0", b"0.0", b".5", b"-.5", b"1,000", b"inf", b"nan", b"0x1F", b"jan", b"Feb", b"MAR", b"december", b"a1", b"a01",
    b"a10", b"a2", b"a-1.2.tar.gz", b"a-1.10.tar.gz", b"\x00", b"\x01", b"\xff", "\u00e8".encode(), "\u20ac".encode(),
    b"\t", b" ", b"  ", b":", b":", b"same", b"same", b"same",
]


def lines(source):
    some = source.sample(WORDS, source.randrange(2, 14))
    joint = source.choice([b" ", b"", b":", b"  ", b"\t"])
    made = [joint.join(source.choice(some) for _ in range(source.randrange(5))) for _ in range(source.randrange(40))]
    end = source.choice([b"\n", b"\n", b"\n", b""])
    return b"\n".join(made) + end if made else b""


def key(source):
    place = lambda least: str(source.randrange(least, 4)) + (
        "." + str(source.randrange(least, 4)) if source.random() < 0.3 else "")
    letters = lambda: source.choice(["", "", "", "n", "r", "b", "f", "d", "i", "g", "h", "M", "V", "nr", "bf", "Vr"])
    text = place(1) + letters()
    if source.random() < 0.6:
        text += "," + str(source.randrange(1, 4)) + ("." + str(source.randrange(4)) if source.random() < 0.3 else "")
        text += letters()
    return "-k" + text


def make_sort(source, sets, folder, environment):
    names = []
    for index in range(source.randrange(1, 4)):
        put(folder, f"f{index}", lines(source))
        names.append(f"f{index}")
    words = []
    for _ in range(source.randrange(3)):
        words.append(source.choice(["-r", "-s", "-u", "-f", "-n", "-g", "-h", "-M", "-V", "-d", "-i", "-b", "-c", "-m", "-z"]))
    if source.random() < 0.3:
        words.append("-t" + source.choice([":", " ", "a", "."]))
    for _ in range(source.choice([0, 0, 1, 1, 2, 3])):
        words.append(key(source))
    if "-c" in words:
        names = names[:1]
    return both(sets, folder, environment, "sort", words + names, language(source), b"")
