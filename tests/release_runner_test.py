"""Test release gate policy with mock child exit codes; NOT runtime acceptance."""
from pathlib import Path
import importlib.util
import os
import sys
import unittest
from unittest.mock import patch
from types import SimpleNamespace

path=Path(__file__).resolve().parents[1]/'scripts/verify_boss_release.py'
spec=importlib.util.spec_from_file_location('release_gate',path)
gate=importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)

class ReleasePolicy(unittest.TestCase):
    def run_gate(self, codes, isolated=True, configured=True):
        args=['verify_boss_release.py']+(['--isolated-db'] if isolated else [])
        env={k:'test-placeholder' for k in ('MMORPG_DB_URL','MMORPG_DB_USER','MMORPG_DB_PASSWORD','MMORPG_JDBC_JAR')} if configured else {}
        with patch.object(sys,'argv',args),patch.dict(os.environ,env,clear=True),patch.object(gate.subprocess,'run',side_effect=[SimpleNamespace(returncode=c) for c in codes]) as runner:
            result=gate.main()
            return result,runner.call_count
    def test_all_required(self):
        self.assertEqual(self.run_gate([0,0,0]),(0,3))
    def test_each_failure_blocks(self):
        for codes in ([2,0,0],[0,1,0],[0,0,1]):
            with self.subTest(codes=codes):self.assertEqual(self.run_gate(codes),(1,3))
    def test_missing_opt_in(self):
        self.assertEqual(self.run_gate([0],isolated=False),(1,1))
    def test_missing_db_env(self):
        self.assertEqual(self.run_gate([0],configured=False),(1,1))

if __name__=='__main__':
    unittest.main(verbosity=2)
