"""Made up files and options for compare.py."""

import os
import re
import shlex
import subprocess

import group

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
        done = group.run(
            [name] + words, executable=os.path.join(programs, name), cwd=folder,
            env=environment(programs, language), given=given if given is not None else b"",
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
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
    # GNU mv moves a file first and says then that --backup and -n do not go together.
    if b"cannot combine --backup with" in one[2] and b"cannot combine --backup with" in two[2]:
        return True
    # GNU mv tells something else each time when the target is a link that leads nowhere, with a slash behind it.
    if b"cannot move" in two[2] and b"/': Not a directory" in two[2] and one[:2] == two[:2]:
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


def quoted(word):
    return "'" + word.replace("'", "'\\''") + "'"


def several(source, name, make, many=4):
    """Several calls of one command. The shell has some of them itself, which are turned off."""
    off = f"enable -n {name}; " if name in ("echo", "printf", "pwd", "test", "[") else ""
    return off + "; ".join(f"{name} {make(source)}; echo \" $?\"" for _ in range(many)).replace("echo \" $?\"", "env echo \" $?\"")


NUMBERS = ["0", "1", "-1", "+1", "2", "7", "10", "42", "-42", "007", "0x1f", "-0x10", "0b101", "1.5", "-1.5", ".5", "5.", "1e3", "1e-3",
           "2.5e2", "9223372036854775807", "9223372036854775808", "-9223372036854775808", "-9223372036854775809",
           "18446744073709551615", "18446744073709551616", "99999999999999999999999", "0x1p3", "0x.8", "inf", "-inf", "nan",
           "", " 3", "3 ", "x", "3x", "'a", "\"b", "'\u00e9", "'ab", "'", "1e400", "1e-400", "0.1", "0.3", "123456.789", "2.5", "3.5",
           "1e15", "1e16", "1e17", "1e21", "123456789012345678", "0.000012345", "1,5", "--", "-", "4.9e-324", "0x1.fffffffffffffp1023"]
TEXTS = ["a", "ab c", "", "\u00e9", "it's", "a\\tb", "\\101", "\\0101", "\\x41", "\\cx", "$x", "~", "#a", "a\nb", "-n", "%", "\\\\", "\\u00e9",
         "\\e[1m", "*", "=", "a=b", "\\q", "\\8", "\\400", "\t"]


def made_format(source):
    text = ""
    for _ in range(source.randrange(1, 5)):
        turn = source.random()
        if turn < 0.25:
            text += source.choice(TEXTS + ["%%", " ", ":", "\\n"])
            continue
        text += "%"
        if source.random() < 0.05:
            text += source.choice(("1$", "2$", "3$", "0$", "12$"))
        kind = source.choice("ddiouxXfFeEgGaAcsbqs")
        if source.random() < 0.03:
            kind = source.choice("zkn%$ ")
        if kind not in "bq" or source.random() < 0.05:
            text += "".join(source.choice("-+ #0'") for _ in range(source.choice((0, 0, 1, 1, 2, 3))))
            text += source.choice(("", "", "", "1", "5", "12", "30", "*", "*2$" if source.random() < 0.1 else ""))
            text += source.choice(("", "", "", ".", ".0", ".1", ".3", ".10", ".25", ".*"))
            text += source.choice(("", "", "", "", "", "l", "ll", "h", "hh", "j", "L", "z", "t"))
        text += kind
    return text + source.choice(("", "|", "\\n", "\\n"))


def printf_words(source):
    words = [made_format(source)]
    for _ in range(source.randrange(0, 6)):
        words.append(source.choice(NUMBERS) if source.random() < 0.7 else source.choice(TEXTS))
    return " ".join(quoted(word) for word in words)


def line_printf(source):
    return several(source, "printf", printf_words)


def line_echo(source):
    def make(source):
        words = [source.choice(("-e", "-n", "-E", "-ne", "-nE", "-ex", "--")) for _ in range(source.randrange(3))]
        words += ["".join(source.choice(TEXTS) for _ in range(source.randrange(3))) for _ in range(source.randrange(4))]
        return " ".join(quoted(word) for word in words)
    return ("export POSIXLY_CORRECT=1; " if source.random() < 0.1 else "") + several(source, "echo", make)


def decimal(source, small=False):
    turn = source.random()
    if turn < 0.55:
        return str(source.randrange(-20, 30) if small else source.randrange(-200, 200))
    if turn < 0.85:
        return f"{source.uniform(-20, 20):.{source.randrange(4)}f}"
    if turn < 0.9:
        return source.choice(("1e1", "1e-1", "1.5e1", "0x1f", "+3", "007", " 4", ".5", "-.25", "2.", "1E0", "0x.8", "-0", "00", "1.50"))
    if turn < 0.95:
        return str(source.randrange(10 ** source.randrange(1, 25)))
    return source.choice(("x", "", "nan", "1x", "0", "0.0"))


def line_seq(source):
    def make(source):
        words = []
        if source.random() < 0.25:
            words.append("-w")
        if source.random() < 0.2:
            words += ["-s", source.choice((",", "", ", ", "\\n", "\n", "\u00e9"))]
        if source.random() < 0.2:
            words += ["-f", source.choice(("%g", "%.2f", "%05.1f", "%e", "%a", "x%gy%%", "%-8.3g|", "%+f", "%'.1f", "%.0f", "%#g", "%d", "%", "x",
                                           "% g", "%Lg", "%10G", "%g%g"))]
        count = source.choice((1, 2, 2, 3, 3, 3))
        numbers = [decimal(source) for _ in range(count)]
        if count == 3:
            numbers[1] = decimal(source, True)
        return " ".join(quoted(word) for word in words + numbers) + " 2>&1 | head -40 | head -c 100000"
    return several(source, "seq", make)


def line_factor(source):
    def number(source):
        turn = source.random()
        if turn < 0.3:
            return source.randrange(1000)
        if turn < 0.6:
            return source.randrange(1 << source.randrange(1, 65))
        if turn < 0.75:
            found = 1
            while source.random() < 0.8 and found < 1 << 90:
                found *= source.choice((2, 3, 5, 7, 11, 2039, 2053, 65537, 1000003, 4294967291, 4294967311))
            return found
        if turn < 0.9:
            return source.choice((4294967291, 1000003, 65537, 998244353)) * source.choice((4294967291, 1000033, 2147483647)) + \
                source.choice((0, 0, 0, 1, 2))
        return source.choice(("x", "", "-3", "+7", " 8", "1.0", "0x3", "0009"))

    def make(source):
        words = ["-h"] if source.random() < 0.2 else []
        return " ".join(quoted(str(word)) for word in words + [number(source) for _ in range(source.randrange(1, 9))])
    many = " ".join(str(source.randrange(1 << source.randrange(1, 50))) for _ in range(source.choice((3, 30))))
    return several(source, "factor", make, 3) + f"; echo '{many}' | factor"


EXPRESSION = ["1", "2", "-3", "0", "", "a", "abc", "00", "-0", "10", "99999999999999999999", "-99999999999999999999", "\u00e9a", "1x", "+", "-", "*",
              "/", "%", "+", "-", "*", "|", "&", "<", "<=", "=", "==", "!=", ">=", ">", ":", "(", ")", "match", "substr", "index", "length",
              "a\\(b\\)c", ".*", "a", "[0-9]*", "\\(.\\)", "^a", "b$"]


def line_expr(source):
    def value(source, depth=0):
        turn = source.random()
        if depth > 2 or turn < 0.45:
            return [source.choice(EXPRESSION[:14])]
        if turn < 0.8:
            return value(source, depth + 1) + [source.choice(EXPRESSION[14:31])] + value(source, depth + 1)
        if turn < 0.9:
            return ["("] + value(source, depth + 1) + [")"]
        return source.choice((["length"], ["index", "abc"], ["substr", "abcdef", "2"], ["match", "abc"], ["+"])) + value(source, depth + 1)

    def make(source):
        words = value(source) if source.random() < 0.8 else [source.choice(EXPRESSION) for _ in range(source.randrange(6))]
        return " ".join(quoted(word) for word in words)
    return several(source, "expr", make, 6)


TESTED = ["a", "", "1", "2", "-1", " 1", "x", "f", "d", "l", "none", "(", ")", "!", "-a", "-o", "=", "==", "!=", "<", ">", "-eq", "-ne", "-lt", "-ge",
          "-nt", "-ot", "-ef", "-f", "-d", "-e", "-s", "-r", "-x", "-L", "-h", "-z", "-n", "-t", "-l", "-G", "-O", "-S", "-b"]


def tested(source):
    turn = source.random()
    if turn < 0.5:
        words = [source.choice(TESTED) for _ in range(source.randrange(6))]
    else:
        words = []
        for _ in range(source.randrange(1, 4)):
            if words:
                words.append(source.choice(("-a", "-o")))
            if source.random() < 0.2:
                words.append("!")
            words += source.choice((
                [source.choice(TESTED[:11])], [source.choice(TESTED[28:]), source.choice(TESTED[:11])],
                [source.choice(TESTED[:11]), source.choice(TESTED[16:28]), source.choice(TESTED[:11])],
                ["(", source.choice(TESTED[:11]), ")"],
            ))
    return " ".join(quoted(word) for word in words)


def line_test(source):
    return "echo x >f; mkdir d; ln -s f l; touch -d @1000000000 x f; " + several(source, "test", tested, 8)


def line_bracket(source):
    return "echo x >f; mkdir d; ln -s f l; touch -d @1000000000 f; " + several(source, "[", lambda one: tested(one) + source.choice((" ]", " ]", " ]", "")), 6)


PATHS = ["a", "b.c", "/", "//", "a/", "/a", "a//b", "//a", ".", "..", "", "a/b.c", ".c", "a b", "/a/b/", "///", "c.c.c"]


def line_basename(source):
    def make(source):
        words = source.sample(["-a", "-z", "-s", "--multiple", "--suffix=.c"], source.choice((0, 0, 1, 2)))
        words = [one for word in words for one in ([word, source.choice((".c", "c", "", "b.c"))] if word == "-s" else [word])]
        return " ".join(quoted(word) for word in words + [source.choice(PATHS) for _ in range(source.randrange(4))]) + " | od -c"
    return several(source, "basename", make, 6)


def line_dirname(source):
    def make(source):
        words = ["-z"] if source.random() < 0.2 else []
        return " ".join(quoted(word) for word in words + [source.choice(PATHS) for _ in range(source.randrange(4))]) + " | od -c"
    return several(source, "dirname", make, 6)


def line_env(source):
    def make(source):
        pieces = ["a", " ", "  ", "\\_", "\\t", "\\n", "\"", "'", "${V}", "${NO}", "\\$", "\\\\", "#", "\\#", "\\c", "b=1", "\\\"", "$", "\\q", "\u00e9", "-i ",
                  "x", "y"]
        text = "".join(source.choice(pieces) for _ in range(source.randrange(1, 9)))
        return quoted("-Sprintf [%s] " + text) + source.choice(("", " z", " 'c d'"))
    return "export V='v w'; " + several(source, "env", make, 5)


TEXT = [b"a", b"b", b"ab", b"B", b"word", b" ", b" ", b"  ", b"\t", b",", b":", b"1", b"12", b"-3", b"\\", b"\\n", b".", b"\r", b"\x0b", b"\x08",
        b"\x0c", "\u00e8".encode(), "\u20ac".encode(), "\u3042".encode(), "e\u0301".encode(), "\u2003".encode(), b"longer words here",
        b"\\:", b"\\:\\:", b"\\:\\:\\:"]
BROKEN = [b"\xff", b"\xc3", b"\0", b"\xed\xa0\x80", b"\x80"]


def text(source, joint=None, order=False, large=True):
    """Lines of words. They repeat often, since many commands look at lines that are equal."""
    if source.random() < 0.05:
        return b""
    pieces = source.sample(TEXT, source.randrange(1, 9)) + (source.sample(BROKEN, 1) if source.random() < 0.15 else [])
    made = []
    for _ in range(source.choice((1, 3, 9, 25))):
        if made and source.random() < 0.3:
            made.append(source.choice(made[-2:]))
            continue
        some = [source.choice(pieces) for _ in range(source.randrange(6))]
        made.append((source.choice((b"", b" ", b"\t")) if joint is None else joint).join(some))
    if order:
        made.sort()
    whole = b"\n".join(made) + (b"\n" if source.random() < 0.85 else b"")
    if large and source.random() < 0.04 and len(whole) > 2:
        # More than what a program reads at once.
        whole = whole * (300000 // len(whole) + 1)
    return whole


def maybe(source, chance, *words):
    """Some words, or none at all. A word that is a list stands for one of its parts."""
    if source.random() >= chance:
        return []
    return [str(source.choice(word)) if isinstance(word, (list, tuple, range)) else word for word in words]


def on_text(source, sets, folder, environment, name, words, least=0, most=3, order=False, joint=None, large=True, code=None):
    names = []
    for index in range(source.randrange(least, most + 1)):
        put(folder, f"f{index}", text(source, joint, order, large))
        names.append(f"f{index}")
    if names and least < 2 and source.random() < 0.1:
        names[source.randrange(len(names))] = "-"
    if names and source.random() < 0.03:
        names[source.randrange(len(names))] = "none"
    return both(sets, folder, environment, name, words + names, code or language(source), text(source, joint, order, large))


COUNTS = ("0", "1", "2", "3", "7", "20", "100", "1K", "1b", "+2", "+0", "-1", "-2", "-9", "-1K", "70000", "x", "")


def make_head(source, sets, folder, environment):
    words = maybe(source, 0.8, ["-n", "-c", "-n", "-c", "--lines", "--bytes"], COUNTS) + maybe(source, 0.2, ["-q", "-v", "-z", "-qv"])
    return on_text(source, sets, folder, environment, "head", words)


def make_tail(source, sets, folder, environment):
    words = maybe(source, 0.8, ["-n", "-c", "-n", "-c", "--lines", "--bytes"], COUNTS) + maybe(source, 0.2, ["-q", "-v", "-z", "-qv"])
    return on_text(source, sets, folder, environment, "tail", words)


def make_tac(source, sets, folder, environment):
    words = maybe(source, 0.3, "-b")
    if source.random() < 0.3:
        # Patterns that can match in more than one way are in the written cases. GNU has no memory left for long texts.
        words += maybe(source, 1, "-r", "-s", ["a", "[ab]", "[0-9]", "\\.", "b\\|,", " \\+", "ab*", "a\\?b", "\n", "[^a-z]"])
    else:
        words += maybe(source, 0.4, "-s", ["a", "ab", " ", "  ", "\t", ":", "aa", "", "\u00e8"])
    return on_text(source, sets, folder, environment, "tac", words, large="-r" not in words and ("-s" not in words or words[-1] in ("a", ":", "\t")))


PLACES = ("1", "2", "3", "1-", "2-", "-2", "-1", "2-3", "1,3", "3,1", "1-2,2-4", "5-,2", "4-9", "1 3", "0", "3-1", "", "-", "x", "1,,2", "2-2",
          "99999999999", "1-99999999999999999999")


def make_cut(source, sets, folder, environment):
    kind = source.choice(("-b", "-c", "-f", "-f", "-f"))
    words = [kind, source.choice(PLACES)]
    if kind == "-f" or source.random() < 0.05:
        words += maybe(source, 0.7, "-d", [" ", ",", ":", "a", "", "\n", "ab", "\u00e8"]) + maybe(source, 0.3, "-s")
    words += maybe(source, 0.2, "--complement") + maybe(source, 0.15, "-z") + maybe(source, 0.1, "-n")
    words += maybe(source, 0.25, ["--output-delimiter=", "--output-delimiter=::", "--output-delimiter=\u20ac"])
    return on_text(source, sets, folder, environment, "cut", words)


def make_paste(source, sets, folder, environment):
    words = maybe(source, 0.4, "-s") + maybe(source, 0.15, "-z")
    words += maybe(source, 0.6, "-d", [",", ",;", "\\n", "\\0", "a\\0b", "\\t\\\\", "", "\\", "\u00e8:", ":\\n-", "\\r\\v"])
    return on_text(source, sets, folder, environment, "paste", words, 0, 4)


SIGNS = ("a", "ab", "abc", "a-z", "A-Z", "0-9", "[:lower:]", "[:upper:]", "[:alpha:]", "[:digit:]", "[:space:]", "[:punct:]", "[:alnum:]", "[:blank:]",
         "[:cntrl:]", "[:print:]", "[:graph:]", "[:xdigit:]", "\\n", "\\t ", "\\\\", "\\012", "\\303", "[=a=]", "[x*]", "[x*3]", "[y*010]b", "-a", "a-", "z-a",
         "b-a", "[a-c]", "\u00e8", " ", "", "a-c,", "\\0-\\377", "[:bad:]", "[=ab=]", "a\\", "\\8", "[x*]y", "[:lower:]1", "xy[:upper:]")


def make_tr(source, sets, folder, environment):
    words = maybe(source, 0.6, ["-d", "-s", "-c", "-C", "-t", "-ds", "-cd", "-cs", "-ct", "-cds", "-dt"])
    words += [source.choice(SIGNS) for _ in range(source.choice((1, 2, 2, 2)))]
    return on_text(source, sets, folder, environment, "tr", words, 0, 0)


def make_uniq(source, sets, folder, environment):
    words = maybe(source, 0.5, ["-c", "-d", "-u", "-D", "-cd", "-du", "-cu"]) + maybe(source, 0.3, "-i") + maybe(source, 0.1, "-z")
    words += maybe(source, 0.2, "-f", ["1", "2", "0"]) + maybe(source, 0.2, "-s", ["1", "2", "9"]) + maybe(source, 0.2, "-w", ["1", "2", "3", "0"])
    words += maybe(source, 0.1, ["--group", "--group=both", "--group=prepend", "--group=append", "--all-repeated=separate", "--all-repeated=prepend"])
    # In UTF-8 GNU looks behind the end of a line when -w asks for more than there is.
    return on_text(source, sets, folder, environment, "uniq", words, 0, 1, code="C" if "-w" in words else None)


def make_comm(source, sets, folder, environment):
    words = maybe(source, 0.6, ["-1", "-2", "-3", "-12", "-13", "-23", "-123"]) + maybe(source, 0.3, "--total") + maybe(source, 0.1, "-z")
    words += maybe(source, 0.2, ["--check-order", "--nocheck-order"]) + maybe(source, 0.2, ["--output-delimiter=,", "--output-delimiter=::"])
    return on_text(source, sets, folder, environment, "comm", words, 2, 2, source.random() < 0.7)


STYLES = ("a", "t", "n", "pa", "p^a", "p[0-9]", "p", "x")


def make_nl(source, sets, folder, environment):
    words = maybe(source, 0.4, "-b", STYLES) + maybe(source, 0.2, "-h", STYLES) + maybe(source, 0.2, "-f", STYLES) + maybe(source, 0.15, "-p")
    words += maybe(source, 0.2, "-i", ["2", "0", "-1", "x"]) + maybe(source, 0.2, "-v", ["5", "-3", "0", "x"]) + maybe(source, 0.2, "-l", ["1", "2", "3"])
    words += maybe(source, 0.2, "-w", ["1", "3", "9", "0"]) + maybe(source, 0.2, "-n", ["ln", "rn", "rz", "x"])
    words += maybe(source, 0.15, "-s", ["", ":", "  "]) + maybe(source, 0.15, "-d", ["x", "ab", "", "\\"])
    return on_text(source, sets, folder, environment, "nl", words)


def make_fold(source, sets, folder, environment):
    words = maybe(source, 0.8, "-w", ["1", "2", "3", "8", "9", "20", "0", "x"]) + maybe(source, 0.4, "-s") + maybe(source, 0.3, ["-b", "-c"])
    return on_text(source, sets, folder, environment, "fold", words)


STOPS = ("1", "2", "3", "4", "8", "2,5", "1,2,9", "3 6", "2,/3", "4,+5", "/4", "5,2", "0", "x", "")


def make_expand(source, sets, folder, environment):
    words = maybe(source, 0.6, "-t", STOPS) + maybe(source, 0.3, "-i")
    return on_text(source, sets, folder, environment, "expand", words)


def make_unexpand(source, sets, folder, environment):
    words = maybe(source, 0.6, "-t", STOPS) + maybe(source, 0.4, ["-a", "--first-only"])
    return on_text(source, sets, folder, environment, "unexpand", words, joint=source.choice((None, b"  ", b"   ")))


def make_join(source, sets, folder, environment):
    words = maybe(source, 0.2, ["-a1", "-a2", "-v1", "-v2"]) + maybe(source, 0.1, "-a2") + maybe(source, 0.15, "-i") + maybe(source, 0.1, "-z")
    words += maybe(source, 0.3, ["-t,", "-t:", "-t ", "-t", "-ta"]) + maybe(source, 0.2, ["-1", "-2", "-j"], ["1", "2", "3", "0"])
    words += maybe(source, 0.2, "-o", ["0", "1.1,2.1", "0,1.2,2.2", "auto", "1.0", "x"]) + maybe(source, 0.2, "-e", ["", "none"])
    words += maybe(source, 0.2, ["--header", "--check-order", "--nocheck-order"])
    if words and words[-1] == "-t":
        words[-1] = "-t\t"
    return on_text(source, sets, folder, environment, "join", words, 2, 2, source.random() < 0.8)


def coded(source, sets, folder, environment, name, kinds):
    words = maybe(source, 1, kinds) if kinds else []
    data = source.randbytes(source.choice((0, 1, 2, 3, 4, 5, 8, 57, 200)))
    if source.random() < 0.5:
        words += ["-d"] + maybe(source, 0.3, "-i")
        done = group.run([os.path.join(sets[0], name)] + words[:1 if kinds else 0], given=data, stdout=subprocess.PIPE)
        data = bytearray(done.stdout)
        for _ in range(source.choice((0, 0, 0, 1, 2))):
            if data:
                data[source.randrange(len(data))] = source.choice(b"=A z-_+/\n\x80*")
        if source.random() < 0.2:
            del data[source.randrange(len(data) + 1):]
    else:
        words += maybe(source, 0.4, "-w", ["0", "1", "5", "76", "80", "x"])
    return both(sets, folder, environment, name, words, language(source), bytes(data))


def make_base64(source, sets, folder, environment):
    return coded(source, sets, folder, environment, "base64", [])


def make_base32(source, sets, folder, environment):
    return coded(source, sets, folder, environment, "base32", [])


def make_basenc(source, sets, folder, environment):
    kinds = ["--base64", "--base64url", "--base32", "--base32hex", "--base16", "--base2msbf", "--base2lsbf", "--z85"]
    return coded(source, sets, folder, environment, "basenc", kinds)


def make_tsort(source, sets, folder, environment):
    names = source.sample("a b c d e f g h i j k l m".split(), source.randrange(2, 13))
    # Which word of several loops comes first is not the same, see docs/differences.md.
    pairs = [tuple(sorted(source.choices(names, k=2), key=names.index)) for _ in range(source.randrange(20))]
    data = source.choice((" ", "\n")).join(word for pair in pairs for word in pair) + source.choice(("", "\n", "\n", " odd\n"))
    return both(sets, folder, environment, "tsort", [], language(source), data.encode())


def shown_bytes(source):
    import struct
    parts = []
    for _ in range(source.randrange(1, 9)):
        kind = source.random()
        if kind < 0.25:
            parts.append(source.randbytes(source.randrange(60)))
        elif kind < 0.45:
            parts.append(bytes([source.choice((0, 0, 65, 255))]) * source.randrange(100))
        elif kind < 0.6:
            parts.append(source.choice((b"abc", b"text\0", b"0123456789abcdef", b"\n\t\r\a\b\f\v ")) * source.randrange(12))
        elif kind < 0.8:
            values = [round(source.uniform(-1000, 1000), source.randrange(9)) * 10.0 ** source.randrange(-30, 30) for _ in range(8)]
            parts.append(struct.pack("<8" + source.choice("fd" if max(map(abs, values)) < 3e38 or float("inf") in values else "d"), *values))
        else:
            values = [source.choice((1, 3, 5, 0.1, -0.0, float("inf"), 1 << 20)) * 2.0 ** source.randrange(-120, 100) for _ in range(8)]
            parts.append(struct.pack("<8" + source.choice("fd" if max(map(abs, values)) < 3e38 or float("inf") in values else "d"), *values))
    whole = b"".join(parts)
    if source.random() < 0.04:
        whole = (whole + b"x") * (200000 // (len(whole) + 1))
    return whole[:source.randrange(len(whole) + 1)] if source.random() < 0.5 else whole


def make_od(source, sets, folder, environment):
    sizes = ("", "1", "2", "4", "8", "C", "S", "I", "L")
    kinds = ["a", "c"] + [letter + size for letter in "doux" for size in sizes] + ["f" + size for size in ("", "2", "4", "8", "H", "B", "F", "D", "L", "16")]
    words = []
    if source.random() < 0.15:
        words += maybe(source, 1, ["-S3", "-S1", "-S", "-S5"])
    elif source.random() < 0.3:
        words += ["-" + "".join(source.sample("abcdefhiloxsBDFHILOX", source.randrange(1, 4)))]
    else:
        for _ in range(source.randrange(4)):
            words += ["-t", "".join(source.choice(kinds) + source.choice(("", "", "", "z")) for _ in range(source.randrange(1, 3)))]
    words += maybe(source, 0.3, "-A", ["d", "o", "x", "n"]) + maybe(source, 0.2, "-v") + maybe(source, 0.2, "--endian=big")
    words += maybe(source, 0.3, ["-w1", "-w4", "-w8", "-w", "-w32", "-w48", "-w12", "-w5"])
    # With -S and -N GNU shows a text that the limit cuts, at a wrong place.
    words += maybe(source, 0.2, ["-j"] if "-S" in "".join(words) else ["-j", "-N"], ["0", "1", "7", "16", "33", "0x10", "010", "1000", "1b"])
    names = []
    for number in range(source.randrange(3)):
        put(folder, f"f{number}", shown_bytes(source))
        names.append(f"f{number}")
    return both(sets, folder, environment, "od", words + names, language(source), shown_bytes(source))


def make_shuf(source, sets, folder, environment):
    put(folder, "dice", source.randbytes(source.choice((5, 4000, 4000, 4000))))
    words = ["--random-source=dice"] + maybe(source, 0.4, "-n", ["0", "1", "3", "50"]) + maybe(source, 0.1, "-z")
    if "-n" in words:
        words += maybe(source, 0.3, "-r")
    kind = source.random()
    if kind < 0.3:
        words += ["-i", source.choice(("1-10", "0-0", "5-300", "1-100000", "3-2", "7-1"))]
        if "-n" not in words:
            words += ["-n", "20"]
        return both(sets, folder, environment, "shuf", words, language(source))
    if kind < 0.5:
        return both(sets, folder, environment, "shuf", words + ["-e"] + source.sample("a b c d e f".split(), source.randrange(7)), language(source))
    return on_text(source, sets, folder, environment, "shuf", words, 0, 1)


def summed(source, sets, folder, environment, name, words):
    for index in range(3):
        put(folder, f"f{index}", text(source))
    if name != "sum" and source.random() < 0.4:
        done = group.run([name] + words + ["f0", "f1", "f2"], executable=os.path.join(sets[0], name), cwd=folder, stdout=subprocess.PIPE)
        data = bytearray(done.stdout)
        for _ in range(source.choice((0, 0, 1, 2))):
            if data:
                data[source.randrange(len(data))] = source.choice(b"0a \n*)\\")
        words = ["-c"] + maybe(source, 0.4, ["--quiet", "--status", "--strict", "-w", "--ignore-missing"])
        return both(sets, folder, environment, name, words, language(source), bytes(data))
    names = source.sample(["f0", "f1", "f2", "-", "none", "."], source.randrange(5))
    return both(sets, folder, environment, name, words + names, language(source), text(source))


def make_sum(source, sets, folder, environment):
    return summed(source, sets, folder, environment, "sum", maybe(source, 0.6, ["-r", "-s"]))


def make_md5sum(source, sets, folder, environment):
    return summed(source, sets, folder, environment, "md5sum", maybe(source, 0.4, ["-b", "-t", "--tag", "-z"]))


def make_b2sum(source, sets, folder, environment):
    words = maybe(source, 0.3, "-l", ["8", "128", "256", "512", "0"]) + maybe(source, 0.4, ["-b", "--tag", "-z"])
    return summed(source, sets, folder, environment, "b2sum", words)


def line_tee(source):
    data = "".join(source.choice(("a", "b\\n", " ", "\\0", "\\303\\250")) for _ in range(source.randrange(9)))
    words = source.sample(["-a", "-p", "x", "y", "d", "none/x", "-", "--output-error=warn", "--output-error=exit"], source.randrange(5))
    return f"mkdir d; echo old >x; printf '{data}' | tee " + " ".join(words) + "; echo $?"


def line_split(source):
    data = "".join(source.choice(("a", "bcd", "\\n", "\\n", " ", "efghijk")) for _ in range(source.randrange(60)))
    size = str(source.choice((1, 2, 3, 5, 7, 10, 40)))
    way = source.choice((["-l", size], ["-b", size], ["-C", size], ["-n", size], ["-n", "l/" + size], ["-n", "r/" + size],
                         ["-n", "l/2/" + size], ["-n", "r/1/" + size], ["-n", "1/" + size], ["-" + size]))
    if way[1:] == ["l/" + size] and len(data.replace("\\n", "n")) < int(size):
        # With fewer bytes than parts GNU makes files until it has no more names.
        way = ["-l", size]
    words = way + maybe(source, 0.2, "-a", ["1", "2", "3"]) + maybe(source, 0.3, ["-d", "-x", "--numeric-suffixes=3", "--hex-suffixes=5"])
    words += maybe(source, 0.2, "-e") + maybe(source, 0.1, "--additional-suffix=.t") + maybe(source, 0.2, "--verbose") + maybe(source, 0.1, "-t", ["a", "' '"])
    if source.random() < 0.5:
        return f"printf '{data}' >f; split " + " ".join(words) + " f" + source.choice(("", " p.")) + "; echo $?"
    return f"printf '{data}' | split " + " ".join(words) + "; echo $?"


def line_csplit(source):
    lines = source.randrange(0, 25)
    words = []
    last = 0
    for _ in range(source.randrange(1, 5)):
        if source.random() < 0.5:
            last += source.randrange(0, 8)
            words.append(str(last))
        else:
            mark = source.choice("//%")
            words.append(quoted(mark + source.choice(("5", ".", "1$", "2", "^1", "x", "[37]", "9$")) + mark + source.choice(("", "", "", "+1", "-1", "+3", "-4", "1"))))
        words += maybe(source, 0.4, ["'{1}'", "'{2}'", "'{*}'", "'{7}'"])
    options = maybe(source, 0.2, "-k") + maybe(source, 0.2, "-z") + maybe(source, 0.2, "--suppress-matched") + maybe(source, 0.1, "-s")
    options += maybe(source, 0.1, "-n", range(4)) + maybe(source, 0.1, "-b", ["%x", "%03d", "%#o", "'%-4d|'", "%.3X", "a%ub"]) + maybe(source, 0.1, "-f", "part")
    end = source.choice(("", "", "", " | head -c -1"))
    return f"seq {lines}{end} >f; csplit {' '.join(options)} f {' '.join(words)}; echo $?"


def paper(source):
    """Text with tabs, blanks, form feeds and bytes that cannot be printed, as printf writes it."""
    pieces = []
    for _ in range(source.randrange(0, 26)):
        word = "".join(source.choice(("a", "bc", "def", "word", "7", " ", "  ", "\\t", "\\t", "x", "ghijkl")) for _ in range(source.randrange(0, 7)))
        if source.random() < 0.12:
            word += source.choice(("\\b", "\\r", "\\001", "\\177", "\\303\\250", "\\b\\b\\b", "\\033[1m")) + source.choice(("", "z", " y"))
        pieces.append(word + source.choice(("\\n",) * 12 + ("\\f", "\\n\\f", "\\f\\n", "\\f\\f")))
    if source.random() < 0.15:
        pieces.append("end")
    return "".join(pieces)


def line_pr(source):
    words = maybe(source, 0.4, "-t") + maybe(source, 0.1, "-T") + maybe(source, 0.6, "-l", [1, 2, 3, 5, 10, 11, 12, 13, 15, 20, 30])
    merge = source.random() < 0.25
    if merge:
        words += ["-m"]
    else:
        words += maybe(source, 0.6, source.choice(("-1", "-2", "-2", "-2", "-3", "-3", "-4", "-7", "--columns=2"))) + maybe(source, 0.3, "-a")
    words += maybe(source, 0.15, "-d") + maybe(source, 0.15, "-F") + maybe(source, 0.05, "-r")
    for option in ("-e", "-i"):
        words += maybe(source, 0.12, option + source.choice(("", "", "4", "x", ":3", "1", "a6")))
    words += maybe(source, 0.25, "-n" + source.choice(("", "", "3", ":", ":2", " 4", "1", "x9", "8"))) + maybe(source, 0.1, "-N", [1, 5, 98, -3, 99999])
    words += maybe(source, 0.2, "-w", [12, 20, 30, 50, 9, 100]) + maybe(source, 0.2, "-W", [10, 20, 33, 50, 9, 90]) + maybe(source, 0.2, "-o", [1, 3, 7, 8, 9, 20])
    words += maybe(source, 0.15, "-s" + source.choice(("", "", ":", "' '", "'  '", "ab", "$'\\t'"))) + maybe(source, 0.12, "-S" + source.choice(("", ":", "' '", "' | '", "$'\\t'", "$'a\\tb'")))
    words += maybe(source, 0.1, "-J") + maybe(source, 0.08, "-c") + maybe(source, 0.08, "-v")
    words += maybe(source, 0.15, source.choice(("+1", "+2", "+1:2", "+2:2", "+2:3", "+3", "--pages=2", "+4:9", "+0", "+2:1", "+x")))
    words += maybe(source, 0.15, "-h", ["title", "''", "\"it's\"", "èè"]) + ["-D"] + [source.choice(("x", "'%Y %b'", "%s", "''", "%N", "'a longer date'"))]
    files = [source.choice(("f", "f", "g", "g", "e")) for _ in range(source.choice((1, 1, 1, 2)) if not merge else source.choice((1, 2, 2, 3)))]
    if source.random() < 0.1:
        files.append(source.choice(("-", "none", ".")))
    first, second = paper(source), paper(source)
    text = " ".join(words)
    # GNU passes over some form feeds when a short page has several columns, and never ends when no line fits in its column.
    if merge or re.search(r"-[2-9]|=2", text) and re.search(r"-l \d\b|-l [12]\d", text):
        first, second = first.replace("\\f", "\\n"), second.replace("\\f", "\\n")
    if merge:
        # GNU writes the blanks and the number of the next file once more behind a last line without a new line.
        first, second = first.removesuffix("end"), second.removesuffix("end")
        # It also counts the lines of the pages that it passes over wrongly.
        words = [word for word in words if word[0] != "+" and "--pages" not in word]
    if "-7" in words or re.search(r"-[wW] (\d\b|[123]\d\b)", text) or re.search(r"-n(9|8|x9)", text) and re.search(r"-[wW]", text):
        words = [word for word in words if not word.startswith("-n")]
    if "-" in files or merge:
        words = ["x" if word in ("%s", "%N") else word for word in words]
    if re.search(r"-[wW] (\d|[123]\d)\b", text) or "-7" in words or "20" in words:
        words = [word for word in words if word not in ("-c", "-v")]
        first, second = first.replace("\\t", " "), second.replace("\\t", " ")
    return (f"printf '{first}' >f; {source.choice(('seq %d' % source.randrange(130), 'printf ' + chr(39) + second + chr(39)))} >g; : >e; "
            f"touch -d '2020-01-02 03:04:05' e f g; pr {' '.join(words)} {' '.join(files)} <g; echo $?")


def amount(source):
    kind = source.random()
    if kind < 0.06:
        return source.choice(("", "x", "-", ".", "1.", "0x1", "1e3", "+1", "1,5", "K", "5 K", "1KiB"))
    size = source.choice((1, 1, 2, 3, 3, 4, 5, 6, 9, 12, 15, 17, 18, 19, 20, 24, 28, 32, 33, 34))
    word = str(source.randrange(10 ** size))
    if source.random() < 0.2:
        # Near a border where the unit changes or the last digit is rounded.
        word = str(max(0, source.choice((1, 10, 15, 95, 99, 100, 999, 1023, 1024)) * source.choice((1000, 1024)) ** source.randrange(6) // source.choice((1, 10)) + source.randrange(-1, 2)))
    if source.random() < 0.3:
        word += "." + "".join(source.choice("0123456789995") for _ in range(source.choice((1, 1, 2, 3, 5, 9, 14, 17, 19, 21))))
    if source.random() < 0.15:
        word = "-" + word
    if source.random() < 0.3:
        word += source.choice(("K", "k", "M", "G", "T", "P", "E", "Z", "Y", "R", "Q", "Ki", "Mi", "Gi", "Ei", "m", "B", "Kx"))
    return word


def make_numfmt(source, sets, folder, environment):
    words = maybe(source, 0.6, "--to", ["si", "si", "iec", "iec-i", "none"]) + maybe(source, 0.6, "--from", ["si", "auto", "iec", "iec-i"])
    words += maybe(source, 0.3, "--round", ["up", "down", "from-zero", "towards-zero", "nearest"]) + maybe(source, 0.6, "--invalid", ["fail", "warn", "ignore"])
    words += maybe(source, 0.2, "--padding", ["5", "-8", "12", "1"]) + maybe(source, 0.15, "--suffix", ["B", "K", "ab"])
    words += maybe(source, 0.15, "--from-unit", ["512", "1K", "7", "1Mi"]) + maybe(source, 0.15, "--to-unit", ["512", "1K", "7", "3"])
    words += maybe(source, 0.25, "--format", ["%f", "%.0f", "%.1f", "%.3f", "%10.2f", "%-9f|", "%08.2f", "a%.5fb", "%.12f", "%.18f", "%.25f"])
    words += maybe(source, 0.05, "--grouping") + maybe(source, 0.1, "--debug") + maybe(source, 0.05, "-z")
    if source.random() < 0.5:
        return both(sets, folder, environment, "numfmt", words + ["--"] + [amount(source) for _ in range(source.randrange(1, 9))], language(source))
    mark = source.choice(("", "", ":", " "))
    words += maybe(source, 0.6, "--field", ["1", "2", "1,2", "2-", "-", "-2"]) + maybe(source, 0.1, "--header")
    if mark:
        words += ["-d", mark]
    given = []
    for _ in range(source.randrange(6)):
        fields = [source.choice(("", "", "", " ", "  ", "\t")) + amount(source) + ("" if mark else source.choice(("", "", "", " "))) for _ in range(source.randrange(1, 4))]
        given.append((mark or source.choice((" ", "  ", "\t"))).join(fields))
    return both(sets, folder, environment, "numfmt", words, language(source), "\n".join(given).encode() + source.choice((b"\n", b"\n", b"")))


# Folders and files of all kinds for the commands that change or follow names. Nothing here leads out of the folder.
TREE = [
    "echo aa >a", "seq 30 >b", "mkdir -p d/e/f", "mkdir -p g/1 g/2", "touch d/x d/.y d/e/z", "touch g/1/a g/2/b", "ln -s a l", "ln -s d k",
    "ln -s nothing m", "ln -s o o", "mkfifo p", "touch 'x y'", "ln -s ../a d/up", "ln -s ../g d/side", "ln -s l ll", "ln -s d/e/f deep",
    "chmod 500 d/e", "chmod 0 g/1", "chmod 640 a", "chmod 4755 b", "chmod 2750 g", "chmod 1777 d", "ln b h", "ln -s d/ s",
]
# The rights of all files, and then rights that let them be removed.
SHOW_TREE = "stat -c '%a %u %g %n' * .[a-z]* d/* d/.y d/e/* g/* g/1/* 2>/dev/null; chmod -R u+rwx . 2>/dev/null; true"
TREE_NAMES = ["a", "b", "d", "g", "l", "k", "m", "o", "p", "'x y'", "d/x", "d/e", "d/up", "d/side", "ll", "deep", "none", "d/", "k/", "a/",
              "none/x", "''", "./d", "d//e", "s", "g/1", "new", "new/", "deep/z"]


def in_tree(source, name, words, least=1, most=3, reply=""):
    """A line that makes some files and runs a command on some names."""
    parts = [one for one in TREE if source.random() < 0.5]
    # Folders that are shut at the start are shut after everything is in them.
    parts.sort(key=lambda one: one.startswith("chmod"))
    names = [source.choice(TREE_NAMES) for _ in range(source.randint(least, most))]
    parts.append(source.choice(("umask 022", "umask 077", "umask 0", "umask 027")))
    parts.append(" ".join([reply + name] + words + names) + "; echo $?; " + SHOW_TREE)
    return "; ".join(parts)


def made_mode(source):
    """The text of a mode for chmod."""
    if source.random() < 0.35:
        return source.choice(("", "", "", "+", "-", "=")) + source.choice(("0", "644", "755", "4755", "1777", "2750", "0755", "00755", "7", "70", "8", "10000"))
    clauses = []
    for _ in range(source.choice((1, 1, 1, 2, 3))):
        who = "".join(source.sample("ugoa", source.randrange(0, 3)))
        for _ in range(source.choice((1, 1, 2))):
            who += source.choice("+-=") + source.choice(("", "r", "w", "x", "X", "s", "t", "rw", "rwx", "u", "g", "o", "rX", "st", "xs", "z"))
        clauses.append(who)
    return ",".join(clauses)


def line_mkdir(source):
    words = source.sample(["-p", "-p", "-v", "--parents", "--verbose", "-m " + made_mode(source), "--mode=" + made_mode(source), "-Z"], source.randrange(0, 4))
    if source.random() < 0.3:
        words.append(source.choice(("n1/n2/n3", "d/n/m", "a/n", "./n/../q", "n//m/", "'n 1'")))
    return in_tree(source, "mkdir", words)


def line_rmdir(source):
    return in_tree(source, "rmdir", source.sample(["-p", "-v", "--ignore-fail-on-non-empty", "--parents", "--verbose"], source.randrange(0, 3)))


def line_chmod(source):
    words = source.sample(["-R", "-R", "-v", "-c", "-f", "--changes", "-H", "-L", "-P", "--no-preserve-root", "-h"], source.randrange(0, 4))
    words.append(source.choice((made_mode(source), made_mode(source), made_mode(source), "--reference=" + source.choice(TREE_NAMES))))
    return in_tree(source, "chmod", words)


def line_chown(source):
    words = source.sample(["-R", "-R", "-v", "-c", "-f", "-h", "-H", "-L", "-P", "--dereference", "--from=root", "--from=:0", "--from=7"], source.randrange(0, 4))
    words.append(source.choice(("0", "0:0", ":0", "root", "root:root", "7:8", "7", ":8", "+7:+8", "root:", "nobody9", "0:nogroup9", ":", "''", "7:x", "1.2",
                                "--reference=" + source.choice(TREE_NAMES))))
    return in_tree(source, "chown", words)


def line_chgrp(source):
    words = source.sample(["-R", "-R", "-v", "-c", "-f", "-h", "-H", "-L", "-P", "--dereference"], source.randrange(0, 4))
    words.append(source.choice(("0", "root", "8", "+8", "nogroup9", "''", "0:0", "--reference=" + source.choice(TREE_NAMES))))
    return in_tree(source, "chgrp", words)


def line_rm(source):
    words = source.sample(["-r", "-r", "-R", "-f", "-v", "-v", "-d", "-i", "-I", "--interactive=once", "--interactive=never", "--one-file-system",
                           "---presume-input-tty"], source.randrange(0, 5))
    return in_tree(source, "rm", words, 1, 5, source.choice(("yes | ", "yes n | ", ": | ", "printf 'y\\ny\\nn\\ny\\ny\\nn\\n' | ", "printf 'y\\nn\\ny\\ny\\ny\\ny\\ny\\n' | ")))


def line_readlink(source):
    return in_tree(source, "readlink", source.sample(["-f", "-e", "-m", "-n", "-q", "-s", "-v", "-v", "-v", "-z"], source.randrange(0, 4)))


def line_realpath(source):
    words = source.sample(["-e", "-m", "-L", "-P", "-q", "-s", "-z", "--relative-to=" + source.choice(TREE_NAMES + [".", "/", ".."]),
                           "--relative-base=" + source.choice(TREE_NAMES + [".", "/", ".."])], source.randrange(0, 4))
    if source.random() < 0.3:
        words.append(source.choice(("d/..", "k/..", "k/../a", "d/e/../../l", "side/..", "/", "//usr", "/usr/bin/../lib", ".", "./.", "d/.", "a/.", "a/..", "d/side/1")))
    return in_tree(source, "realpath", words)


MOVE = [
    "-f", "-f", "-i", "-n", "-u", "-b", "-v", "-v", "-v", "-T", "-t e", "-t d", "--backup=numbered", "--backup=simple", "--backup=none",
    "--update=none", "--update=all", "--update=none-fail", "--debug", "--no-copy", "-S .k", "-Z",
]


def line_mv(source):
    """A line that makes files and moves some of them, once or more."""
    parts = [one for one in FILES if source.random() < 0.55]
    for _ in range(source.choice((1, 1, 2, 3))):
        words = source.sample(MOVE, source.randrange(0, 4))
        names = [source.choice(NAMES + ["none"]) for _ in range(source.choice((1, 2, 2, 2, 2, 2, 3, 3, 4)))]
        if any("-b" in word or "-S" in word for word in words):
            # Of one file under two paths GNU keeps the backup only, see docs/differences.md.
            names = [name.replace("k/", "d/") for name in names]
        reply = source.choice(("yes", "yes n", ":"))
        parts.append(" ".join([reply, "|", "mv"] + words + names) + "; echo $?")
    return "; ".join(parts) + "; chmod -R u+rwX . 2>/dev/null; true"


LINK = ["-s", "-s", "-s", "-s", "-f", "-f", "-i", "-b", "-v", "-v", "-v", "-n", "-r", "-L", "-P", "-T", "-t e", "-t d", "-t k", "--backup=numbered", "-S .k"]


def line_ln(source):
    """A line that makes files and gives some of them more names, once or more."""
    parts = [one for one in FILES if source.random() < 0.55]
    for _ in range(source.choice((1, 1, 2, 3))):
        words = source.sample(LINK, source.randrange(0, 5))
        names = [source.choice(NAMES + ["none", "d/..", "."]) for _ in range(source.choice((1, 2, 2, 2, 2, 2, 3, 3, 4)))]
        reply = source.choice(("yes", "yes n", ":"))
        if "-s" in words:
            # A file linked onto itself through another path stays, see docs/differences.md.
            names = [name.replace("k/", "d/") for name in names]
            if "-r" in words:
                names = ["a" if name in ("l", "o", "q", "d/l") else name for name in names]
        parts.append(" ".join([reply, "|", "ln"] + words + names) + "; echo $?")
    return "; ".join(parts) + "; chmod -R u+rwX . 2>/dev/null; true"


def made_date(source):
    """A date as people write it, or something close to one."""
    months = ("January", "feb", "Mar.", "april", "MAY", "june", "Jul", "aug", "Sept", "oct", "november", "Dec")
    days = ("monday", "tue", "Wednes", "thurs", "fri.", "SATURDAY", "sun")
    zones = ("UTC", "Z", "EST", "EDT", "CET", "CEST", "+0200", "-05:30", "+2", "A", "UTC+3", "PST DST")
    units = ("year", "months", "week", "fortnight", "day", "days", "hours", "min", "minutes", "sec", "second")
    year, month, day = source.choice((1969, 1999, 2000, 2004, 2005, 2024, 2038, 2100)), source.randrange(1, 13), source.randrange(1, 32)
    hour, minute, second = source.randrange(0, 25), source.randrange(0, 60), source.randrange(0, 60)

    def one():
        kind = source.randrange(12)
        if kind == 0:
            return "%04d-%02d-%02d" % (year, month, day)
        if kind == 1:
            return source.choice(("%s %d", "%s %d, " + str(year), "%s %d " + str(year))) % (source.choice(months), day)
        if kind == 2:
            return "%d %s%s" % (day, source.choice(months), source.choice(("", " %d" % year)))
        if kind == 3:
            return source.choice(("%d/%d/%d" % (month, day, year), "%d/%d" % (month, day), "%d/%d/%d" % (year, month, day)))
        if kind == 4:
            return source.choice(("%d:%02d", "%02d:%02d:%02d", "%02d:%02d:%02d.5", "%d:%02d pm", "%dam"))[:99].replace("%02d:%02d:%02d", "%02d:%02d:" % (hour, minute) + "%02d", 1).replace("%d:%02d", "%d:%02d" % (hour, minute)).replace("%dam", "%dam" % (hour % 13)).replace("%02d", "%02d" % second)
        if kind == 5:
            return source.choice(days) + source.choice(("", ","))
        if kind == 6:
            return source.choice(("next", "last", "this", "third", "2")) + " " + source.choice(days + units)
        if kind in (7, 8, 9):
            return source.choice(("", "+", "-", "+ ")) + str(source.randrange(0, 40)) + source.choice((" ", " ", "")) + source.choice(units) + source.choice(("", "", " ago"))
        if kind == 10:
            return source.choice(zones)
        return source.choice(("today", "yesterday", "tomorrow", "now", "%04d%02d%02d" % (year, month, day), "%02d%02d" % (hour, minute), str(year), "(x)", "T", "-", ","))

    if source.random() < 0.05:
        return "@" + source.choice(("", "-", "+")) + str(source.randrange(3000000000)) + source.choice(("", ".25", ",5", " 1"))
    if source.random() < 0.2:
        text = "%04d-%02d-%02d%s%02d:%02d:%02d%s" % (year, month, day, source.choice("Tt  "), hour, minute, second, source.choice(("", "Z", "+01:00", " +2", "-0330")))
        return text + source.choice(("", " " + one()))
    return source.choice((" ", " ", "")).join(one() for _ in range(source.randrange(1, 5)))


def line_touch(source):
    zone = source.choice(("UTC0", "Europe/Rome", "America/New_York", "Asia/Kolkata", "CET-1CEST", "Europe/London", "Australia/Lord_Howe"))
    start = source.choice(("2005-05-04 03:02:01.25", "2005-10-30 00:30 UTC", "2005-10-30 01:30 UTC", "2005-03-27 01:00 UTC", "2024-02-29 12:00", "2005-12-31 23:59:59.9"))
    parts = ["export TZ=" + zone, "touch -d @0 f", "touch -d '%s' r" % start]
    for _ in range(4):
        text = made_date(source)
        if source.random() < 0.1:
            text = 'TZ="%s" ' % source.choice(("UTC", "Asia/Tokyo", "EST5EDT", "X-1:30")) + text
        parts.append("touch -r r -d '%s' f 2>&1; stat -c %%.9Y f" % text)
    if source.random() < 0.3:
        digits = "".join(source.choice("0123") for _ in range(source.choice((8, 10, 12, 12, 11))))
        parts.append("touch -t %s%s f 2>&1 | wc -l; stat -c %%.9Y f" % (source.choice(("", "", "20", "19"))[:14] + digits, source.choice(("", ".30", ".60", ".7"))))
    return "; ".join(parts)


def line_truncate(source):
    """Sizes with every sign and unit, on files of a few sizes."""
    parts = ["head -c %d /dev/zero >f; head -c %d /dev/zero >g; mkdir d" % (source.randrange(3000), source.choice((0, 1, 512, 5000)))]
    for _ in range(4):
        words = []
        for _ in range(source.choice((1, 1, 1, 2))):
            size = source.choice(("", "", "", " ")) + source.choice(("", "", "+", "-", "<", ">", "/", "%", "< ", "/ ", "<+", "--", ">-"))
            size += source.choice((str(source.randrange(5000)), str(source.randrange(12)), "0", "", "007", "9223372036854775807", "9223372036854775808"))
            size += source.choice(("", "", "", "", "K", "k", "KB", "KiB", "KD", "m", "MB", "b", "x", " ", "Q", "Ki", "EB"))
            words.append(source.choice(("-s ", "--size=")) + shlex.quote(size))
        if source.random() < 0.3:
            words.append(source.choice(("-r g", "-r g", "-r none", "--reference=d/../f")))
        if source.random() < 0.15:
            words.append("-o")
        if source.random() < 0.2:
            words.append("-c")
        if source.random() < 0.1:
            words.pop(0)
        source.shuffle(words)
        words += source.sample(("f", "f", "g", "new", "d", "none/x", "'a b'"), source.choice((1, 1, 2, 0)))
        parts.append("truncate %s 2>&1; echo $?; stat -c '%%n %%s' * | grep -v '^d '" % " ".join(words))
    return "; ".join(parts)


def line_mktemp(source):
    """The letters are random, so each one is shown as x."""
    parts = ["mkdir d 'no ne'; : >file; t(){ mktemp \"$@\" 2>e >o; echo $?; cat e; tr 'A-Za-z0-9' '[x*]' <o; [ -s o ] && { stat -c '%A %s %F' \"$(cat o)\" 2>/dev/null; rm -rf \"$(cat o)\"; }; rm -f o e; }"]
    parts.append(source.choice(("unset TMPDIR", "export TMPDIR=", "export TMPDIR=$PWD/d", "export TMPDIR=d/", "export TMPDIR=none")))
    for _ in range(4):
        words = source.sample(("-d", "-u", "-q", "-t", "-t", "-p d", "-p none", "-p 'no ne/'", "-p ''", "--tmpdir", "--tmpdir=d//", "--suffix=.t", "--suffix=", "--suffix=/a", "--suffix=b/a", "--suffix=XX", "--dry-run"), source.randrange(4))
        for _ in range(source.choice((1, 1, 1, 1, 0, 2))):
            name = source.choice(("", "", "d/", "none/", "file/", "/none/", "./", "aXXXX/")) + source.choice(("", "a.", "è ", "a'", "X.")) + "X" * source.choice((3, 3, 4, 12, 2, 1, 0))
            words.append(shlex.quote(name + source.choice(("", "", "", ".c", "X.X", "/", "/b", "./", ".//b"))))
        parts.append("t " + " ".join(words))
    return "; ".join(parts)


def line_date(source):
    """Only times that are given: no line may set the clock, and none may depend on the time of the test."""
    zone = source.choice(("UTC0", "Europe/Rome", "America/St_Johns", "Asia/Kathmandu", "XXX+0:00:30", "XXX-1:02:03", "Asia/Tokyo"))
    parts = ["export TZ=" + zone]
    for _ in range(4):
        if source.random() < 0.7:
            size = source.choice((100, 3000000000, 300000000000, 67768040609740800))
            when = "@" + source.choice(("", "", "-")) + str(source.randrange(size)) + source.choice(("", "", ".5", ".012345678", ".99999999999"))
        else:
            when = "%04d-%02d-%02d %02d:%02d:%02d" % (source.randrange(1, 10000), source.randrange(1, 13), source.randrange(1, 30),
                                                      source.randrange(24), source.randrange(60), source.randrange(60))
            when += source.choice(("", "", " UTC", " +0200", " 3 days ago", " 1 month"))
        text = ""
        for _ in range(source.randrange(1, 9)):
            text += source.choice(("", "", " ", "|", "a", "\u00e8", "%%"))
            text += "%" + "".join(source.choice("-_0+^#") for _ in range(source.choice((0, 0, 0, 1, 1, 2))))
            text += source.choice(("", "", "", str(source.randrange(1, 20)))) + source.choice(("", "", "", "", "E", "O"))
            text += source.choice(("", "", "", "", ":", "::", ":::")) + source.choice("aAbBcCdDeFgGhHIjklmMnNpPqrRsStTuUVwWxXyYzZzNYF" + "fJ%")
        words = source.choice((["+" + text],) * 5 + (["-R"], ["-I" + source.choice(("", "h", "m", "s", "n"))], [],
                                                    ["--rfc-3339=" + source.choice(("d", "s", "n"))]))
        words = source.choice(([], [], [], ["-u"])) + ["-d", when] + words
        parts.append("date " + " ".join(shlex.quote(word) for word in words) + "; echo $?")
    return "; ".join(parts)


def line_mkfifo(source):
    return in_tree(source, "mkfifo", source.choice(([], [], ["-m", made_mode(source)], ["--mode=" + made_mode(source)], ["-Z"])))


def line_mknod(source):
    words = source.choice(([], [], ["-m", made_mode(source)]))
    kind = source.choice(("p", "p", "p", "p 1", "c 1 3", "b 7 0", "c 1", "x", "c 0x1 07", "u 1 3", "c a 1", "c 1 -1"))
    return in_tree(source, "mknod", words, 1, 1).replace("; echo $?;", " " + kind + "; echo $?;", 1)
