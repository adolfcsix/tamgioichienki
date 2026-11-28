"""P0 gate runner. Requires real Godot 4 executable and JDK 21. No fake pass."""
import argparse, os, pathlib, shutil, socket, subprocess, tempfile, time, sys
ROOT=pathlib.Path(__file__).resolve().parents[1]

def guest_environment(env):
    # A standalone smoke run must not overwrite a live supervisor heartbeat or inherit DB credentials.
    return {k:v for k,v in env.items() if not k.upper().startswith("MMORPG_DB_") and k.upper() not in ("MMORPG_JDBC_JAR", "MMORPG_HEALTH_FILE")}

# Every explicit marker in the shipped two-client scenario is required, including
# item/gear, storage and companion checks added during the art expansion.
RUNTIME_MARKERS = (
    'PASS Godot scene, login and two-client snapshot',
    'PASS Godot item icon mapping across 39 IDs and three qualities',
    'PASS Godot world navigation and modal isolation',
    'PASS Godot native combat atlas imports',
    'PASS Godot regional hero paired atlas selection',
    'PASS Godot wearable finish atlas imports',
    'PASS Godot cosmetic mantle atlas import',
    'PASS Godot boss phase and ground slam imports',
    'PASS Godot native uppercut timeline import and bounds',
    'PASS Godot native cast atlas and confirmed FX selection',
    'PASS Godot native player atlas and clip selection',
    'PASS Godot combo FX parser',
    'PASS Godot combat art atlas and pose selection',
    'PASS Godot articulated hero and gear atlas import',
    'PASS Godot elevated mob position and FX parser',
    'PASS Godot elite atlas import and dimensions',
    'PASS Godot licensed combat model atlas mapping',
    'PASS Godot companion and PixelFX atlas import and healing parser',
    'PASS Godot companion equipment atlas and locked controls',
    'PASS Godot growth atlas imports',
    'PASS Godot licensed model atlas import and dimensions',
    'PASS Godot native character atlas import',
    'PASS Godot companion orb and legacy PETFX parser',
    'PASS Godot transformation imports and locked UI',
    'PASS Godot fusion imports and button layout',
    'PASS Godot HUD transition, terrain geometry and details toggle',
    'PASS Godot warehouse UI deposit/withdraw',
    'PASS Godot journal and private home transition',
    'PASS Godot merchant UI sale and purchase',
    'PASS Godot progression journal locked contract and title',
    'PASS Godot optional quest tab and acceptance',
    'PASS Godot forge inventory and bean gating',
    'PASS Godot zone isolation',
    'PASS Godot pending resume preserves retry token',
    'PASS Godot reconnect',
    'PASS Godot bounded pending resume auto retry',
)

def require_markers(output, markers):
    lines = set(line.strip() for line in output.splitlines())
    missing = [marker for marker in markers if marker not in lines]
    if missing:
        raise RuntimeError('Missing smoke evidence: ' + '; '.join(missing))

def godot_environment(env, scratch):
    """Redirect Godot's OS-level user data/cache/config roots into this run."""
    directories = {'HOME':'home', 'USERPROFILE':'home',
                      'XDG_DATA_HOME':'data', 'XDG_CONFIG_HOME':'config',
                      'XDG_CACHE_HOME':'cache', 'XDG_STATE_HOME':'state',
                      'APPDATA':'roaming', 'LOCALAPPDATA':'local'}
    result = {k: v for k, v in guest_environment(env).items() if k.upper() not in directories}
    for key, name in directories.items():
        directory = scratch / name
        directory.mkdir(parents=True, exist_ok=True)
        result[key] = str(directory.resolve())
    return result

def main():
    with tempfile.TemporaryDirectory(prefix="mmorpg-godot-") as tmp:
        client = pathlib.Path(tmp) / "client"
        shutil.copytree(ROOT / "client", client, ignore=shutil.ignore_patterns(".godot", "__pycache__"))
        return verify(client)

def verify(client):
    ap=argparse.ArgumentParser();ap.add_argument('--godot',default=os.getenv('GODOT_BIN') or shutil.which('godot4') or shutil.which('godot'));args=ap.parse_args()
    if not args.godot or not shutil.which(args.godot):
        print('NOT RUN: Godot 4 executable missing');return 2
    if not shutil.which('javac') or not shutil.which('java'):
        print('NOT RUN: JDK missing');return 2
    engine_env = godot_environment(os.environ, client.parent / "godot-user")
    version=subprocess.run([args.godot,'--version'],capture_output=True,text=True,timeout=15,env=engine_env)
    if version.returncode or not version.stdout.strip().startswith('4.'):
        print('NOT RUN: requires Godot 4; detected '+version.stdout.strip());return 2
    print('Godot version: '+version.stdout.strip(),flush=True)
    def godot(*extra):
        cmd=[args.godot,'--headless','--path',str(client),*extra]
        p=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace',timeout=90,env=engine_env)
        print(p.stdout,flush=True)
        if p.returncode or any(x in p.stdout for x in ('SCRIPT ERROR:', 'Parse Error:', 'ERROR:')):
            raise RuntimeError(f'Godot gate failed: {p.returncode}')
        return p.stdout
    godot('--editor','--import','--quit')
    party=godot('--script','res://tests/party_smoke.gd')
    if 'PASS Godot party panel' not in party:raise RuntimeError('Missing party panel smoke evidence')
    vfx=godot('--script','res://tests/skill_vfx_smoke.gd')
    if 'PASS Godot regional skill VFX imports and fallback' not in vfx:raise RuntimeError('Missing skill VFX smoke evidence')
    cinematic=godot('--script','res://tests/boss_phase_vfx_smoke.gd')
    if 'PASS Godot cinematic combat phase lifecycle' not in cinematic:raise RuntimeError('Missing cinematic phase smoke evidence')
    feedback=godot('--script','res://tests/combat_feedback_smoke.gd')
    if 'PASS Godot combat feedback lifecycle and local impact' not in feedback:raise RuntimeError('Missing combat feedback smoke evidence')
    reactions=godot('--script','res://tests/combat_reactions_smoke.gd')
    if 'PASS Godot combat reactions lifecycle' not in reactions:raise RuntimeError('Missing combat reactions smoke evidence')
    presentation=godot('--script','res://tests/combat_presentation_smoke.gd')
    if 'PASS Godot combat presentation imports and hold lifecycle' not in presentation:raise RuntimeError('Missing combat presentation smoke evidence')
    visual=godot('--script','res://tests/visual_consistency_smoke.gd')
    if 'PASS Godot bounded HUD and portrait layout' not in visual:raise RuntimeError('Missing visual consistency smoke evidence')
    actions=godot('--script','res://tests/action_interface_smoke.gd')
    if 'PASS Godot combat action and inventory layout' not in actions:raise RuntimeError('Missing action interface smoke evidence')
    character=godot('--script','res://tests/character_menu_smoke.gd')
    if 'PASS Godot character menu page and equipped selection' not in character:raise RuntimeError('Missing character menu smoke evidence')
    npc=godot('--script','res://tests/classic_npc_smoke.gd')
    if 'PASS Godot classic NPC dialogue and role routing' not in npc:raise RuntimeError('Missing NPC smoke evidence')
    stats=godot('--script','res://tests/classic_stats_smoke.gd')
    if 'PASS Godot classic stats and training gates' not in stats:raise RuntimeError('Missing stats smoke evidence')
    movement=godot('--script','res://tests/classic_movement_smoke.gd')
    if 'PASS Godot classic movement ownership and modal cleanup' not in movement:raise RuntimeError('Missing movement smoke evidence')
    forms=godot('--script','res://tests/form_vfx_smoke.gd')
    if 'PASS Godot form VFX imports and snapshot lifecycle' not in forms:raise RuntimeError('Missing form VFX smoke evidence')
    motion=godot('--script','res://tests/native_motion_smoke.gd')
    if 'PASS Godot native motion state/atlas contract' not in motion:raise RuntimeError('Missing native motion smoke evidence')
    sweep=godot('--script','res://tests/boss_sweep_smoke.gd')
    if 'PASS Godot committed boss sweep origin and timing' not in sweep:raise RuntimeError('Missing boss sweep smoke evidence')
    scenery=godot('--script','res://tests/frontier_art_smoke.gd')
    if 'PASS Godot frontier scenery contract' not in scenery:raise RuntimeError('Missing frontier scenery smoke evidence')
    # Reserve a clean local test port; never connect smoke clients to someone else's server.
    with socket.socket() as check:check.bind(('127.0.0.1',19190))
    with tempfile.TemporaryDirectory() as build:
        subprocess.run(['javac','-encoding','UTF-8','-d',build,*map(str,(ROOT/'server/src').glob('*.java'))],check=True)
        env=guest_environment(os.environ)
        with tempfile.TemporaryFile(mode='w+t',encoding='utf-8') as log:
            server=subprocess.Popen(['java','-cp',build,'Main','19190'],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
            try:
                deadline=time.monotonic()+15
                while time.monotonic()<deadline:
                    if server.poll() is not None:raise RuntimeError('Java server failed')
                    log.seek(0)
                    if 'Game server listening on localhost:19190' in log.read().splitlines():break
                    time.sleep(.1)
                else:raise RuntimeError('Java server readiness timed out')
                result=godot('--script','res://tests/runtime_smoke.gd')
                require_markers(result, RUNTIME_MARKERS)
            finally:
                server.terminate()
                try:server.wait(timeout=5)
                except subprocess.TimeoutExpired:server.kill();server.wait()
    print('PASS Godot import and headless smoke. Visual, touch and export still separate.')
    return 0

if __name__=='__main__':sys.exit(main())
