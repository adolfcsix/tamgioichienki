"""Opt-in real PostgreSQL frontier expedition gate. Creates test accounts on a disposable DB."""
import argparse, os, subprocess, tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--isolated-db',action='store_true',required=True)
parser.parse_args()
keys=('MMORPG_DB_URL','MMORPG_DB_USER','MMORPG_DB_PASSWORD','MMORPG_JDBC_JAR')
if not all(os.getenv(k) for k in keys):raise SystemExit('NOT RUN: PostgreSQL credentials and JDBC required')
jar=Path(os.environ['MMORPG_JDBC_JAR']).resolve()
if not jar.is_file():raise SystemExit('NOT RUN: JDBC jar missing')
with tempfile.TemporaryDirectory() as build:
    subprocess.run(['javac','-encoding','UTF-8','-d',build,*map(str,(root/'server/src').glob('*.java')),str(root/'tests/FrontierBossPostgresGate.java')],check=True)
    subprocess.run(['java','-ea','-cp',os.pathsep.join((build,str(jar))),'FrontierBossPostgresGate','--isolated-db'],cwd=root,check=True,timeout=90)
