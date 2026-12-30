# Differences from GNU

Reference: GNU Coreutils 9.7 and GNU grep 3.12. Other differences are bugs.

## All commands

- `--help` and `--version`: own text.
- Messages: English in every language.
- Encodings: UTF-8 and single bytes. EUC-JP and others are read as single bytes.

## mkdir, mkfifo, mknod

- `-Z` and `--context`: accepted with a warning, no SELinux label is set.

## cp

- A copy onto the same file through another name: refused, the file stays. GNU: some options remove or rename the file first.
- `-s` with a relative name into another folder: refused before anything is removed.
- `-p`: the copy has the access rules of its source. GNU cp of Debian 13: also the default rules of the folder.
- `-p` from a plain file with the same owner and group: the copy has the rights of the source from the start. GNU: only
  the owner can read it until the copy is complete.
- `-Z` and `--preserve=context`: accepted with a warning, no SELinux label is set.
- `-n`: no warning. The warning of `cp -n` on Debian is a patch of Debian.

## date

- `--debug`: refused.

## grep

- `-P`: refused, with the message of a GNU grep built without it.
- `a(\bz|b){2}` on `abz`: no match. GNU: match.
- `-w` with `-o` or `--color`: all matches of a line. GNU: misses matches after the first one that are found only after a
  shorter try.
- `-x -w -o`: only the match. GNU: an empty line after each match.
- `^(ab|x?){0,3}F\1$`: matches `F` and `abFab`, since `\1` is the last repetition of the group. GNU: matches neither.
- `\B{2}` and other repetitions of `\B`: count as one `\B`.
- `[[.a.]-c]`: follows the order of the language, like `[a-c]`. GNU: other characters, or an error, in languages with an
  order of their own.

## join

- Both files `-`: the message is the same in every language. GNU: some languages add the text of a system error.

## ln

- A name that `-f`, `-i` or `-b` replaces: the link is made as `.ln-` and a number in the same folder and renamed. GNU: as
  `Cu` and six characters.
- `-s -f` of a file onto its own name through a link or another path: refused, the file stays. GNU: some forms replace the
  file with a link to itself.

## mv

- `--exchange` with a missing file or another file system: the reason that the system gives. GNU: `Unknown error -1`.
- `--exchange` of a folder and one inside it: `Invalid argument`. GNU: `Operation not supported`.
- `-b` onto the same file through another path: refused, the file stays. GNU: the file gets the name of the backup.
- `-b` with `-n`: refused before any file moves. GNU: moves the files, then reports the error.

## numfmt

- `-d : --from=si '5 '`: reads 5. GNU: reads behind the end of the word and prints a part of the environment.
- `--padding` with 20 digits: refused. GNU: never ends.

## pr

- Columns so narrow that a tab at the start of a line has no room, with `-l`: ends. GNU: never ends when the lines that
  are left out fill a page.

## seq, printf

- Numbers have the precision of `long double` in C on the same processor: 64 bits on x86-64, 113 bits on ARM64.

## sort

- `--debug`: refused.
- `--compress-program`: accepted, temporary files are not compressed.
- `-R`: another order of the lines, also with the same `--random-source`.
- Without `--batch-size`: all files are merged at once, or in groups when they are more than may be open. GNU: 16 at a time.

## split

- `--hex-suffixes=1f`: names `x1f`, `x20` and so on. GNU: other names after the first one.
- `-n l/N` with fewer bytes than files: N files. GNU: goes on until it has no more names.

## tac

- A folder: `Is a directory`. GNU: `Invalid argument` on some file systems.
- `-r`, or a separator that can overlap itself: looks at the whole text. GNU: looks at one block after the other and can
  find other separators where two blocks meet.

## tsort

- Loops that share names: may name another one of them.

## wc

- A space outside ASCII, such as U+3000, at the edge of a block of 262144 bytes: counted correctly. GNU: one word too many.
- `--debug`: accepted, prints nothing.

## Not done yet

- AVX2 code chosen when the program starts. Programs for every x86-64 processor use SSE2; `tools/build --cpu x86-64-v3`
  builds with AVX2.

## touch

- `_POSIX2_VERSION`: ignored, so a first word such as `0101120005` is always a file name.
