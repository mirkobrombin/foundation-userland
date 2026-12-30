# System calls

Every call to the system is in the package `kernel`. The table lists what each command asks for, recorded with strace over
the first 90 lines of its file in `compare/cases`. All commands also use `write` and `exit_group`, and the calls with
which the C library starts a program are left out.

A call that copies inside the system (`splice`, `sendfile`, `copy_file_range`) may be refused: the command reads and writes
then. `fadvise64` is only a hint.

| Command | Calls |
| --- | --- |
| `cat` | `close` `copy_file_range` `fadvise64` `fcntl` `lseek` `openat` `read` `sendfile` `splice` `statx` |
| `comm` | `close` `fcntl` `openat` `read` |
| `cp` | `clock_gettime` `close` `copy_file_range` `faccessat2` `fadvise64` `fchmod` `fchmodat` `flistxattr` `getdents64` `getegid` `geteuid` `ioctl` `linkat` `listxattr` `llistxattr` `lseek` `mkdirat` `openat` `read` `readlinkat` `renameat2` `rt_sigprocmask` `sendfile` `statx` `symlinkat` `unlinkat` `utimensat` |
| `cut` | `close` `fcntl` `openat` `read` |
| `echo` | `close` `fadvise64` `openat` `read` `statx` |
| `env` | `chdir` `execve` `rt_sigaction` `rt_sigprocmask` |
| `expr` | only these two |
| `fold` | `close` `fcntl` `openat` `read` |
| `grep` | `close` `getdents64` `ioctl` `lseek` `openat` `read` `statx` |
| `groups` | `close` `getegid` `getgid` `getgroups` `ioctl` `lseek` `openat` `read` |
| `head` | `close` `fadvise64` `fcntl` `lseek` `openat` `read` `sendfile` `statx` |
| `hostid` | `poll` `uname` |
| `id` | `close` `getegid` `geteuid` `getgid` `getgroups` `getuid` `ioctl` `lseek` `openat` `read` `statx` |
| `link` | `clock_gettime` `close` `ioctl` `linkat` `openat` `read` `statx` |
| `logname` | `ioctl` |
| `ls` | `clock_gettime` `close` `getdents64` `ioctl` `listxattr` `llistxattr` `lseek` `openat` `read` `readlinkat` `statx` `uname` |
| `nice` | `execve` `getpriority` `setpriority` |
| `nl` | `close` `fcntl` `openat` `read` |
| `nohup` | `execve` `ioctl` `rt_sigaction` |
| `nproc` | only these two |
| `paste` | `close` `fcntl` `openat` `read` |
| `printenv` | only these two |
| `printf` | only these two |
| `pwd` | `getcwd` |
| `seq` | `close` `lseek` `openat` `read` `statx` |
| `sleep` | `clock_gettime` `clock_nanosleep` |
| `sort` | `close` `faccessat2` `fadvise64` `fcntl` `ftruncate` `lseek` `openat` `read` `rt_sigaction` `rt_sigprocmask` `sendfile` `statx` `sysinfo` |
| `sync` | `fdatasync` `fsync` `sync` `syncfs` |
| `tee` | `close` `fadvise64` `fcntl` `openat` `poll` `read` `rt_sigaction` `sendfile` `statx` |
| `test` | `close` `ioctl` `openat` `read` `statx` |
| `tsort` | `close` `fcntl` `openat` `read` |
| `tty` | `ioctl` |
| `uname` | `uname` |
| `unexpand` | `close` `fcntl` `openat` `read` |
| `unlink` | `unlinkat` |
| `wc` | `close` `fadvise64` `fcntl` `lseek` `openat` `read` `rt_sigaction` `rt_sigprocmask` `sendfile` `statx` |
| `whoami` | `close` `geteuid` `lseek` `openat` `read` |
| `yes` | only these two |

Names of users and groups, the order of languages, local times and the kinds of characters outside ASCII come from the C
library: `getpwuid`, `getpwnam`, `getgrgid`, `getgrnam`, `getgrouplist`, `newlocale`, `strcoll_l`, `strxfrm_l`,
`localtime_r`, `strftime_l`, `wcwidth`, `iswctype_l`, `towupper_l`, `towlower_l` and `fnmatch`. Searching and copying use
`memchr`, `memrchr`, `memmem`, `memcmp`, `memcpy` and `memmove`.
