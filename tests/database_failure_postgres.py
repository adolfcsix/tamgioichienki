"""Real disposable PostgreSQL lock failure, fail-closed sessions and repository restart."""
import argparse, os, subprocess, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--isolated-db', action='store_true', required=True)
p.parse_args()
keys = ('MMORPG_DB_URL','MMORPG_DB_USER','MMORPG_DB_PASSWORD','MMORPG_JDBC_JAR')
if not all(os.getenv(k) for k in keys): raise SystemExit('NOT RUN: PostgreSQL credentials and JDBC required')
jar = Path(os.environ['MMORPG_JDBC_JAR']).resolve()
if not jar.is_file(): raise SystemExit('NOT RUN: JDBC jar missing')
with tempfile.TemporaryDirectory() as build:
    subprocess.run(['javac','-encoding','UTF-8','-d',build,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/DatabaseFailurePostgresGate.java')],check=True)
    subprocess.run(['java','-cp',os.pathsep.join((build,str(jar))),'DatabaseFailurePostgresGate','--isolated-db'],cwd=ROOT,check=True,timeout=90)
