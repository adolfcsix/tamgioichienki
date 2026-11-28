"""Start a disposable, loopback-only Guest playtest. Not a release acceptance gate."""
import argparse
from contextlib import ExitStack
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time

from verify_runtime import godot_environment, guest_environment

ROOT = Path(__file__).resolve().parents[1]
PORT = 19190
READY = f'Game server listening on localhost:{PORT}'


def local_environment(source):
    # Also strip JVM injection variables so inherited options cannot change
    # the default capacity or add JVM agents to this disposable run.
    return {k: v for k, v in guest_environment(source).items()
            if k.upper() not in ('JAVA_TOOL_OPTIONS', '_JAVA_OPTIONS', 'JDK_JAVA_OPTIONS', 'CLASSPATH')}


def verify_tools(godot, env):
    paths = [shutil.which(name) if name else None for name in ('java', 'javac', godot)]
    for path, label in zip(paths, ('Java 21', 'javac 21', 'Godot 4')):
        if not path:
            raise RuntimeError(f'Missing {label}; install it or specify --godot')
    for path, flag, pattern in zip(paths, ('-version', '-version', '--version'),
                                   (r'version "21(?:[.\-+]|\")', r'javac 21(?:[.\-+]|$)', r'^4\.')):
        result = subprocess.run([path, flag], env=env, capture_output=True, text=True,
                                errors='replace', timeout=15)
        version = (result.stdout + '\n' + result.stderr).strip()
        if result.returncode or not re.search(pattern, version):
            raise RuntimeError(f'Unsupported executable: {path}; requires JDK 21 and Godot 4')
    return tuple(str(Path(p).resolve()) for p in paths)


def check_port():
    # Never attach to or terminate a previously running game server.
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        try:
            sock.bind(('127.0.0.1', PORT))
        except OSError as exc:
            raise RuntimeError(f'Local port {PORT} is unavailable; stop your own server first') from exc


def wait_ready(server, logfile, timeout=30):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if server.poll() is not None:
            raise RuntimeError(f'Server exited during startup ({server.returncode}); inspect server.log')
        if READY in logfile.read_text(encoding='utf-8', errors='replace').splitlines():
            return
        time.sleep(.1)
    raise RuntimeError('Server startup timed out; inspect server.log')


def stop_owned(process):
    if process is None or process.poll() is not None:
        return
    try:
        process.terminate()
    except ProcessLookupError:
        process.wait()
        return
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=5)


def check_engine_log(path):
    output = path.read_text(encoding='utf-8', errors='replace')
    if any(marker in output for marker in ('SCRIPT ERROR:', 'Parse Error:', 'ERROR:')):
        raise RuntimeError(f'Godot reported errors; inspect {path.name}')


def watch_games(server, games):
    """One normal client exit leaves the other running; any failure stops the session."""
    while True:
        if server.poll() is not None:
            raise RuntimeError(f'Server stopped unexpectedly ({server.returncode})')
        running = False
        for index, game in enumerate(games, 1):
            code = game.poll()
            if code is None:
                running = True
            elif code:
                raise RuntimeError(f'Godot client {index} exited with code {code}; inspect client logs')
        if not running:
            return
        time.sleep(.25)


def run_playtest(godot, logs, clients=1):
    if clients not in (1, 2):
        raise ValueError('Expected one or two clients')
    env = local_environment(os.environ)
    with tempfile.TemporaryDirectory(prefix='mmorpg-playtest-') as tmp:
        scratch = Path(tmp)
        engine_env = godot_environment(env, scratch / 'user-1')
        java, javac, engine = verify_tools(godot, engine_env)
        check_port()
        build = scratch / 'build'; build.mkdir()
        with (logs / 'compile.log').open('w', encoding='utf-8') as out:
            subprocess.run([javac, '-encoding', 'UTF-8', '-d', str(build),
                            *map(str, sorted((ROOT / 'server/src').glob('*.java')))],
                           env=env, cwd=ROOT, stdout=out, stderr=subprocess.STDOUT,
                           timeout=120, check=True)
        prepared = []
        for index in range(1, clients + 1):
            suffix = '' if clients == 1 else f'-{index}'
            client = scratch / f'client-{index}'
            shutil.copytree(ROOT / 'client', client, ignore=shutil.ignore_patterns('.godot', '__pycache__'))
            isolated = godot_environment(env, scratch / f'user-{index}')
            import_log = logs / f'import{suffix}.log'
            with import_log.open('w', encoding='utf-8') as out:
                subprocess.run([engine, '--headless', '--path', str(client), '--editor', '--import', '--quit'],
                               env=isolated, stdout=out, stderr=subprocess.STDOUT, timeout=120, check=True)
            check_engine_log(import_log)
            prepared.append((client, isolated, logs / f'client{suffix}.log'))
        check_port()
        with ExitStack() as owned:
            sout = owned.enter_context((logs / 'server.log').open('w', encoding='utf-8'))
            server = subprocess.Popen([java, '-cp', str(build), 'Main', str(PORT)],
                                      env=env, cwd=ROOT, stdout=sout, stderr=subprocess.STDOUT)
            owned.callback(stop_owned, server)
            wait_ready(server, logs / 'server.log')
            games = []
            for client, isolated, logfile in prepared:
                gout = owned.enter_context(logfile.open('w', encoding='utf-8'))
                game = subprocess.Popen([engine, '--path', str(client)], env=isolated,
                                        stdout=gout, stderr=subprocess.STDOUT)
                owned.callback(stop_owned, game)
                games.append(game)
            print(f'Guest only: {clients} client(s). Use distinct temporary names, same race for shared map. Progress is not saved. Close all windows to stop.', flush=True)
            watch_games(server, games)
        for _, _, logfile in prepared:
            check_engine_log(logfile)
    print('Local session closed. Review logs; this is not automated or production approval.')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--godot', default=os.getenv('GODOT_BIN') or shutil.which('godot4') or shutil.which('godot'))
    parser.add_argument('--clients', type=int, choices=(1, 2), default=1, help='number of isolated game windows on the same Guest server')
    parser.add_argument('--logs', type=Path, required=True, help='new directory for playtest logs')
    args = parser.parse_args(argv)
    logs = args.logs.resolve()
    if any(logs.is_relative_to(ROOT / folder) for folder in ('client', 'server', 'database', 'tests', 'scripts', 'third_party', '.github')):
        parser.error('Logs must be outside source directories')
    try:
        logs.mkdir(parents=True, exist_ok=False)
    except OSError as exc:
        parser.error(f'Cannot create new log directory: {exc}')
    try:
        run_playtest(args.godot, logs, args.clients)
    except KeyboardInterrupt:
        print('Playtest interrupted; owned processes closed.', file=sys.stderr)
        return 130
    except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
        print(f'Playtest NOT completed: {exc}. Logs: {logs}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
