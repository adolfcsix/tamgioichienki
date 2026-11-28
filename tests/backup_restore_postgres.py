"""Restore a disposable, quiescent CI database to a fresh isolated database; compare all public rows."""
import argparse, hashlib, os, re, secrets, shutil, subprocess, tempfile
from pathlib import Path


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--isolated-db', action='store_true', required=True)
    ap.parse_args()
    # Deliberately restricted to the disposable CI identity and loopback endpoint.
    match=re.fullmatch(r'jdbc:postgresql://127\.0\.0\.1:(\d+)/mmorpg_test',os.getenv('MMORPG_DB_URL',''))
    if not match or os.getenv('MMORPG_DB_USER')!='mmorpg_test' or not os.getenv('MMORPG_DB_PASSWORD'):
        raise SystemExit('NOT RUN: requires disposable loopback mmorpg_test database and role')
    for name in ('psql','pg_dump','pg_restore','createdb','dropdb'):
        if not shutil.which(name):raise SystemExit('NOT RUN: missing '+name)
    env=dict(os.environ,PGHOST='127.0.0.1',PGPORT=match[1],PGUSER='mmorpg_test',PGPASSWORD=os.environ['MMORPG_DB_PASSWORD'],PGCONNECT_TIMEOUT='5',PGSSLMODE='disable')
    source='mmorpg_test';target='mmorpg_restore_'+secrets.token_hex(8)
    def call(args, capture=False):
        return subprocess.run(args,env=env,check=True,timeout=120,text=True,stdout=subprocess.PIPE if capture else None).stdout
    def query(db,sql):return call(['psql','-X','-A','-t','-v','ON_ERROR_STOP=1','-d',db,'-c',sql],True).strip()
    def snapshot(db):
        tables=query(db,"SELECT tablename FROM pg_tables WHERE schemaname='public' ORDER BY tablename").splitlines()
        assert {'accounts','characters'}<=set(tables),'missing game tables'
        result={}
        for table in tables:
            if not re.fullmatch(r'[a-z_][a-z0-9_]*',table):raise ValueError('unexpected fixture table')
            # Compare a deterministic multiset of canonical row digests, including private fields without printing them.
            rows=query(db,f'SELECT md5(to_jsonb(t)::text) FROM public."{table}" t ORDER BY 1').splitlines()
            result[table]=(len(rows),hashlib.sha256('\n'.join(rows).encode()).hexdigest())
        assert result['accounts'][0]>0 and result['characters'][0]>0,'run seeded integration gates first'
        return result
    with tempfile.TemporaryDirectory() as tmp:
        dump=Path(tmp)/'game.dump';created=False
        before=snapshot(source)
        try:
            call(['pg_dump','--format=custom','--file',str(dump),'--dbname',source])
            checksum=hashlib.sha256(dump.read_bytes()).hexdigest()
            call(['pg_restore','--list',str(dump)],True)
            assert checksum==hashlib.sha256(dump.read_bytes()).hexdigest()
            call(['createdb','--maintenance-db',source,'--template','template0',target]);created=True
            call(['pg_restore','--exit-on-error','--single-transaction','--no-owner','--no-privileges','--dbname',target,str(dump)])
            assert before==snapshot(source),'source changed during drill; stop writers first'
            assert before==snapshot(target),'restored table row counts/digests differ'
            print(f'PASS isolated PostgreSQL dump/restore, {len(before)} tables, exact row digests, source unchanged')
        finally:
            if created:call(['dropdb','--maintenance-db',source,target])
if __name__=='__main__':main()
