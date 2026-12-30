# Speed

Times are in milliseconds. The columns are GNU Coreutils 9.7 and GNU grep 3.12, this repository built with LLVM, and
uutils 0.12.0. Each number is a median, on an Intel Core i7-13700H, and all programs took turns.

To repeat the measurements:

```sh
python3 compare/time.py GNU=gnu Foundation=build/bin
python3 compare/time.py --short GNU=gnu Foundation=build/bin
python3 compare/time.py --text GNU=gnu Foundation=build/bin
```

## Known to be slower than GNU

- `cp -a` takes about 3% longer.
- `ln -s` takes up to 2% longer.

With the Forge backend, GNU's time divided by the time of these commands:

| | x86-64 | ARM64 |
| --- | ---: | ---: |
| `b2sum` | 0.05 | 0.05 |
| `wc -l` | 0.11 | |
| `split -l` | 0.21 | 0.39 |
| `tail -n +500000` | 0.29 | 0.39 |
| `md5sum` | 0.35 | 0.38 |
| `head -n` | 0.40 | 0.82 |
| `tail -n` | 0.50 | 0.58 |
| `csplit` | 0.83 | 0.64 |
| `sum -s` | 0.85 | 0.89 |
| `basenc --z85` | | 0.88 |
| `join -t, -a1` | | 0.93 |
| `split -C` | 0.97 | 0.93 |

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

## Text commands

They read 50 MB of text with lines of about 70 bytes, or a table, a list of keys or sorted lines made from it. The
medians are of 3 runs on one processor, with nothing else running.

| | GNU | Foundation | uutils |
| --- | ---: | ---: | ---: |
| `head -n 500000 lines` | 29 | 18 | 18 |
| `head -c 30M lines` | 7.06 | 4.04 | 2.32 |
| `head -n -10 lines` | 12 | 6.77 | 3.09 |
| `tee <lines` | 8.97 | 8.24 | 2.78 |
| `cut -c1-20 lines` | 109 | 34 | 44 |
| `cut -b1-20 lines` | 108 | 35 | 35 |
| `cut -f2 table` | 191 | 55 | 59 |
| `cut -f1,3-4 table` | 200 | 108 | 89 |
| `cut -d  -f2 lines` | 189 | 53 | 58 |
| `paste lines table` | 182 | 58 | 234 |
| `paste -s lines` | 88 | 36 | 70 |
| `paste -d, - - <lines` | 93 | 36 | 139 |
| `comm sorted other` | 157 | 112 | 106 |
| `comm -12 sorted other` | 158 | 92 | 109 |
| `nl lines` | 149 | 68 | 69 |
| `nl -ba lines` | 147 | 67 | 61 |
| `fold lines` | 153 | 60 | 468 |
| `fold -s -w 40 lines` | 208 | 81 | 550 |
| `fold -b -w 40 lines` | 146 | 42 | 141 |
| `unexpand -a lines` | 438 | 419 | 572 |
| `tsort pairs` | 205 | 77 | 57 |

## Small commands

Here nearly all of the time is the start of the program. Each command is started 200 times per run, 9 runs, with nothing
else running. The rows of `printf` with a format in quotes are of 100 starts per run and 5 runs. Compare
numbers within a row only.

| | GNU | Foundation | uutils |
| --- | ---: | ---: | ---: |
| start `echo some words` | 0.58 | 0.41 | 1.75 |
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
| start `expr 12 * 3` | 0.69 | 0.46 | 2.16 |
| start `expr abc : a\(.*\)` | 0.69 | 0.63 | 2.30 |
| start `comm` | 0.46 | 0.35 | 1.49 |
| start `cut` | 0.70 | 0.61 | 2.61 |
| start `fold` | 0.47 | 0.34 | 1.45 |
| start `head` | 0.47 | 0.35 | 1.53 |
| start `nl` | 0.48 | 0.45 | 1.50 |
| start `paste` | 0.48 | 0.34 | 1.53 |
| start `tee` | 0.47 | 0.33 | 1.46 |
| start `tsort` | 0.46 | 0.37 | 1.43 |
| start `unexpand` | 0.47 | 0.33 | 1.45 |
| `printf '%s'` with 30000 words | 18 | 15 | 109 |
| start `printf '%s' word` | 0.67 | 0.43 | 2.07 |
| `printf '%12s'` with 30000 words | 17 | 12 | 98 |
| start `printf '%12s' word` | 0.91 | 0.64 | 3.06 |
| `printf '%-8.2s'` with 30000 words | 13 | 12 | 103 |
| start `printf '%-8.2s' word` | 0.70 | 0.58 | 1.94 |
| `printf '%d'` with 30000 words | 23 | 15 | 119 |
| start `printf '%d' 12345` | 0.68 | 0.49 | 2.08 |
| `printf '%08d'` with 30000 words | 26 | 13 | 139 |
| start `printf '%08d' 12345` | 0.91 | 0.50 | 2.73 |
| `printf '%+12.6d'` with 30000 words | 32 | 15 | 163 |
| start `printf '%+12.6d' -12345` | 0.69 | 0.49 | 2.40 |
| `printf '%x'` with 30000 words | 21 | 16 | 158 |
| start `printf '%x' 48879` | 0.69 | 0.47 | 2.64 |
| `printf '%#10x'` with 30000 words | 31 | 20 | 158 |
| start `printf '%#10x' 48879` | 0.75 | 0.58 | 2.87 |
| `printf '%f'` with 30000 words | 41 | 34 | 161 |
| start `printf '%f' 17.25` | 0.64 | 0.46 | 2.28 |
| `printf '%.2f'` with 30000 words | 36 | 18 | 128 |
| start `printf '%.2f' 1234.567` | 0.64 | 0.42 | 1.96 |
| `printf '%12.3f'` with 30000 words | 32 | 29 | 136 |
| start `printf '%12.3f' 3.14159` | 0.69 | 0.46 | 1.84 |
| `printf '%e'` with 30000 words | 47 | 30 | 179 |
| start `printf '%e' 12345.678` | 0.85 | 0.55 | 2.89 |
| `printf '%14.3e'` with 30000 words | 48 | 33 | 223 |
| start `printf '%14.3e' 0.00012345` | 0.56 | 0.43 | 2.07 |
| `printf '%g'` with 30000 words | 41 | 28 | 172 |
| start `printf '%g' 0.0001234` | 0.89 | 0.71 | 2.90 |
| `printf '%-16.10g'` with 30000 words | 60 | 32 | 188 |
| start `printf '%-16.10g' 1234567.891` | 0.88 | 0.57 | 2.47 |
| start `seq 3` | 0.62 | 0.45 | 1.95 |
| `seq 100000000` | 1557 | 266 | 1541 |
| `seq 2 7 100000000` | 324 | 97 | 210 |
| `seq 0 0.1 1000000` | 3797 | 66 | 2781 |
| `seq -w 10000000` | 3574 | 66 | 137 |
| `seq -f %.3f 1000000` | 369 | 8.94 | 254 |
| `seq 1e-3 1e-3 3000` | 1038 | 21 | 789 |
| `echo` with 100000 words | 22 | 22 | 36 |
| `expr` with 100 digits | 0.58 | 0.38 | 1.64 |

`yes`: uutils hands the same memory to the pipe again and again. GNU and Foundation write it each time.

## x86-64 and ARM64

GitHub's machines `ubuntu-24.04` and `ubuntu-24.04-arm` made these numbers, with programs built with LLVM. Each is the
median of 7 runs. `lines` has 50 MB, and the other files are made from it.

| | GNU, x86-64 | Foundation, x86-64 | GNU, ARM64 | Foundation, ARM64 |
| --- | ---: | ---: | ---: | ---: |
| `mkdir` of 3000 folders | 152 | 153 | 90 | 87 |
| `mkdir -m 750` of 3000 folders | 189 | 174 | 124 | 117 |
| `mkdir -p` of 3000 paths | 426 | 367 | 245 | 248 |
| `rmdir` of 3000 folders | 63 | 64 | 37 | 37 |
| `mkfifo` of 3000 pipes | 116 | 115 | 56 | 55 |
| `rm` of 3000 files | 57 | 56 | 32 | 31 |
| `rm -r` of 3300 files | 50 | 49 | 30 | 29 |
| `readlink` of 3000 links | 8.78 | 8.46 | 5.20 | 5.09 |
| `readlink -f` of 3000 links | 31 | 14 | 17 | 8.93 |
| `realpath` of 3000 names | 31 | 14 | 17 | 8.99 |
| `chmod` of 3000 files | 25 | 25 | 14 | 14 |
| `chmod -R` of 3300 files | 25 | 24 | 14 | 14 |
| `chown -R` of 3300 files | 18 | 17 | 12 | 11 |
| `chgrp -R` of 3300 files | 18 | 18 | 12 | 11 |
| `tail lines` | 0.66 | 0.50 | 0.64 | 0.51 |
| `tail -n 500000 lines` | 31 | 6.27 | 25 | 7.85 |
| `tail -n +500000 lines` | 21 | 5.15 | 17 | 6.76 |
| `tail -n 10 <lines` | 0.69 | 0.50 | 0.71 | 0.63 |
| `tac lines` | 60 | 25 | 55 | 23 |
| `tac -s e lines` | 86 | 43 | 67 | 39 |
| `tac -r -s [xyz] small` | 25 | 11 | 21 | 17 |
| `tr a-z A-Z <lines` | 42 | 24 | 42 | 26 |
| `tr -d e <lines` | 65 | 27 | 67 | 27 |
| `tr -s ' ' <lines` | 145 | 17 | 96 | 19 |
| `tr -cd [:alnum:] <lines` | 107 | 27 | 91 | 27 |
| `uniq sorted` | 95 | 30 | 154 | 37 |
| `uniq -c sorted` | 155 | 36 | 205 | 43 |
| `uniq -d few` | 30 | 22 | 34 | 28 |
| `uniq -i few` | 34 | 26 | 40 | 37 |
| `expand table` | 208 | 83 | 237 | 83 |
| `join keys values` | 150 | 75 | 156 | 103 |
| `join -t, -a1 keys values` | 81 | 64 | 100 | 95 |
| `base64 lines` | 62 | 35 | 55 | 31 |
| `base64 -d coded64` | 162 | 47 | 178 | 49 |
| `base32 lines` | 75 | 35 | 64 | 34 |
| `base32 -d coded32` | 121 | 47 | 161 | 49 |
| `basenc --base16 lines` | 91 | 36 | 73 | 39 |
| `basenc --base64url lines` | 118 | 30 | 93 | 31 |
| `basenc --z85 even` | 259 | 99 | 256 | 84 |
| `shuf lines` | 123 | 82 | 132 | 88 |
| `shuf -n 10 lines` | 59 | 25 | 111 | 30 |
| `shuf -i 1-1000000` | 66 | 42 | 90 | 50 |
| `shuf -r -n 1000000 few` | 87 | 47 | 162 | 78 |
| `sum lines` | 74 | 59 | 81 | 79 |
| `sum -s lines` | 7.57 | 4.97 | 10 | 7.72 |
| `md5sum lines` | 68 | 68 | 74 | 73 |
| `b2sum lines` | 58 | 54 | 70 | 59 |
| `split -l 100000 lines part.` | 19 | 12 | 32 | 24 |
| `split -b 1M lines part.` | 13 | 13 | 27 | 25 |
| `split -C 1M lines part.` | 14 | 14 | 30 | 30 |
| `split -n l/20 lines part.` | 14 | 14 | 27 | 27 |
| `split -n r/20 lines part.` | 31 | 30 | 50 | 50 |
| `csplit -s -f part. lines 100000 3` | 34 | 19 | 55 | 30 |
| `csplit -s -f part. lines /^zzz/ *` | 125 | 60 | 154 | 78 |
| `numfmt --to=si <amounts` | 174 | 134 | 515 | 490 |
| `numfmt --from=si <units` | 199 | 147 | 474 | 181 |
| `numfmt --to=iec --field=2 --format=%.2f <pairs` | 90 | 57 | 180 | 75 |
| `pr lines` | 414 | 93 | 400 | 108 |
| `pr -t -n lines` | 447 | 113 | 444 | 140 |
| `pr -3 lines` | 252 | 115 | 292 | 129 |
| `pr -m -t lines table` | 602 | 253 | 662 | 291 |
| `pr -e -t table` | 586 | 264 | 518 | 306 |
| `mv` of 3000 files into a folder | 91 | 88 | 70 | 66 |
| `ln` of 3000 files into a folder | 68 | 67 | 50 | 51 |
| `ln -s` of 3000 files into a folder | 70 | 72 | 55 | 55 |
| `touch` of 3000 new files | 79 | 79 | 65 | 66 |
| `touch` of 3000 files | 13 | 13 | 14 | 14 |
| `date -f` of 50000 times | 36 | 30 | 43 | 39 |
| `date -f` of 50000 times with a format | 33 | 24 | 41 | 32 |
| `truncate` of 3000 files | 37 | 37 | 17 | 17 |
| start `chmod` | 0.68 | 0.47 | 0.71 | 0.56 |
| start `chown` | 0.76 | 0.54 | 0.80 | 0.65 |
| start `chgrp` | 0.76 | 0.55 | 0.79 | 0.65 |
| start `readlink` | 0.69 | 0.47 | 0.72 | 0.55 |
| start `realpath` | 0.69 | 0.48 | 0.73 | 0.56 |
| start `mkdir` | 0.81 | 0.49 | 0.85 | 0.58 |
| start `rm` | 0.67 | 0.45 | 0.70 | 0.53 |
| start `mkfifo` | 0.84 | 0.47 | 0.89 | 0.55 |
| start `mknod` | 0.84 | 0.48 | 0.87 | 0.54 |
| start `rmdir` | 0.69 | 0.47 | 0.73 | 0.55 |
| start `b2sum` | 0.68 | 0.69 | 0.74 | 0.58 |
| start `base32` | 0.68 | 0.57 | 0.75 | 0.66 |
| start `base64` | 0.69 | 0.47 | 0.72 | 0.57 |
| start `basenc` | 0.68 | 0.46 | 0.72 | 0.57 |
| start `csplit` | 0.41 | 0.39 | 0.79 | 0.75 |
| start `expand` | 0.67 | 0.46 | 0.73 | 0.57 |
| start `join` | 0.69 | 0.55 | 0.71 | 0.63 |
| start `md5sum` | 1.15 | 0.68 | 1.21 | 0.56 |
| start `numfmt` | 0.67 | 0.54 | 0.73 | 0.68 |
| start `pr` | 0.70 | 0.50 | 0.78 | 0.63 |
| start `shuf` | 0.71 | 0.49 | 0.77 | 0.64 |
| start `split` | 0.41 | 0.32 | 0.79 | 0.64 |
| start `sum` | 0.68 | 0.45 | 0.74 | 0.57 |
| start `tac` | 0.67 | 0.56 | 0.74 | 0.70 |
| start `tail` | 0.68 | 0.47 | 0.75 | 0.58 |
| start `tr` | 0.67 | 0.46 | 0.74 | 0.59 |
| start `uniq` | 0.67 | 0.65 | 0.73 | 0.73 |
| start `touch` | 0.49 | 0.36 | 0.63 | 0.49 |
| start `touch -d` | 0.52 | 0.40 | 0.68 | 0.54 |
| start `mv` | 0.74 | 0.37 | 0.91 | 0.51 |
| start `date` | 0.70 | 0.50 | 0.70 | 0.56 |
| start `date -d` | 0.72 | 0.53 | 0.70 | 0.58 |
| start `truncate` | 0.79 | 0.54 | 0.68 | 0.53 |
| start `mktemp` | 0.83 | 0.56 | 0.72 | 0.54 |
