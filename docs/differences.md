# Differences from GNU

The reference is GNU Coreutils 9.7, and GNU grep 3.12 for `grep`. Everything here is on purpose or not done yet. Anything else that
differs is a bug.

## All commands

- `--help` and `--version` have their own text.
- Messages are in English in every language.
- The encoding is UTF-8 or single bytes. Others, such as EUC-JP, are read as single bytes.

## wc

- GNU 9.7 reads 262144 bytes at a time. When a space outside ASCII, such as the one of U+3000, is cut
  between two reads, it counts one word too many. This `wc` does not.
- `--debug` is accepted and prints nothing.

## sort

- `--debug` is refused with a message.
- `--compress-program` is accepted and does nothing: what does not fit in memory goes to temporary
  files as it is.
- `-R` mixes the lines in another way, and `--random-source` gives another order than GNU does with
  the same source.
- Without `--batch-size` all files are merged at once, and not 16 at a time. When they are more than
  may be open, they are merged in groups.

## cp

- When a file would be copied onto itself through another name, some options make GNU remove or rename
  the file first and fail afterwards. This `cp` refuses first and leaves the file alone.
- `-s` with a relative name into another folder is refused before anything is removed.
- With `-p`, a copy has the access rules of its source and no others. The GNU `cp` of Debian 13 also
  leaves the rules on it that a new file gets from its folder.
- Labels of SELinux are not set: `-Z` and `--preserve=context` are accepted with a warning.
- With `-p`, GNU closes a new file to everyone but its owner until the copy is complete. This `cp` does
  so too, except when the source is a plain file with the same owner and group: then the copy has the
  rights of the source from the start.
- Debian added a warning to `cp -n`. It is not in GNU 9.7 and not here.

## grep

- `-P` is not there yet. It is refused with the message of a GNU grep that was built without it.
- GNU finds the edge of a word where there is none when `\b` or `\<` stands in a group that repeats:
  `a(\bz|b){2}` matches `abz` there and not here.
- With `-w` and either `-o` or `--color`, GNU misses matches behind the first one in a line when they
  are found only after trying a shorter one. This `grep` shows them.
- With `-x` and `-w` together, GNU counts the end of the line as a part of the match, so `-o` prints an
  empty line after each. This `grep` does not.
- When a group repeats a counted number of times, `\1` stands for its last repetition here. GNU looks only at
  the last one that the count allows, so `^(ab|x?){0,3}F\1$` matches neither `F` nor `abFab` there. After `+`
  it does not see a last repetition that is empty.
- `\B{2}` and other repetitions of `\B` count as one `\B`.
- A range that starts or ends with a name, such as `[[.a.]-c]`, follows the order of the language like
  `[a-c]`. GNU takes other characters into it, or refuses it, in languages with an order of their own.

## tsort

- It names the same loops as GNU for simple ones. When loops share names, it may name another one of them.

## Not possible yet

- Choosing AVX2 code when the program starts. The compiler can build for processors that have it, with
  `tools/build --cpu x86-64-v3`, but a program for every processor uses SSE2.
