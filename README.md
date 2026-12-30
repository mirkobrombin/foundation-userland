# Foundation Userland

`ls`, `cp`, `grep`, `sort` and 73 other Linux commands, written in [Foundation](https://github.com/mirkobrombin/foundation-lang), a compiled language I made. They take the options of GNU Coreutils 9.7 and GNU grep 3.12 and give the same output, messages and exit codes. [docs/differences.md](docs/differences.md) lists the exceptions.

## Commands

`[` `arch` `b2sum` `base32` `base64` `basename` `basenc` `cat` `chgrp` `chmod` `chown` `comm` `cp` `csplit` `cut` `date` `dirname` `echo` `env` `expand` `expr` `false` `fold` `grep` `groups` `head` `hostid` `id` `join` `link` `ln` `logname` `ls` `md5sum` `mkdir` `mkfifo` `mknod` `mktemp` `mv` `nice` `nl` `nohup` `nproc` `numfmt` `paste` `pr` `printenv` `printf` `pwd` `readlink` `realpath` `rm` `rmdir` `seq` `shuf` `sleep` `sort` `split` `sum` `sync` `tac` `tail` `tee` `test` `touch` `tr` `true` `truncate` `tsort` `tty` `uname` `unexpand` `uniq` `unlink` `wc` `whoami` `yes`

## Build

On Linux x86-64 or ARM64, with the [Foundation SDK](https://lang.foundation/getting-started/) 1.7.7:

```sh
git clone https://github.com/mirkobrombin/foundation-userland
cd foundation-userland
tools/build
build/bin/wc README.md
```

The programs are in `build/bin`, and nothing is installed on the system. `build/bin/userland` is one program with all the commands: `userland wc README.md`.

## Speed

Times in milliseconds, on one processor of an Intel Core i7-13700H. [uutils](https://github.com/uutils/coreutils) is the version in Rust that Ubuntu ships. It has no `grep`.

| | GNU | Foundation | uutils |
| --- | ---: | ---: | ---: |
| `ls -l` of 20000 files | 273 | 200 | 497 |
| `cp -r` of 3000 files | 340 | 211 | 546 |
| `cp -a` of 3000 files | 225 | 232 | 727 |
| `cat -n` | 586 | 384 | 347 |
| `wc` | 1926 | 295 | 2054 |
| `wc -m` | 1486 | 163 | 47 |
| `sort` | 962 | 421 | 609 |
| `sort -n` | 1703 | 1089 | 3026 |
| `grep -i`, no match | 299 | 67 | |

The other measurements, the input files and the command to repeat them are in [docs/speed.md](docs/speed.md).

## Tests

`compare/compare.py` runs the same command line with GNU and with this version, in two equal folders. Output, errors, exit code and files must match. GitHub runs it at every change, with fixed cases and random ones. On a system with the GNU commands, such as Debian 13:

```sh
mkdir gnu
for name in $(ls compare/cases | sed 's/\.cases$//'); do ln -s "/usr/bin/$name" gnu; done
python3 compare/compare.py --reference gnu --subject build/bin --random 1000
```

## Use from Foundation

Each command is also a function, so a program can run it without starting a process:

```foundation
import userland.base
import userland.core

fn main() i32 {
    var call = base.NewCall("wc")
    core.Wc(&call, ["-l", "notes.txt"])
}
```

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) first. If you have read the source of a GNU command, do not work on the same command here: its licence does not allow copying.

## License

[MIT](LICENSE-MIT) or [Apache 2.0](LICENSE-APACHE), as you prefer.
