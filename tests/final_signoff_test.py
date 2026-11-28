"""Policy-only tests. Mocked child exits do not constitute runtime acceptance."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

spec=importlib.util.spec_from_file_location('final_signoff',Path(__file__).resolve().parents[1]/'scripts/final_signoff.py')
gate=importlib.util.module_from_spec(spec);spec.loader.exec_module(gate)

class FinalSignoffPolicy(unittest.TestCase):
    def scenario(self, execute=False, blocked=False, failed=False, changed=False):
        with tempfile.TemporaryDirectory() as tmp:
            logs=Path(tmp)/'evidence'; calls=[]
            availability={name:(not blocked or name=='java','missing prerequisite' if blocked and name!='java' else '') for name in ('java','postgres','godot','supervisor','art')}
            def child(cmd,**kwargs):
                if (logs/'signoff.json').exists():
                    self.assertFalse(json.loads((logs/'signoff.json').read_text())['automated_pass'])
                calls.append(cmd)
                return SimpleNamespace(returncode=1 if failed and len(calls)==1 else 0)
            with patch.object(gate,'preflight',return_value=availability),patch.object(gate,'fingerprint',side_effect=['a']+(['b']*100 if changed else ['a']*100)),patch.object(gate.subprocess,'run',side_effect=child),contextlib.redirect_stdout(io.StringIO()):
                rc=gate.main(['--logs',str(logs)]+(['--execute'] if execute else []))
            return rc,json.loads((logs/'signoff.json').read_text()),calls
    def test_preflight_never_passes(self):
        rc,result,calls=self.scenario(blocked=True)
        self.assertEqual((rc,calls),(1,[])); self.assertFalse(result['automated_pass']);self.assertEqual(result['gates']['godot']['status'],'BLOCKED')
    def test_complete_mock_execution_only(self):
        rc,result,calls=self.scenario(execute=True)
        self.assertEqual(rc,0);self.assertTrue(result['automated_pass']);self.assertFalse(result['production_approved']);self.assertTrue(result['run_complete'])
        self.assertIn('art-offline',result['gates']); self.assertTrue(any('scripts/verify_art_release.py' in c for c in calls))
        self.assertEqual(sum('1800' in command for command in calls),9) # four workloads, four strict gates, one account soak
    def test_failure_and_source_change_block(self):
        for kwargs in ({'failed':True},{'changed':True},{'blocked':True}):
            with self.subTest(kwargs=kwargs):
                rc,result,_=self.scenario(execute=True,**kwargs);self.assertEqual(rc,1);self.assertFalse(result['automated_pass'])
    def test_disposable_db_opt_in(self):
        r=gate.preflight({},False,None,which=lambda _: '/mock')
        self.assertFalse(r['postgres'][0]);self.assertFalse(r['godot'][0])
        self.assertFalse(gate.preflight({},True,None,which=lambda _: '/mock')['postgres'][0])

if __name__=='__main__':unittest.main(verbosity=2)
