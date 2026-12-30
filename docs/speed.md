# Speed

Times are in milliseconds. The columns are GNU Coreutils 9.7 and GNU grep 3.12, this repository built with LLVM, and
uutils 0.12.0. Each number is a median, on an Intel Core i7-13700H, and all programs took turns.

To repeat the measurements:

```sh
python3 compare/time.py GNU=gnu Foundation=build/bin
python3 compare/time.py --short GNU=gnu Foundation=build/bin
```

## Known to be slower than GNU

- `printf` with `%f`, with widths and with many arguments takes about twice as long.
- `cp -a` takes about 3% longer.
- `wc -l` built with the Forge backend takes 419 ms. The table has the programs built with LLVM, the default.

## Files and text

`cat`, `wc` and `grep` read 200 MB of text with lines of about 70 bytes. `sort` reads 50 MB, and `sort -n` a file with a
million lines of two numbers. The 3000 files are small and in 66 folders. One processor, unless the row says 8. The
medians are of 9 runs, 7 for `ls`, 15 for `cp`, 25 for `cp -a` and `wc -l`. The computer was also doing other work,
except during the runs of `grep`.

| | GNU | Foundation | uutils |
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

- uutils is faster at `wc -m` and `cat -n`, and at `sort -f` on 8 processors. It has no `grep`.
- `wc -l` spends nearly all of its time reading the file, so on one processor the three are about equal.
- `cat` from a file to a file is not in the table. The Linux kernel makes that copy, so the time is that of the disk.

## Small commands

Here nearly all of the time is the start of the program. Each command is started 200 times per run, 9 runs, with nothing
else running.

| | GNU | Foundation | uutils |
| --- | ---: | ---: | ---: |
| start `echo some words` | 0.45 | 0.31 | 1.35 |
| start `printf %s %d\n a 12` | 0.46 | 0.32 | 1.42 |
| start `pwd` | 0.42 | 0.30 | 1.28 |
| start `basename /usr/bin/sort .c` | 0.41 | 0.29 | 1.25 |
| start `dirname /usr/bin/sort` | 0.41 | 0.29 | 1.27 |
| start `sleep 0` | 0.42 | 0.30 | 1.25 |
| `yes`, the first 4 GB | 883 | 599 | 40 |
| start `env` | 0.47 | 0.33 | 1.48 |
| start `env true` | 0.69 | 0.57 | 1.66 |
| start `printenv PATH` | 0.41 | 0.29 | 1.26 |
| start `nproc` | 0.42 | 0.29 | 1.27 |
| start `whoami` | 0.45 | 0.34 | 1.26 |
| start `id` | 0.60 | 0.36 | 1.36 |
| start `groups` | 0.45 | 0.33 | 1.27 |
| start `hostid` | 0.47 | 0.35 | 1.27 |
| start `uname -r` | 0.39 | 0.29 | 1.23 |
| start `arch` | 0.39 | 0.28 | 1.17 |
| start `sync /` | 0.39 | 0.28 | 1.46 |
| start `nice` | 0.39 | 0.27 | 1.19 |
| start `nice true` | 0.63 | 0.51 | 1.44 |
| start `test -f /etc/passwd` | 0.38 | 0.28 | 1.17 |
| start `[ 1 -lt 2 ]` | 0.38 | 0.28 | 1.14 |
| start `expr 12 * 3` | 0.42 | 0.29 | 1.17 |
| start `expr abc : a\(.*\)` | 0.45 | 0.40 | 1.29 |

`yes` in uutils gives the same memory to the reader again and again, and here it is written each time, as in GNU.
