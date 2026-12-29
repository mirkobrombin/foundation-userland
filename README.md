# Foundation Userland

Commands such as `cat` and `wc` for Linux, written again to be faster than the GNU ones and to give the same results. I write them in [Foundation](https://github.com/mirkobrombin/foundation-lang), a compiled language I made that checks memory use and arithmetic.

Four commands work today: `cat`, `wc`, `true` and `false`. They take the options of GNU Coreutils 9.7 and print the same output, messages and exit codes, apart from the text of `--help` and `--version`. `sort`, `cp`, `ls` and `grep` come next.

They do not replace the commands of your system. You build them in a folder and run them from there.

## Build

You need Linux on x86-64 and the [Foundation SDK](https://lang.foundation/getting-started/) 1.7.6. Then:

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
ln -s /usr/bin/cat /usr/bin/wc /usr/bin/true /usr/bin/false gnu
python3 compare/compare.py --reference gnu --subject build/bin --random 1000
```

This needs a system whose commands are the GNU ones, such as Debian 13. GitHub runs it on Debian 13 at every change. [docs/differences.md](docs/differences.md) lists what differs on purpose.

## Speed

TABLE

These are milliseconds, so lower is better. The text has 200 MB, with lines of about 70 bytes. Each number is the median of 9 runs on one core of an Intel Core i7-13700H, with the other cores partly busy. The third column is [uutils](https://github.com/uutils/coreutils) 0.12.0, the rewrite in Rust that Ubuntu ships.

LOSS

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
