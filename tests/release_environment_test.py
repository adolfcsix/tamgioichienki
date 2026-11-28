"""Preflight and Godot source isolation policy. No real Godot or DB claim."""
import importlib.util
import tempfile
import re
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
def module(name):
    spec=importlib.util.spec_from_file_location(name, ROOT/'scripts'/f'{name}.py')
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
signoff=module('final_signoff');runtime=module('verify_runtime')

class ReleaseEnvironment(unittest.TestCase):
    def test_versions(self):
        def probe(cmd, env=None):
            if cmd[1:] == ['-c','import PIL']: return True, ''
            return True, {'java':'openjdk version "17.0.1"','javac':'javac 17.0.1','godot':'4.5.stable'}[cmd[0]]
        with patch.object(signoff,'probe',side_effect=probe):
            result=signoff.preflight({},False,'godot',which=lambda n:n)
        self.assertFalse(result['java'][0]);self.assertFalse(result['godot'][0])
    def test_database_identity_and_readonly(self):
        with tempfile.TemporaryDirectory() as tmp:
            jar=Path(tmp)/'driver.jar';jar.touch()
            env={'MMORPG_DB_URL':'jdbc:postgresql://127.0.0.1:55432/mmorpg_test','MMORPG_DB_USER':'mmorpg_test','MMORPG_DB_PASSWORD':'test-secret','MMORPG_JDBC_JAR':str(jar),'PGHOST':'wrong-host'}
            for reply, expected in [('mmorpg_test|mmorpg_test|160005|t',True),('mmorpg_test|mmorpg_test|160005|f',False),('game|mmorpg_test|160005|t',False),('mmorpg_test|mmorpg_test|150005|t',False),('',False)]:
                def probe(cmd, env=None):
                    if cmd[0]=='psql':
                        self.assertEqual(env['PGHOST'],'127.0.0.1');self.assertEqual(env['PGPORT'],'55432');self.assertIn('read_only=on',env['PGOPTIONS']);self.assertNotIn('test-secret',cmd)
                        return bool(reply), reply
                    if cmd[1:] == ['-c','import PIL']: return True, ''
                    return True, {'java':'openjdk version "21.0.1"','javac':'javac 21.0.1','godot':'4.5.stable'}[cmd[0]]
                with patch.object(signoff,'probe',side_effect=probe):
                    result=signoff.preflight(env,True,'godot',which=lambda n:n)
                self.assertEqual(result['postgres'][0],expected)
                self.assertTrue(result['godot'][0])
    def test_godot_guest_environment_isolated(self):
        source={"MMORPG_DB_URL":"jdbc:production", "MMORPG_DB_USER":"owner", "MMORPG_DB_PASSWORD":"secret", "MMORPG_DB_EXTRA":"x", "MMORPG_JDBC_JAR":"driver.jar", "MMORPG_HEALTH_FILE":"live.ready", "PATH":"/bin", "LANG":"C.UTF-8"}
        snapshot=source.copy()
        self.assertEqual(runtime.guest_environment(source),{"PATH":"/bin", "LANG":"C.UTF-8"})
        self.assertEqual(source,snapshot)
    def test_godot_user_directories_isolated(self):
        keys = ('HOME','USERPROFILE','XDG_DATA_HOME','XDG_CONFIG_HOME','XDG_CACHE_HOME','XDG_STATE_HOME','APPDATA','LOCALAPPDATA')
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); original=root/'original'; original.mkdir()
            sentinel=original/'visual_preferences.cfg';sentinel.write_text('existing player settings')
            source={key:str(original) for key in keys}
            source.update(PATH='/bin',MMORPG_DB_PASSWORD='secret',MMORPG_HEALTH_FILE='live.ready', appdata=str(original), mmorpg_db_url='jdbc:live')
            snapshot=source.copy(); scratch=root/'scratch'
            env=runtime.godot_environment(source,scratch)
            for key in keys:
                path=Path(env[key]);self.assertTrue(path.is_dir());self.assertTrue(path.is_relative_to(scratch))
                (path/'visual_preferences.cfg').write_text('smoke settings')
            self.assertEqual(source,snapshot);self.assertEqual(sentinel.read_text(),'existing player settings')
            self.assertEqual(env['PATH'],'/bin');self.assertNotIn('MMORPG_DB_PASSWORD',env);self.assertNotIn('MMORPG_HEALTH_FILE',env);self.assertNotIn('appdata',env);self.assertNotIn('mmorpg_db_url',env)
    def test_runtime_markers_complete_and_exact(self):
        markers=re.findall(r'print\("(PASS Godot [^\"]+)"\)',(ROOT/'client/tests/runtime_smoke.gd').read_text())
        self.assertEqual(tuple(markers),runtime.RUNTIME_MARKERS)
        self.assertEqual(len(set(markers)),36)
        runtime.require_markers('\n'.join(markers),runtime.RUNTIME_MARKERS)
        for missing in markers:
            with self.subTest(missing=missing),self.assertRaisesRegex(RuntimeError,'Missing smoke evidence'):
                runtime.require_markers('\n'.join(m if m!=missing else 'unexpected '+m for m in markers),runtime.RUNTIME_MARKERS)
    def test_godot_generated_files_are_isolated(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'client').mkdir();(root/'client'/'main.gd').write_text('original')
            def verify(client):
                self.assertNotEqual(client,root/'client');(client/'main.gd.uid').write_text('generated');(client/'main.gd').write_text('mutated');return 0
            with patch.object(runtime,'ROOT',root),patch.object(runtime,'verify',side_effect=verify):self.assertEqual(runtime.main(),0)
            self.assertFalse((root/'client'/'main.gd.uid').exists());self.assertEqual((root/'client'/'main.gd').read_text(),'original')
if __name__=='__main__':unittest.main(verbosity=2)
