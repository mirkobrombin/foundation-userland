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


FILES = [
    "echo a >a", "echo b >b", "mkdir d", "mkdir -p e/d", "echo x >d/x", "echo y >e/d/x", "echo a >d/a", "ln -s a l",
    "ln -s l m", "ln -s d k", "ln -s none n", "ln -s d/x o", "ln a h", "ln a d/h", "ln -s ../a d/l", "mkfifo p",
    "ln -s q q", "chmod 755 b", "chmod 400 b", "chmod 000 b", "chmod 500 e", "chmod 6711 a", "chmod 700 d",
    "touch -d 2001-02-03 a", "touch -d 2002-02-03 b", "touch -d 2001-02-03 d d/x", "echo s >a~", "echo t >b.~3~",
    "ln -s ../d d/s", "echo z >'z z'", "touch -hd 2001-02-03 l", "mkdir -m 1777 t", "echo 1 >t/1",
]
NAMES = [
    "a", "b", "d", "e", "l", "m", "k", "n", "o", "h", "p", "q", "t", "d/x", "d/a", "d/h", "d/l", "e/d", "e/x", "./a",
    "d/", "d/.", "k/", "k/x", "a~", "a/", "new", "new/", "new/x", "'z z'", "none/x", "e/d/x", "b/", "l/", "$PWD/a",
]
COPY = [
    "-r", "-r", "-r", "-a", "-p", "-d", "-P", "-L", "-H", "-f", "-n", "-u", "-l", "-s", "-b", "-v", "-v", "-T", "-x",
    "-i", "-t e", "-t d", "--parents", "--remove-destination", "--backup=numbered", "--backup=simple", "--backup=none",
    "--update=none", "--update=all", "--update=none-fail", "--preserve=links", "--preserve=mode", "--preserve=timestamps",
    "--preserve=all", "--no-preserve=mode", "--no-preserve=links", "--no-preserve=all", "--attributes-only",
    "--strip-trailing-slashes", "--copy-contents", "--keep-directory-symlink", "--sparse=always", "--sparse=never",
    "--reflink=never", "--debug", "-S .k",
]


def is_known(one, two):
    """GNU cp removes or renames a file before it notices that it was about to copy it onto itself, or
    that it cannot make a link. Mine refuses first."""
    if b"can make relative symbolic links only" in one[2] and one[:3] == two[:3]:
        return True
    return b"cannot open" in one[2] and b"are the same file" in two[2] and one[0] == two[0]


def line_cp(source):
    """A line that makes files and copies some of them, once or twice."""
    parts = [one for one in FILES if source.random() < 0.55]
    for _ in range(source.choice((1, 1, 2))):
        words = source.sample(COPY, source.randrange(0, 5))
        names = [source.choice(NAMES) for _ in range(source.choice((1, 2, 2, 2, 2, 2, 3, 3, 4)))]
        # Reading or writing a pipe that has no other end would never finish.
        if not {"-r", "-a"} & set(words) or "--copy-contents" in words:
            names = ["b" if one == "p" else one for one in names]
        if names[-1] == "p":
            names[-1] = "new"
        reply = source.choice(("yes", "yes n", ":"))
        parts.append(" ".join([reply, "|", "cp"] + words + names) + "; echo $?")
    return "; ".join(parts)


SHOWN = [
    "echo aa >a", "seq 300 >b", "mkdir d", "mkdir -p e/f; seq 9 >e/f/x", "touch d/x d/.y", "ln -s a l", "ln -s d k",
    "ln -s nothing m", "mkfifo p", "ln -s o o", "touch 'x y'", "touch \"it's\"", "touch $'n\\nl'", "touch $'t\\tb'",
    "touch $'\\x01'", "touch $'\\xff'", "touch \u00e8 \u3042\u3044", "touch .h .a~ a~", "mkdir 'z z' .q", "ln a h",
    "chmod 755 a", "chmod 4755 b", "chmod 1777 d", "chmod 777 e", "chmod 444 d", "truncate -s 5000000 big", "touch A a1 a10 a2",
    "touch x.tar x.tar.gz y.JPG .z.c", "touch B.txt a_b a-b 1 02", "chmod 2750 e", "mkdir w; cd w; seq 40 | xargs touch; cd ..",
    "ln -s /dev/null u", "ln -s ../d d/up", "touch '$v' '#c' '~t' '=e' 'a\"b'", "chmod 000 a", "mkdir 'c:d' $'g\\nh'",
]
SHOW = [
    "-l", "-l", "-l", "-a", "-A", "-R", "-F", "-s", "-1", "-C", "-C", "-x", "-m", "-r", "-t", "-S", "-X", "-v", "-U", "-f", "-g",
    "-o", "-G", "-n", "-h", "--si", "-k", "-p", "-q", "-Q", "-b", "-N", "-d", "-L", "-H", "-B", "-D", "-Z", "--author",
    "--color", "--color", "--color", "--file-type", "--group-directories-first", "--hyperlink", "--zero", "--full-time",
    "--sort=width", "--sort=version", "--sort=none", "--time-style=long-iso", "--time-style=iso", "--time-style=+%d%b",
    "--block-size=1K", "--block-size=M", "--block-size=\\'1", "--block-size=human", "-w 0", "-w 20", "-w 40", "-w 7",
    "-T 0", "-T 4", "-I '*a*'", "--hide='[a-d]*'", "--indicator-style=none", "--show-control-chars",
    "--quoting-style=shell", "--quoting-style=shell-escape", "--quoting-style=shell-escape", "--quoting-style=c-maybe",
    "--quoting-style=locale", "--quoting-style=shell-always", "--dereference-command-line-symlink-to-dir",
]
SHOW_COLORS = [
    "di=1", "ln=target", "ln=36", "or=7", "mi=8", "ex=32", "su=3", "sg=4", "st=5", "ow=6", "tw=9", "*.tar=31", "*a=33",
    "*.JPG=35", "mh=44", "fi=2", "no=1", "rs=0", "ec=E", "lc=<:rc=>", "cl=K", "di=0", "or=0", "pi=40", "cd=41",
]
SHOW_NAMES = [
    "a", "b", "d", "e", "k", "l", "m", "p", "'x y'", "d/x", "e/f", ".", "none", "d/", "k/", "u", "o", "'z z'", "w", "$PWD", "*",
]


def line_ls(source):
    """A line that makes files and shows them."""
    parts = [one for one in SHOWN if source.random() < 0.35]
    # The times of the files must be the same in both runs, and so must be their order.
    parts.append("find . -exec touch -h -d @1000000000.5 {} +; touch -d @1000000000.5 ..")
    for name in "adbpe":
        if source.random() < 0.5:
            parts.append(f"touch -h -c -d @{source.choice((1, 981173106, 981173107, 1100000000, 4000000000))} {name}")
    if source.random() < 0.4:
        parts.append("export TERM=xterm")
    if source.random() < 0.4:
        parts.append(f"export LS_COLORS='{':'.join(source.sample(SHOW_COLORS, source.randrange(1, 7)))}'")
    for _ in range(2):
        words = source.sample(SHOW, source.randrange(0, 6))
        names = [source.choice(SHOW_NAMES) for _ in range(source.choice((0, 0, 0, 1, 1, 2, 3)))]
        parts.append(" ".join(["ls"] + words + names) + "; echo $?")
    return "; ".join(parts)


SEARCHED = [
    b"a", b"b", b"ab", b"ba", b"aa", b"A", b"B", b"AB", b"foo", b"Foo", b"x_1", b"1", b"23", b" ", b" ", b" ", b".", b"-", b"\t",
    "\u00e8".encode(), "\u00c8".encode(), "\u00df".encode(), "\u017f".encode(), b"s", b"S", b"k", "\u212a".encode(),
    "\u3042".encode(), "\u03c3".encode(), "\u03a3".encode(), "\u03c2".encode(), "\u00a0".encode(), b"a line of text",
]
ATOMS = [
    "a", "b", "a", "b", "ab", "ba", "A", "foo", "x", "1", " ", ".", ".", "\u00e8", "\u00c8", "\u03c3", "s", "k", "\u3042",
    "[ab]", "[^a]", "[a-c]", "[[:alpha:]]", "[[:upper:]]", "[^[:space:]]", "[[:digit:]_]", "[\u00e8b]", "[^\u00e8]", "\\w",
    "\\W", "\\s", "\\S", "\\.", "[]a]", "[a-]", "[[=a=]]", "[[.-.]]",
]
SEARCH = [
    "-n", "-n", "-i", "-i", "-v", "-w", "-x", "-c", "-l", "-L", "-o", "-o", "-b", "-h", "-H", "-s", "-q", "-a", "-I", "-z", "-T",
    "-Z", "-U", "-m1", "-m2", "-m0", "-A1", "-A2", "-B1", "-B2", "-C1", "-1", "--color=always", "--color=always", "-r",
    "--no-group-separator", "--group-separator=xx", "--no-ignore-case", "--line-buffered", "-F", "-E", "-E", "-G",
]


def pattern(source, extended, depth=0, repeated=False):
    """A pattern of the plain or the extended syntax."""
    mark = "" if extended else "\\"
    found = []
    for _ in range(source.choice((1, 1, 2, 2, 3, 4))):
        turn = source.random()
        if turn < 0.05 and not repeated:
            # Signs of repetition do not count behind these, except in odd ways. In a group that repeats, GNU
            # finds edges of words where there are none.
            found.append(source.choice(("^", "$", "\\<", "\\>", "\\b", "\\B")))
            continue
        repeats = source.random() < 0.3
        if turn < 0.2 and depth < 2:
            one = mark + "(" + pattern(source, extended, depth + 1, repeated or repeats) + mark + ")"
        else:
            one = source.choice(ATOMS)
        if repeats:
            one += source.choice(("*", "*", mark + "+", mark + "?", mark + "{2" + mark + "}", mark + "{1,2" + mark + "}",
                                  mark + "{0,1" + mark + "}", mark + "{,2" + mark + "}", mark + "{2," + mark + "}"))
        found.append(one)
    line = "".join(found)
    if source.random() < 0.15:
        line += mark + "|" + pattern(source, extended, depth + 1, repeated)
    if depth == 0:
        if source.random() < 0.15:
            line = "^" + line
        if source.random() < 0.15:
            line += "$"
        if source.random() < 0.08 and mark + "(" in line and "{" not in line and mark + "+" not in line:
            # GNU does not ask for the last repetition of these, but for one at a fixed place.
            line += "\\1"
    return line


def searched(source):
    """Lines for a pattern to look at, as printf writes them."""
    made = b""
    for _ in range(source.randrange(0, 9)):
        made += b"".join(source.choice(SEARCHED) for _ in range(source.randrange(0, 6))) + b"\n"
    if made and source.random() < 0.1:
        made = made[:-1]
    if source.random() < 0.06:
        place = source.randrange(len(made) + 1)
        made = made[:place] + source.choice((b"\0", b"\xff", b"\xc3", b"\xed\xa0\x80")) + made[place:]
    return "".join(f"\\{byte:03o}" if byte < 32 or byte > 126 or byte in b"\\'%" else chr(byte) for byte in made)


def line_grep(source):
    """A line that makes files and looks for patterns in them."""
    parts = ["mkdir -p d/e"] + [f"printf '{searched(source)}' >{name}" for name in ("a", "b", "d/c")]
    if source.random() < 0.15:
        parts.append(f"export GREP_COLORS='{source.choice(('ms=1', 'mt=32', 'sl=1:cx=2', 'rv:sl=3:cx=4', 'ne', 'fn=:ln=7:bn=8:se=9'))}'")
    for _ in range(2):
        words = source.sample(SEARCH, source.randrange(0, 5))
        if "-x" in words and "-w" in words:
            # GNU shows the end of the line as a part of the match then.
            words.remove("-w")
        if "-w" in words and ("-o" in words or "--color=always" in words):
            # Behind the first match in a line GNU misses words that need a shorter match.
            words.remove("-w")
        extended = "-E" in words
        for _ in range(source.choice((1, 1, 1, 2, 3))):
            words.append("-e '" + pattern(source, extended) + "'")
        names = source.sample(["a", "b", "d/c", "-", "none", "d"], source.choice((1, 1, 1, 2, 3)))
        parts.append(" ".join(["grep"] + words + names) + " <a; echo $?")
    return "; ".join(parts)
