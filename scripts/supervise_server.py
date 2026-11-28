#!/usr/bin/env python3
"""Linux/POSIX local supervisor. Never replays a game command or a DB transaction."""
import argparse
import os
from pathlib import Path
import signal
import subprocess
import tempfile
import time


def log(message):
    print('SUPERVISOR ' + message, flush=True)


def terminate(child, grace):
    if child.poll() is not None:
        return False
    child.terminate()
    try:
        child.wait(timeout=grace)
        return False
    except subprocess.TimeoutExpired:
        log('SHUTDOWN_DEADLINE_EXCEEDED; uncommitted state may be lost')
        child.kill()
        child.wait()
        return True


def supervise(args):
    stopping = False
    def request_stop(signum, frame):
        nonlocal stopping
        stopping = True
    for sig in (signal.SIGTERM, signal.SIGINT):
        signal.signal(sig, request_stop)
    restarts = 0
    with tempfile.TemporaryDirectory(prefix='mmorpg-watchdog-') as tmp:
        while not stopping:
            # A unique file for every launch prevents stale readiness after restart.
            heartbeat = Path(tmp) / f'health-{restarts}'
            env = dict(os.environ, MMORPG_HEALTH_FILE=str(heartbeat))
            try:
                child = subprocess.Popen(args.command, env=env, start_new_session=True)
            except OSError:
                log('LAUNCH_FAILED')
                return 1
            log(f'START pid={child.pid} attempt={restarts+1}')
            last_seq = 0
            last_progress = time.monotonic()
            reason = 'EXIT'
            try:
                while not stopping and child.poll() is None:
                    now = time.monotonic()
                    try:
                        seq_text, status = heartbeat.read_text().split()
                        seq = int(seq_text)
                        if seq > last_seq and status in ('READY', 'DB_FENCED'):
                            if last_seq == 0 and status == 'READY':
                                log('READY')
                            last_seq, last_progress = seq, now
                            if status == 'DB_FENCED':
                                reason = status
                                break
                    except (OSError, ValueError):
                        pass
                    limit = args.health_timeout if last_seq else args.startup_timeout
                    if now-last_progress >= limit:
                        reason = 'HEARTBEAT_STALE' if last_seq else 'STARTUP_TIMEOUT'
                        break
                    time.sleep(.1)
            finally:
                forced = terminate(child, args.shutdown_timeout)
            if stopping:
                log('STOPPED requested=true forced=' + str(forced).lower())
                return 1 if forced else 0
            log(f'FAILURE reason={reason} exit={child.returncode}')
            if restarts >= args.max_restarts:
                log('RESTART_BUDGET_EXHAUSTED; manual recovery required')
                return 1
            restarts += 1
            delay = min(args.backoff * 2 ** (restarts-1), 30)
            log(f'RESTART delay={delay}s')
            until = time.monotonic()+delay
            while not stopping and time.monotonic()<until:
                time.sleep(.1)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--startup-timeout', type=float, default=30)
    parser.add_argument('--health-timeout', type=float, default=20)
    parser.add_argument('--shutdown-timeout', type=float, default=60)
    parser.add_argument('--max-restarts', type=int, default=3)
    parser.add_argument('--backoff', type=float, default=2)
    parser.add_argument('command', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.command[:1] == ['--']:
        args.command.pop(0)
    if os.name != 'posix':
        parser.error('POSIX signals required; run on Linux/WSL')
    if (not args.command or not 0 <= args.max_restarts <= 10 or
            not all(0 < x <= 600 for x in (args.startup_timeout, args.health_timeout,
                                           args.shutdown_timeout, args.backoff))):
        parser.error('invalid command or limits')
    raise SystemExit(supervise(args))


if __name__ == '__main__':
    main()
