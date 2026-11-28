"""Run remaining automated BOSS-02C release gates; never treat NOT RUN as PASS."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--godot', help='Path to Godot 4 executable')
    parser.add_argument('--isolated-db', action='store_true', help='Confirm that MMORPG_DB_* points to a disposable test database; creates test accounts')
    args = parser.parse_args()
    cmd = [sys.executable, str(ROOT / 'scripts/verify_runtime.py')]
    if args.godot:
        cmd += ['--godot', args.godot]
    godot = subprocess.run(cmd, cwd=ROOT).returncode
    keys = ('MMORPG_DB_URL', 'MMORPG_DB_USER', 'MMORPG_DB_PASSWORD', 'MMORPG_JDBC_JAR')
    postgres = persistence = None
    if args.isolated_db and all(os.environ.get(k) for k in keys):
        postgres = subprocess.run([sys.executable, str(ROOT / 'tests/boss_contribution_postgres.py')], cwd=ROOT).returncode
        persistence = subprocess.run([sys.executable, str(ROOT / 'tests/postgres_integration.py')], cwd=ROOT).returncode
    else:
        print('NOT RUN: PostgreSQL requires --isolated-db and all four environment variables.', flush=True)
    print(f'Godot: {"PASS" if godot == 0 else "NOT ACCEPTED"}; PostgreSQL Boss: {"PASS" if postgres == 0 else "NOT ACCEPTED"}; PostgreSQL persistence: {"PASS" if persistence == 0 else "NOT ACCEPTED"}', flush=True)
    if godot == 0 and postgres == 0 and persistence == 0:
        print('Automated gates PASS. Manual two-client visual review remains mandatory.', flush=True)
        return 0
    print('BOSS-02C release remains gated.', flush=True)
    return 1


if __name__ == '__main__':
    sys.exit(main())
