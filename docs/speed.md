# Speed of the small commands

The README has a table for the commands that read large files. This one is for the small ones, where
nearly all of the time is the start of the program: the system loads it, and the C library gets ready.
A script that calls such commands thousands of times waits mostly for that.

These are milliseconds, so lower is better. The columns are GNU Coreutils 9.7, the programs of this
repository built with LLVM, and uutils 0.12.0. Each number is the median of 9 runs, with nothing else
running, on an Intel Core i7-13700H. In a run a small command is started 200 times, and all sets take
turns. To measure on your computer, run `python3 compare/time.py --short GNU=gnu mine=build/bin`.

For `yes` uutils is the fastest by far. It hands the same memory to the reader over and over, and mine
writes it each time, as GNU does.

| | GNU | mine | uutils |
| --- | ---: | ---: | ---: |
| start `echo some words` | 0.45 | 0.31 | 1.35 |
| start `printf %s %d\n a 12` | 0.46 | 0.32 | 1.42 |
| start `pwd` | 0.42 | 0.30 | 1.28 |
| start `basename /usr/bin/sort .c` | 0.41 | 0.29 | 1.25 |
| start `dirname /usr/bin/sort` | 0.41 | 0.29 | 1.27 |
| start `sleep 0` | 0.42 | 0.30 | 1.25 |
| `yes`, the first 4 GB | 883 | 599 | 40 |
