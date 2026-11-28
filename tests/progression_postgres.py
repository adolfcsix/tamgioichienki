"""Real disposable PostgreSQL gate: migration defaults, atomic conflict, two JVMs and replay."""
import argparse, os, secrets, subprocess, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--isolated-db',action='store_true',required=True)
parser.parse_args()
keys=('MMORPG_DB_URL','MMORPG_DB_USER','MMORPG_DB_PASSWORD','MMORPG_JDBC_JAR')
if not all(os.getenv(k) for k in keys):raise SystemExit('NOT RUN: PostgreSQL credentials and JDBC required')
jar=Path(os.environ['MMORPG_JDBC_JAR']).resolve()
if not jar.is_file():raise SystemExit('NOT RUN: JDBC jar missing')
env=dict(os.environ,PROGRESSION_TEST_PASSWORD=secrets.token_urlsafe(20));name='PG'+secrets.token_hex(5)
with tempfile.TemporaryDirectory() as build:
    subprocess.run(['javac','-encoding','UTF-8','-d',build,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/ProgressionPostgresGate.java')],check=True)
    for phase in ('write','read'):
        subprocess.run(['java','-cp',os.pathsep.join((build,str(jar))),'ProgressionPostgresGate','--isolated-db',phase,name],env=env,cwd=ROOT,check=True,timeout=90)
