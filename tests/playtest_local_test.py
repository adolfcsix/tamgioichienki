"""Local launcher policy and real Guest startup/cleanup; no Godot simulation."""
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import playtest_local as launcher


class LauncherPolicy(unittest.TestCase):
    def test_environment_isolation(self):
        source = {'PATH': 'bin', 'MMORPG_DB_URL': 'jdbc:live', 'MMORPG_DB_USER': 'owner',
                  'MMORPG_DB_PASSWORD': 'secret', 'MMORPG_JDBC_JAR': 'driver.jar',
                  'MMORPG_HEALTH_FILE': 'live.ready', 'JAVA_TOOL_OPTIONS': '-Dmmorpg.maxPlayers=128',
                  '_JAVA_OPTIONS': '-javaagent:agent.jar', 'JDK_JAVA_OPTIONS': '-Dexample=1', 'CLASSPATH': 'external', 'mmorpg_db_url': 'lowercase-live', 'mmorpg_health_file': 'lowercase.ready'}
        saved = source.copy()
        self.assertEqual(launcher.local_environment(source), {'PATH': 'bin'})
        self.assertEqual(source, saved)

    def test_occupied_port_rejected(self):
        with socket.socket() as owner:
            owner.bind(('127.0.0.1', 0)); owner.listen()
            with patch.object(launcher, 'PORT', owner.getsockname()[1]):
                with self.assertRaisesRegex(RuntimeError, 'unavailable'):
                    launcher.check_port()
            self.assertNotEqual(owner.fileno(), -1)

    def test_existing_evidence_not_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            logs = Path(tmp) / 'existing'; logs.mkdir()
            sentinel = logs / 'client.log'; sentinel.write_text('original')
            with self.assertRaises(SystemExit) as error:
                launcher.main(['--logs', str(logs)])
            self.assertEqual(error.exception.code, 2)
            self.assertEqual(sentinel.read_text(), 'original')

    def test_missing_godot_refused_before_start(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(launcher.subprocess, 'Popen') as popen:
                rc = launcher.main(['--godot', str(Path(tmp) / 'missing-godot'), '--logs', str(Path(tmp) / 'logs')])
                self.assertEqual(rc, 1)
                popen.assert_not_called()

    def test_version_check_refuses_wrong_jdk(self):
        result = subprocess.CompletedProcess([], 0, '', 'openjdk version "17.0.1"')
        with patch.object(launcher.shutil, 'which', side_effect=lambda name: name), patch.object(launcher.subprocess, 'run', return_value=result):
            with self.assertRaisesRegex(RuntimeError, 'Unsupported executable'):
                launcher.verify_tools('godot', {})

    def test_startup_exit_and_timeout(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'server.log'; path.write_text('SNAPSHOT_WARMUP')
            from unittest.mock import Mock
            server = Mock(); server.poll.return_value = 1; server.returncode = 1
            with self.assertRaisesRegex(RuntimeError, 'exited'):
                launcher.wait_ready(server, path)
            server.poll.return_value = None
            with self.assertRaisesRegex(RuntimeError, 'timed out'):
                launcher.wait_ready(server, path, timeout=0)

    def test_two_client_watch_keeps_server_until_both_exit(self):
        server = Mock(); server.poll.return_value = None
        first = Mock(); first.poll.return_value = 0
        second = Mock(); second.poll.side_effect = [None, None, 0]
        with patch.object(launcher.time, 'sleep') as sleep:
            launcher.watch_games(server, [first, second])
        self.assertEqual(sleep.call_count, 2)
        self.assertEqual(server.poll.call_count, 3)

    def test_watch_reports_failed_client_or_server(self):
        server = Mock(); server.poll.return_value = None
        first = Mock(); first.poll.return_value = None
        second = Mock(); second.poll.return_value = 7
        with self.assertRaisesRegex(RuntimeError, 'client 2 exited'):
            launcher.watch_games(server, [first, second])
        server.poll.return_value = 1; server.returncode = 1
        with self.assertRaisesRegex(RuntimeError, 'Server stopped'):
            launcher.watch_games(server, [first, second])

    def test_two_client_isolation_and_partial_start_cleanup(self):
        # Mock only engine/process operations; verify actual copies and env paths.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); (root / 'client').mkdir(); (root / 'client' / 'main.gd').write_text('original')
            logs = root / 'logs'; logs.mkdir()
            server, first = Mock(), Mock()
            launched = []
            def popen(cmd, **kwargs):
                launched.append((cmd, kwargs['env']))
                if len(launched) == 3:
                    raise OSError('second engine failed')
                return server if len(launched) == 1 else first
            with patch.object(launcher, 'ROOT', root), patch.object(launcher, 'verify_tools', return_value=('java','javac','engine')), patch.object(launcher, 'check_port'), patch.object(launcher, 'wait_ready'), patch.object(launcher.subprocess, 'run'), patch.object(launcher.subprocess, 'Popen', side_effect=popen), patch.object(launcher, 'stop_owned') as stop:
                with self.assertRaisesRegex(OSError, 'second engine failed'):
                    launcher.run_playtest('engine', logs, 2)
            self.assertEqual([c.args[0] for c in stop.call_args_list], [first, server])
            self.assertNotEqual(launched[1][0][-1], launched[2][0][-1])
            for key in ('HOME','APPDATA','XDG_DATA_HOME'):
                self.assertNotEqual(launched[1][1][key], launched[2][1][key])
            self.assertTrue((logs/'import-1.log').exists())
            self.assertTrue((logs/'import-2.log').exists())
            self.assertTrue((logs/'client-1.log').exists())
            self.assertTrue((logs/'client-2.log').exists())
            self.assertEqual((root/'client'/'main.gd').read_text(),'original')


class RealGuestStartup(unittest.TestCase):
    def test_actual_java_guest_start_and_owned_shutdown(self):
        if not shutil.which('java') or not shutil.which('javac'):
            self.skipTest('JDK unavailable')
        env = launcher.local_environment(os.environ)
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp); build = work / 'build'; build.mkdir()
            # Select a fresh test port instead of interfering with the real local game.
            with socket.socket() as sock:
                sock.bind(('127.0.0.1', 0)); port = sock.getsockname()[1]
            subprocess.run(['javac', '-encoding', 'UTF-8', '-d', str(build), *map(str, sorted((ROOT/'server/src').glob('*.java')))],
                           env=env, check=True, timeout=120)
            path = work / 'server.log'
            sentinel = work / 'live.ready'; sentinel.write_text('untouched')
            env.update(MMORPG_DB_URL='jdbc:invalid', MMORPG_HEALTH_FILE=str(sentinel), JAVA_TOOL_OPTIONS='invalid')
            with path.open('w', encoding='utf-8') as out:
                server = subprocess.Popen(['java', '-cp', str(build), 'Main', str(port)],
                                          env=launcher.local_environment(env), cwd=ROOT, stdout=out, stderr=subprocess.STDOUT)
                try:
                    with patch.object(launcher, 'READY', f'Game server listening on localhost:{port}'):
                        launcher.wait_ready(server, path)
                    from integration import Client
                    a = Client(port, 'LauncherA', 0)
                    try:
                        a.wait(bool)
                        b = Client(port, 'LauncherB', 0)
                        try:
                            a.wait(lambda s: len(s.get('players', [])) == 2)
                            b.wait(lambda s: len(s.get('players', [])) == 2)
                            self.assertNotEqual(a.state['id'], b.state['id'])
                            b.send('ZONE|2')
                            b.wait(lambda s: s.get('zone') == 2)
                            a.wait(lambda s: len(s.get('players', [])) == 1)
                        finally:
                            b.close()
                        a.send('PING'); a.wait(lambda _: any(l.startswith('PONG') for l in a.lines))
                        self.assertIsNone(server.poll())
                    finally:
                        a.close()
                finally:
                    launcher.stop_owned(server)
            self.assertIsNotNone(server.poll())
            self.assertEqual(sentinel.read_text(), 'untouched')
            if os.name == 'posix':
                self.assertIn('SHUTDOWN_COMPLETE checkpoint=OK', path.read_text())


if __name__ == '__main__':
    unittest.main(verbosity=2)
