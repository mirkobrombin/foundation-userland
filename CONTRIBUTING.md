# Contributing to Foundation Userland

## Before starting

Contributions are accepted under the repository's MIT or Apache-2.0 terms. Source, tests,
documentation, commit messages, and pull request text use English. Keep a change focused on one
command or one behavior.

Use GitHub private vulnerability reporting for a security problem, as described in
[SECURITY.md](SECURITY.md).

## Generative AI disclosure

Read this section before changing files, creating a commit, or opening a pull
request.

When generative AI contributes more than a trivial completion, add both of
these trailers to every assisted commit:

```plain
Assisted-by: <tool>:<model-version>
AI-Scope: <what the tool generated and the prompt or a short prompt summary>
```

Single-line completions, renames, and formatting changes do not need trailers.
Work completed without generative AI does not need trailers.

Before opening a pull request, set `AI assistance` in the pull request template
to `none`, `trivial`, or `disclosed`. Use `disclosed` when at least one commit
has the trailers above. Review every assisted change before submission.

Do not create the commit or pull request until its disclosure matches the work.

## Source of GNU and others

GNU Coreutils is under the GPL, so its source cannot be a model for code here. Do not read it while
working on a command, and do not copy or translate it. Work from the manuals, from POSIX, and from
what the programs do when you run them. Code from other rewrites is not copied either, whatever
their licence.

The help texts are written for this repository. They are the one output that is not the same as
GNU's.

## Layout

| Path | Contents |
| --- | --- |
| `kernel/` | Calls to the system and the C library, blocks of bytes, counting. The only package with `unsafe` |
| `base/` | What all commands share: options, messages, quoting of names, output |
| `numbers/` | Large and long numbers, read and written like the C library does |
| `core/` | Commands for files and plain text, one function each |
| `regex/` | Patterns as `grep`, `sed` and `awk` know them |
| `text/` | Commands that look for patterns, one function each |
| `programs/` | One small program for each command, and `userland`, which holds them all |
| `compare/` | Comparison with GNU, of behavior and of time |
| `docs/` | How the commands are built and where they differ from GNU |

A command is a function that takes a `base.Call` and its words, and returns its exit code. It never
ends the process, changes the current folder, sets the umask or keeps values between two calls. Code
outside `kernel` has no `unsafe` block. When a command needs a new call to the system, add a checked
function to `kernel`.

## Checks

```sh
foundationc format --check core
foundationc test core
tools/build
python3 compare/compare.py --reference DIR --subject build/bin --random 500
```

`DIR` is a folder with links to the GNU programs, each under its usual name. A new option needs lines
in `compare/cases/`, and a command that reads files needs random cases in `compare/randomly.py`.

A change for speed comes with numbers from `compare/time.py`, taken on a machine that does nothing
else. A command that is slower than GNU at its main work is not added to the list of finished ones.

## Commits

Use a short Conventional Commit subject such as `feat: add sort` or `fix: count words cut between two
reads`, with no body unless a tradeoff cannot be read from the diff.
