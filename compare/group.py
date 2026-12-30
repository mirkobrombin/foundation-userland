"""Starts a program so that nothing of it is left behind."""

import os
import signal
import subprocess
import threading
import time

# A program that writes without an end is stopped after so many bytes.
MOST = 1 << 25


def run(words, given=None, limit=60, **more):
    """Like subprocess.run, but whatever the program started ends with it, also when the time is over.

    When there is more than MOST bytes of output, the state is "too much" and only the first MOST bytes are kept."""
    more["stdin"] = subprocess.DEVNULL if given is None else subprocess.PIPE
    child = subprocess.Popen(words, start_new_session=True, **more)
    full = []

    def stop():
        try:
            os.killpg(child.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass

    def read(pipe, parts):
        count = 0
        while part := pipe.read1(1 << 16):
            parts.append(part)
            count += len(part)
            if count >= MOST:
                full.append(True)
                stop()
                break

    def feed():
        try:
            child.stdin.write(given)
            child.stdin.close()
        except BrokenPipeError:
            pass

    output, errors = [], []
    workers = [threading.Thread(target=read, args=pair, daemon=True) for pair in ((child.stdout, output), (child.stderr, errors)) if pair[0]]
    if given is not None:
        workers.append(threading.Thread(target=feed, daemon=True))
    end = time.monotonic() + limit
    try:
        for worker in workers:
            worker.start()
        for worker in workers:
            worker.join(max(0, end - time.monotonic()))
            if worker.is_alive():
                raise subprocess.TimeoutExpired(words, limit)
        child.wait(max(0.01, end - time.monotonic()))
    finally:
        stop()
        child.wait()
        for worker in workers:
            worker.join(5)
        for pipe in (child.stdin, child.stdout, child.stderr):
            try:
                if pipe:
                    pipe.close()
            except BrokenPipeError:
                pass
    kept = [b"".join(parts)[:MOST] if pipe else None for parts, pipe in ((output, child.stdout), (errors, child.stderr))]
    return subprocess.CompletedProcess(words, "too much" if full else child.returncode, *kept)
