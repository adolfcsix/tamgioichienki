"""Offline art regression on a disposable source copy; never certifies Godot runtime."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SUITES = (
    'assets', 'hero_form_silhouettes', 'regional_hero_art', 'regional_animation_art',
    'companion_growth_art', 'regional_monster_art', 'deep_monster_art',
    'boss_masterwork_art', 'item_masterwork_art', 'wearable_masterwork_art',
    'cosmetic_masterwork_art', 'regional_world_art', 'frontier_art',
    'frontier_terrain_art', 'neutral_hub_art', 'environment_art',
    'deep_world_masterwork_art', 'world_masterwork_art', 'regional_skill_vfx',
    'regional_form_vfx', 'combat_masterwork_vfx', 'advanced_combat_vfx',
    'cinematic_combat_vfx', 'combat_feedback', 'combat_reactions',
    'combat_presentation', 'visual_consistency', 'action_interface',
    'character_menu', 'classic_npc', 'classic_stats', 'classic_movement',
    'classic_hotbar', 'hud_masterwork', 'world_audio', 'render_visibility',
)


def hashes(root):
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob('*')) if p.is_file()}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--logs', type=Path, required=True)
    args = parser.parse_args(argv)
    logs = args.logs.resolve()
    if logs.exists(): parser.error('--logs must be a new directory')
    for name in ('client', 'server', 'tests', 'scripts', 'database', 'third_party', '.github'):
        if logs.is_relative_to(ROOT / name): parser.error('logs must be outside source trees')
    logs.mkdir(parents=True)
    env = {k:v for k,v in os.environ.items() if k != 'PYTHONOPTIMIZE' and not k.startswith('MMORPG_DB_')}
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    results = {}
    source_assets = hashes(ROOT / 'client/assets')
    with tempfile.TemporaryDirectory(prefix='mmorpg-art-') as tmp:
        work = Path(tmp) / 'project'
        shutil.copytree(ROOT, work, ignore=shutil.ignore_patterns('.godot', '__pycache__', 'build', 'runtime-evidence', 'evidence', '.git'))
        for name in SUITES:
            path = logs / (name + '.log')
            with path.open('w', encoding='utf-8') as out:
                try:
                    code = subprocess.run([sys.executable, str(work/'tests'/f'{name}.py')], cwd=work,
                                          env=env, stdout=out, stderr=subprocess.STDOUT, timeout=180).returncode
                except (OSError, subprocess.TimeoutExpired) as exc:
                    print(exc, file=out); code = 1
            content = path.read_text(encoding='utf-8', errors='replace')
            pass_lines = sum(line.startswith('PASS ') for line in content.splitlines())
            results[name] = {'status': 'PASS' if code == 0 and pass_lines else 'FAIL', 'pass_lines': pass_lines, 'log': path.name}
            print(f'{name}: {results[name]["status"]} ({pass_lines} PASS lines)', flush=True)
            if results[name]['status']=='FAIL':
                print(f'--- {name} failure log (tail) ---', flush=True)
                print('\n'.join(content.splitlines()[-35:]), flush=True)
        regenerated = hashes(work/'client/assets') == source_assets
    unchanged = hashes(ROOT/'client/assets') == source_assets
    passed = all(x['status']=='PASS' for x in results.values()) and regenerated and unchanged
    report = {'offline_pass':passed, 'godot_runtime':'NOT_RUN', 'source_assets_unchanged':unchanged,
              'regenerated_assets_match':regenerated, 'suite_count':len(results), 'suites':results}
    (logs/'art-signoff.json').write_text(json.dumps(report,indent=2)+'\n', encoding='utf-8')
    return 0 if passed else 1

if __name__ == '__main__': sys.exit(main())
