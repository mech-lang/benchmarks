"""Serial native process measurement with explicit application settings.

The original controller in lean_run.py is pinned by historical qualifications.
This variant keeps the same clock boundary while allowing a per-program environment.
"""
import os
import signal
import subprocess
import threading
import time

from lean_run import ROOT, atom, now, sha


def one(command, stdin, directory, timeout, *, environment=None):
    directory.mkdir(parents=True, exist_ok=False)
    record = dict(command=[str(x) for x in command], started_utc=now(), stdin=str(stdin))
    event = threading.Event()
    child = [None]
    timed_out = [False]

    def watchdog():
        if not event.wait(timeout):
            timed_out[0] = True
            if child[0] is not None:
                try:
                    os.killpg(child[0], signal.SIGKILL)
                except ProcessLookupError:
                    pass

    watcher = threading.Thread(target=watchdog, daemon=True)
    watcher.start()
    try:
        with open(stdin, 'rb') as inp, (directory / 'stdout.bin').open('wb') as out, (directory / 'stderr.bin').open('wb') as err:
            started = time.perf_counter_ns()
            proc = subprocess.Popen(command, stdin=inp, stdout=out, stderr=err, cwd=ROOT,
                                    env={'PATH': '/usr/bin:/bin', 'LC_ALL': 'C', 'LANG': 'C', 'TZ': 'UTC', **(environment or {})}, start_new_session=True)
            child[0] = proc.pid
            pid, status, usage = os.wait4(proc.pid, 0)
            ended = time.perf_counter_ns()
            proc.returncode = os.waitstatus_to_exitcode(status)
        assert pid == proc.pid
        record.update(pid=pid, exit_code=proc.returncode, elapsed_seconds=(ended - started) / 1e9,
                      user_seconds=usage.ru_utime, system_seconds=usage.ru_stime,
                      maximum_rss_bytes=usage.ru_maxrss, timed_out=timed_out[0])
    finally:
        event.set()
        watcher.join()
    record['finished_utc'] = now()
    for stream in ['stdout', 'stderr']:
        p = directory / (stream + '.bin')
        record[stream] = dict(path=str(p), bytes=p.stat().st_size, sha256=sha(p))
    atom(directory / 'process.json', record)
    return record
