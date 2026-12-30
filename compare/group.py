"""Starts a program so that nothing of it is left behind."""

import os
import signal
import subprocess


def run(words, given=None, limit=60, **more):
    """Like subprocess.run, but whatever the program started ends with it, also when the time is over."""
    if given is None:
        more["stdin"] = subprocess.DEVNULL
    else:
        more["stdin"] = subprocess.PIPE
    child = subprocess.Popen(words, start_new_session=True, **more)
    try:
        output, errors = child.communicate(given, limit)
    finally:
        try:
            os.killpg(child.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        child.wait()
    return subprocess.CompletedProcess(words, child.returncode, output, errors)
