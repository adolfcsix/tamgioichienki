"""Run offline WORLD-02 preflight. Does not certify Godot or PostgreSQL."""
from pathlib import Path
import ast
import re
import subprocess
import tempfile

ROOT=Path(__file__).resolve().parents[1]

def main():
    source=(ROOT/'client/main.gd').read_text(encoding='utf-8')
    match=re.search(r'^const MAP_NAMES\s*=\s*(\[.*\])$',source,re.M)
    expected=['Làng Gió','Đồng Cỏ','Làng Rêu','Rừng Rêu','Làng Đá','Thung Lũng','Nhà Gió','Nhà Rêu','Nhà Đá','Hẻm Gió','Rừng Linh Mộc','Vực Tinh Thạch']
    if not match or ast.literal_eval(match.group(1))[:len(expected)]!=expected:
        raise RuntimeError('Existing client map IDs/names changed')
    print('PASS client map identity baseline',flush=True)
    with tempfile.TemporaryDirectory() as build:
        subprocess.run(['javac','-encoding','UTF-8','-d',build,*map(str,(ROOT/'server/src').glob('*.java')),str(ROOT/'tests/WorldExpansionBaselineTest.java')],check=True)
        subprocess.run(['java','-ea','-cp',build,'WorldExpansionBaselineTest'],check=True)
    print('Offline baseline only; runtime release gates remain separate.',flush=True)

if __name__=='__main__':
    main()
