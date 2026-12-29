# Design

## A command is a function

`core.Wc(&call, words)` runs `wc` and returns its exit code. `base.Call` holds everything the command
may use from outside: its name in messages, the folder that names of files start from, and the
numbers of the input, output and error files. The program `wc` fills a `Call` with the files of the
process. A shell can fill it with other files, for example one in memory from `kernel.InMemory()`,
and gets the output without starting a process.

For this to be safe a command

- returns, and never ends the process,
- never changes the current folder or the umask,
- keeps no values between two calls,
- closes every file it opened.

The tests of `core` run commands hundreds of times in one process and check the last point.

Two things are still those of the process: the environment, and the signals. A write to a closed pipe
sends `SIGPIPE`. A shell that runs commands in its own process has to ignore that signal, and then the
command sees the error and stops.

## Panics

A panic in Foundation ends the whole process: an index out of range, a sum that does not fit or a lack
of memory. In the separate programs that is the right end for a defect. Inside a shell it would close
the shell. Until a panic can be stopped at the edge of a call, a shell should run a command in its own
process only when it accepts that, and use the separate program otherwise.

## Bytes, not text

Names of files, words and contents are bytes, since Linux allows any of them. `kernel.Block` holds
bytes, checks every index and grows as needed. Text of the type `String` is always valid UTF-8 and is
used only for what the source itself contains.

## Threads

`sort` orders large inputs with several threads, one for each processor up to 8, and `--parallel`
changes the number. `kernel.Together` starts them and waits for all of them, so none is left when a
command returns. Below 512 kB there is only the thread that called.

## Unsafe code

All of it is in `kernel`, in functions whose arguments are checked before the unsafe part. The other
packages contain none.

## Programs that run as root

`mount`, `umount`, `su`, `passwd` and the others that carry the setuid bit will be separate programs.
The program that holds all commands must never have that bit, since every command in it would then run
as root.
