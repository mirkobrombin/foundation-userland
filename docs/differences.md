# Differences from GNU

The reference is GNU Coreutils 9.7. Everything here is on purpose or not done yet. Anything else that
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
- `--batch-size` is accepted and does nothing. All parts are merged at once.

## Not possible yet

- Choosing AVX2 code when the program starts. The compiler can build for processors that have it, with
  `tools/build --cpu x86-64-v3`, but a program for every processor uses SSE2. `wc -l` is where it
  shows.
