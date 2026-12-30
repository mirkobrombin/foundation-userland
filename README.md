# Foundation Userland

Commands such as `cat` and `wc` for Linux, written again to be faster than the GNU ones and to give the same results. I write them in [Foundation](https://github.com/mirkobrombin/foundation-lang), a compiled language I made. A command that would read past the end of its memory stops with an error instead of printing wrong data or letting a crafted file take over.

Thirty-four commands work today: `[`, `arch`, `basename`, `cat`, `cp`, `dirname`, `echo`, `env`, `expr`, `false`, `grep`, `groups`, `hostid`, `id`, `link`, `logname`, `ls`, `nice`, `nohup`, `nproc`, `printenv`, `printf`, `pwd`, `sleep`, `sort`, `sync`, `test`, `true`, `tty`, `uname`, `unlink`, `wc`, `whoami` and `yes`. They take the options of GNU Coreutils 9.7 and GNU grep 3.12, and print the same output, messages and exit codes. [docs/differences.md](docs/differences.md) lists the few things that differ.

They do not replace the commands of your system. You build them in a folder and run them from there.

## Build

You need Linux on x86-64 and the [Foundation SDK](https://lang.foundation/getting-started/) 1.7.7. Then:

```sh
git clone https://github.com/mirkobrombin/foundation-userland
cd foundation-userland
tools/build
build/bin/wc README.md
```

`build/bin` holds one program for each command. It also holds `userland`, a single program with all of them: `userland wc README.md` does the same, and so does a link to `userland` that is named `wc`.

## How I compare them with GNU

A script runs each command line twice in two equal folders, once with the GNU program and once with mine. Output, error messages, exit code and the files left behind must be the same. The cases include binary files, broken UTF-8, closed and full outputs, missing permissions and file names with strange characters. The script then goes on with random files and options.

```sh
mkdir gnu
for name in $(ls compare/cases | sed 's/\.cases$//'); do ln -s "/usr/bin/$name" gnu; done
python3 compare/compare.py --reference gnu --subject build/bin --random 1000
```

This needs a system whose commands are the GNU ones, such as Debian 13. GitHub runs it on Ubuntu 26.04 at every change, with GNU Coreutils 9.7 and GNU grep 3.12. With other versions a few results can be different. It also compares the order of words in Italian and English.

## Speed

The last column is [uutils](https://github.com/uutils/coreutils) 0.12.0, the rewrite in Rust that Ubuntu ships.

| | GNU | mine | uutils |
| --- | ---: | ---: | ---: |
| start `true` | 0.78 | 0.78 | 3.36 |
| start `wc` on 2 kB | 0.88 | 0.56 | 2.26 |
| start `sort` on 2 kB | 0.71 | 0.68 | 2.59 |
| start `ls` on 6 names | 1.47 | 0.91 | 4.80 |
| `ls` of 20000 files | 48 | 45 | 78 |
| `ls -l` of 20000 files | 273 | 200 | 497 |
| `ls --color` of 20000 files | 136 | 86 | 155 |
| `ls -t` of 20000 files | 116 | 83 | 131 |
| `ls -lR` of 3000 files | 41 | 27 | 73 |
| start `cp` of 2 kB | 2.44 | 1.29 | 7.27 |
| `cp -r` of 3000 files | 340 | 211 | 546 |
| `cp -a` of 3000 files | 225 | 232 | 727 |
| `cat` to a pipe | 97 | 14 | 17 |
| `cat -n` | 586 | 384 | 347 |
| `wc` | 1926 | 295 | 2054 |
| `wc -l` | 48 | 48 | 47 |
| `wc -m` | 1486 | 163 | 47 |
| `wc -L` | 1168 | 420 | 540 |
| `sort` | 962 | 421 | 609 |
| `sort -u` | 928 | 398 | 734 |
| `sort -f` | 2777 | 476 | 490 |
| `sort -k2,2` | 866 | 436 | 1377 |
| `sort -n` | 1703 | 1089 | 3026 |
| `sort -c` | 79 | 60 | 82 |
| `wc -l`, 8 processors | 60 | 21 | 58 |
| `sort`, 8 processors | 344 | 162 | 224 |
| `sort -f`, 8 processors | 1488 | 349 | 335 |
| `sort -n`, 8 processors | 432 | 254 | 667 |
| start `grep` on 2 kB | 1.12 | 0.86 | |
| `grep` a rare word | 42 | 40 | |
| `grep` a word that is not there | 208 | 69 | |
| `grep -i`, not there | 299 | 67 | |
| `grep -w the` | 320 | 79 | |
| `grep '[0-9][0-9]'` | 213 | 142 | |
| `grep 'a.*b.*c'` | 791 | 463 | |
| `grep -E '(foo\|bar\|baz)'` | 500 | 262 | |
| `grep '\(ab\).*\1'` | 1146 | 551 | |
| `grep e`, most lines | 632 | 446 | |
| `grep -v e` | 294 | 270 | |
| `grep -n ea` | 677 | 275 | |
| `grep -o 'q[a-z]*'` | 8902 | 3103 | |
| `grep -r` in 3000 files | 102 | 95 | |

These are milliseconds, so lower is better. `cat`, `wc` and `grep` read a text of 200 MB, with lines of about 70 bytes. `sort` reads one of 50 MB, and for `-n` a file with a million lines of two numbers. The 3000 files are small ones in 66 folders. Each number is the median of 9 runs, 7 for `ls`, 15 for `cp`, and 25 for `cp -a` and `wc -l`, on an Intel Core i7-13700H that was also doing other work, on one processor unless the table says 8. For `grep`, nothing else was running. All programs took turns. uutils has no `grep`.

Mine is not the fastest everywhere. uutils is far faster at `wc -m`, and a little at `cat -n` and at `sort -f` on 8 processors. `cp -a` takes about as long as the GNU one. `wc -l` takes as long as the others on one processor, because nearly all of that time goes into reading the file. With more processors `wc` shares a large file between them. All this is for programs built with the default backend, LLVM. The other one, Forge, makes slow code for the loop that counts lines: `wc -l` built with it takes 419 ms on one processor. `cat` from a file to a file is not in the table: both programs leave the whole copy to one call of the Linux kernel, so the time is that of the disk.

Commands such as `echo` and `basename` mostly start and end. [docs/speed.md](docs/speed.md) has the table for them.

A command that is slower than GNU at its main work stays out of this list until it is not. To measure on your computer, run `python3 compare/time.py GNU=gnu mine=build/bin`.

## Use a command as a function

Each command is also a function in a package, so a shell written in Foundation can run it without starting a process. This prints what `wc -l notes.txt` prints:

```foundation
import userland.base
import userland.core

fn main() i32 {
    var call = base.NewCall("wc")
    core.Wc(&call, ["-l", "notes.txt"])
}
```

[docs/design.md](docs/design.md) explains what a command may touch, and what still happens to the shell when a command stops on a defect.

## Contribute

[CONTRIBUTING.md](CONTRIBUTING.md) has the layout, the checks and one rule to know before you start: nobody who works on a command reads the source of the GNU one, because its licence does not allow copying it here.

The code is under the [MIT](LICENSE-MIT) or the [Apache 2.0](LICENSE-APACHE) licence, as you prefer.
