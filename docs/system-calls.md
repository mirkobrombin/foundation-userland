# System calls

Every call to the system is in the package `kernel`. The table lists what each command asks for, recorded with strace over
the first 90 lines of its file in `compare/cases`. All commands also use `write` and `exit_group`, and the calls with
which the C library starts a program are left out.

A call that copies inside the system (`splice`, `sendfile`, `copy_file_range`) may be refused: the command reads and writes
then. `fadvise64` is only a hint.

| Command | Calls |
| --- | --- |
| `[` | `getrandom` `pread64` `prlimit64` |
| `arch` | `getrandom` `pread64` `prlimit64` `uname` |
| `b2sum` | `getrandom` `pread64` `prlimit64` |
| `base32` | `getrandom` `pread64` `prlimit64` |
| `base64` | `close` `fcntl` `getrandom` `openat` `pread64` `prlimit64` `read` |
| `basename` | `getrandom` `pread64` `prlimit64` |
| `basenc` | `getrandom` `pread64` `prlimit64` |
| `cat` | `close` `copy_file_range` `fadvise64` `fcntl` `getrandom` `lseek` `openat` `pread64` `prlimit64` `read` `sendfile` `splice` `statx` |
| `chgrp` | `close` `fchownat` `getdents64` `getrandom` `ioctl` `lseek` `openat` `pread64` `prlimit64` `read` `statx` |
| `chmod` | `close` `fchmodat` `getrandom` `ioctl` `openat` `pread64` `prlimit64` `read` `statx` |
| `chown` | `close` `fchownat` `getdents64` `getrandom` `ioctl` `lseek` `openat` `pread64` `prlimit64` `read` `statx` |
| `comm` | `close` `fcntl` `getrandom` `openat` `pread64` `prlimit64` `read` |
| `cp` | `close` `copy_file_range` `faccessat2` `fadvise64` `fchmod` `fchmodat` `flistxattr` `getdents64` `getegid` `geteuid` `getrandom` `ioctl` `linkat` `listxattr` `mkdirat` `mknodat` `openat` `pread64` `prlimit64` `read` `readlinkat` `renameat2` `rt_sigprocmask` `sendfile` `statx` `symlinkat` `unlinkat` `utimensat` |
| `csplit` | `close` `fadvise64` `fchmodat` `fcntl` `getrandom` `ioctl` `openat` `pread64` `prlimit64` `read` `sendfile` `statx` `unlinkat` |
| `cut` | `close` `fcntl` `getrandom` `openat` `pread64` `prlimit64` `read` |
| `date` | `close` `getrandom` `lseek` `openat` `pread64` `prlimit64` `read` `statx` |
| `dirname` | `getrandom` `pread64` `prlimit64` |
| `echo` | `getrandom` `pread64` `prlimit64` |
| `env` | `chdir` `close` `execve` `fchmodat` `fcntl` `getcwd` `getegid` `geteuid` `getgid` `getrandom` `getuid` `ioctl` `kill` `lseek` `openat` `pipe2` `pread64` `prlimit64` `read` `rt_sigaction` `rt_sigprocmask` `statx` `uname` `wait4` |
| `expand` | `close` `fcntl` `getrandom` `openat` `pread64` `prlimit64` `read` |
| `expr` | `getrandom` `pread64` `prlimit64` |
| `false` | only these two |
| `fold` | `close` `fcntl` `getrandom` `openat` `pread64` `prlimit64` `read` |
| `grep` | `close` `getdents64` `getrandom` `ioctl` `lseek` `openat` `pread64` `prlimit64` `read` `statx` |
| `groups` | `close` `getegid` `getgroups` `getrandom` `ioctl` `lseek` `openat` `pread64` `prlimit64` `read` |
| `head` | `close` `fadvise64` `fchmodat` `fcntl` `geteuid` `getgid` `getrandom` `getuid` `ioctl` `kill` `lseek` `openat` `pipe2` `pread64` `prlimit64` `read` `rt_sigaction` `rt_sigprocmask` `sendfile` `statx` `uname` `wait4` |
| `hostid` | `getrandom` `pread64` `prlimit64` `uname` |
| `id` | `close` `getegid` `geteuid` `getgid` `getgroups` `getrandom` `getuid` `ioctl` `lseek` `openat` `pread64` `prlimit64` `read` `statx` |
| `join` | `close` `fcntl` `getrandom` `openat` `pread64` `prlimit64` `read` |
| `link` | `getrandom` `linkat` `pread64` `prlimit64` |
| `ln` | `close` `fadvise64` `getcwd` `getdents64` `getrandom` `ioctl` `linkat` `openat` `pread64` `prlimit64` `read` `readlinkat` `renameat2` `rt_sigprocmask` `sendfile` `statx` `symlinkat` `unlinkat` |
| `logname` | `getrandom` `ioctl` `pread64` `prlimit64` |
| `ls` | `close` `getdents64` `getrandom` `ioctl` `listxattr` `llistxattr` `lseek` `openat` `pread64` `prlimit64` `read` `readlinkat` `rt_sigprocmask` `statx` `symlinkat` `uname` |
| `md5sum` | `close` `fcntl` `getrandom` `openat` `pread64` `prlimit64` `read` `splice` `statx` |
| `mkdir` | `close` `faccessat2` `fchmodat` `getdents64` `getrandom` `ioctl` `mkdirat` `openat` `pread64` `prlimit64` `read` `rt_sigprocmask` `statx` `symlinkat` |
| `mkfifo` | `close` `fchmodat` `getdents64` `getrandom` `ioctl` `mknodat` `openat` `pread64` `prlimit64` `read` |
| `mknod` | `fchmodat` `getrandom` `mknodat` `pread64` `prlimit64` |
| `mktemp` | `close` `getrandom` `ioctl` `mkdirat` `openat` `pread64` `prlimit64` `read` `statx` |
| `mv` | `close` `faccessat2` `fadvise64` `getdents64` `getegid` `geteuid` `getrandom` `ioctl` `linkat` `mkdirat` `openat` `pread64` `prlimit64` `read` `renameat2` `rt_sigprocmask` `sendfile` `splice` `statx` `symlinkat` |
| `nice` | `close` `execve` `fcntl` `geteuid` `getgid` `getpriority` `getrandom` `getuid` `ioctl` `kill` `lseek` `openat` `pipe2` `pread64` `prlimit64` `read` `rt_sigaction` `rt_sigprocmask` `setpriority` `uname` `wait4` |
| `nl` | `close` `fcntl` `getrandom` `openat` `pread64` `prlimit64` `read` |
| `nohup` | `close` `execve` `fadvise64` `fcntl` `getdents64` `getegid` `geteuid` `getgid` `getrandom` `getuid` `ioctl` `kill` `lseek` `openat` `pipe2` `pread64` `prlimit64` `read` `rt_sigaction` `rt_sigprocmask` `sendfile` `splice` `statx` `uname` `wait4` |
| `nproc` | `getrandom` `pread64` `prlimit64` |
| `numfmt` | `close` `fcntl` `getrandom` `openat` `pread64` `prlimit64` `read` |
| `paste` | `close` `fcntl` `getrandom` `openat` `pread64` `prlimit64` `read` |
| `pr` | `close` `fadvise64` `getrandom` `ioctl` `lseek` `openat` `pread64` `prlimit64` `read` `sendfile` `statx` |
| `printenv` | `close` `fcntl` `geteuid` `getgid` `getrandom` `getuid` `ioctl` `kill` `lseek` `openat` `pipe2` `pread64` `prlimit64` `read` `rt_sigaction` `rt_sigprocmask` `statx` `uname` `wait4` |
| `printf` | `close` `fcntl` `getegid` `geteuid` `getrandom` `ioctl` `linkat` `openat` `pread64` `prlimit64` `read` `rt_sigaction` `rt_sigprocmask` `statx` `symlinkat` |
| `pwd` | `close` `fcntl` `getcwd` `geteuid` `getgid` `getrandom` `getuid` `ioctl` `kill` `lseek` `mkdirat` `openat` `pipe2` `pread64` `prlimit64` `read` `rt_sigaction` `rt_sigprocmask` `statx` `symlinkat` `uname` `wait4` |
| `readlink` | `close` `fchmodat` `getcwd` `getrandom` `mkdirat` `openat` `pread64` `prlimit64` `read` `readlinkat` `rt_sigprocmask` `statx` `symlinkat` |
| `realpath` | `close` `fchmodat` `getcwd` `getrandom` `mkdirat` `openat` `pread64` `prlimit64` `read` `readlinkat` `rt_sigprocmask` `statx` `symlinkat` |
| `rm` | `close` `faccessat2` `fchmodat` `getdents64` `getrandom` `ioctl` `mkdirat` `mknodat` `openat` `pread64` `prlimit64` `read` `rt_sigprocmask` `statx` `symlinkat` `unlinkat` |
| `rmdir` | `close` `fchmodat` `getdents64` `getrandom` `ioctl` `mkdirat` `openat` `pread64` `prlimit64` `read` `rt_sigprocmask` `statx` `symlinkat` `unlinkat` |
| `seq` | `close` `getrandom` `lseek` `openat` `pread64` `prlimit64` `read` `statx` |
| `shuf` | `close` `fadvise64` `getrandom` `lseek` `openat` `pread64` `prlimit64` `read` `sendfile` `statx` |
| `sleep` | `clock_nanosleep` `getrandom` `pread64` `prlimit64` |
| `sort` | `close` `faccessat2` `fadvise64` `fchmodat` `fcntl` `ftruncate` `getrandom` `lseek` `openat` `pread64` `prlimit64` `read` `rt_sigaction` `rt_sigprocmask` `sendfile` `statx` `sysinfo` |
| `split` | `close` `copy_file_range` `dup3` `fadvise64` `fcntl` `ftruncate` `getdents64` `getegid` `geteuid` `getgid` `getrandom` `getuid` `ioctl` `kill` `lseek` `mkdirat` `openat` `pipe2` `pread64` `prlimit64` `read` `rt_sigaction` `rt_sigprocmask` `sendfile` `splice` `statx` `symlinkat` `uname` `wait4` |
| `sum` | `close` `fcntl` `getegid` `geteuid` `getrandom` `ioctl` `openat` `pread64` `prlimit64` `read` `rt_sigprocmask` `statx` |
| `sync` | `close` `fchmodat` `fdatasync` `fsync` `getrandom` `mkdirat` `mknodat` `openat` `pread64` `prlimit64` `read` `statx` `sync` `syncfs` |
| `tac` | `close` `fcntl` `getrandom` `lseek` `openat` `pread64` `prlimit64` `read` `statx` |
| `tail` | `close` `fadvise64` `fcntl` `geteuid` `getgid` `getrandom` `getuid` `inotify_add_watch` `inotify_init1` `ioctl` `kill` `lseek` `mkdirat` `openat` `pipe2` `pread64` `prlimit64` `read` `rt_sigaction` `rt_sigprocmask` `sendfile` `statx` `uname` `wait4` |
| `tee` | `close` `fadvise64` `fcntl` `getrandom` `openat` `pread64` `prlimit64` `read` `rt_sigaction` `sendfile` `statx` |
| `test` | `close` `getrandom` `ioctl` `openat` `pread64` `prlimit64` `read` `rt_sigprocmask` `statx` `symlinkat` |
| `touch` | `close` `fchmodat` `fcntl` `getrandom` `lseek` `mkdirat` `openat` `pread64` `prlimit64` `read` `rt_sigprocmask` `statx` `symlinkat` `utimensat` |
| `tr` | `close` `fcntl` `getrandom` `openat` `pread64` `prlimit64` `read` `statx` |
| `true` | only these two |
| `truncate` | `close` `ftruncate` `getrandom` `openat` `pread64` `prlimit64` `read` `statx` |
| `tsort` | `close` `fcntl` `getrandom` `openat` `pread64` `prlimit64` `read` `statx` |
| `tty` | `close` `fcntl` `getrandom` `ioctl` `openat` `pread64` `prlimit64` `read` |
| `uname` | `getrandom` `pread64` `prlimit64` `uname` |
| `unexpand` | `close` `fcntl` `getrandom` `openat` `pread64` `prlimit64` `read` `statx` |
| `uniq` | `close` `fadvise64` `fcntl` `geteuid` `getgid` `getrandom` `getuid` `ioctl` `kill` `lseek` `openat` `pipe2` `pread64` `prlimit64` `read` `rt_sigaction` `rt_sigprocmask` `sendfile` `statx` `uname` `wait4` |
| `unlink` | `getrandom` `pread64` `prlimit64` `unlinkat` |
| `wc` | `close` `fadvise64` `fchmodat` `fcntl` `getrandom` `lseek` `openat` `pread64` `prlimit64` `read` `rt_sigaction` `rt_sigprocmask` `sendfile` `statx` |
| `whoami` | `close` `geteuid` `getrandom` `lseek` `openat` `pread64` `prlimit64` `read` |
| `yes` | `close` `fcntl` `geteuid` `getgid` `getrandom` `getuid` `ioctl` `kill` `lseek` `openat` `pipe2` `pread64` `prlimit64` `read` `rt_sigaction` `rt_sigprocmask` `statx` `uname` `wait4` |

The C library gives:

- users and groups: `getpwuid`, `getpwnam`, `getgrgid`, `getgrnam`, `getgrouplist`, `getlogin`, `ttyname_r`, `gethostid`
- languages: `newlocale`, `uselocale`, `freelocale`, `nl_langinfo_l`, `strcoll_l`, `strxfrm_l`, `wcwidth`, `wctype_l`,
  `iswctype_l`, `iswprint_l`, `iswspace_l`, `towupper_l`, `towlower_l`, `fnmatch`
- times: `clock_gettime`, `tzset`, `localtime_r`, `mktime`, `strftime_l`
- processes and threads: `fork`, `poll`, `pthread_create`, `pthread_join`, `sched_getaffinity`
- facts and variables: `getauxval`, `sysconf`, `getenv`, `setenv`, `unsetenv`, `strerror`
- memory: `memchr`, `memrchr`, `memmem`, `memcmp`, `memcpy`, `memmove`
