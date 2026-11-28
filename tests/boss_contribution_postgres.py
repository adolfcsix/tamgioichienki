"""Opt-in real database gate; creates two test accounts, never drops tables."""
from pathlib import Path
import os, subprocess, tempfile
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as build:
    subprocess.run(['javac','-encoding','UTF-8','-d',build,*map(str,(root/'server/src').glob('*.java')),str(root/'tests/BossContributionPostgresGate.java')],check=True)
    if not all(os.getenv(k) for k in ('MMORPG_DB_URL','MMORPG_DB_USER','MMORPG_DB_PASSWORD','MMORPG_JDBC_JAR')):raise SystemExit('NOT RUN: isolated PostgreSQL and JDBC required (gate compiled)')
    jar=Path(os.environ['MMORPG_JDBC_JAR']).resolve()
    if not jar.is_file():raise SystemExit('NOT RUN: missing JDBC jar (gate compiled)')
    result=subprocess.run(['java','-ea','-cp',os.pathsep.join((build,str(jar))),'BossContributionPostgresGate'],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=90)
    print(result.stdout,flush=True)
    result.check_returncode()
    for marker in ('PASS real PostgreSQL second-row version conflict rolls back first-row reward','PASS real PostgreSQL successful batch commits both rewards exactly once','PASS real PostgreSQL stale batch replay rejected'):
        if marker not in result.stdout:raise RuntimeError('Missing PostgreSQL gate evidence: '+marker)
