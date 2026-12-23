"""Run independent preview browsers in pairs; keep every existing regression."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import subprocess
import os
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import sys

TESTS = [name + '_browser.py' for name in (
    'preview_balance', 'mobile_fullscreen', 'scenery', 'king_reactions',
    'reel_fit', 'reel_motion', 'reel_cue', 'circus_symbols', 'spin_press', 'circus_layout',
    'royal_lines', 'royal_grid', 'circus_payout', 'blast', 'bigwin_flight', 'circus_feedback', 'preview_motion', 'special_feedback',
    'powerups', 'coffer', 'shield_wallet', 'villain_dice', 'tony',
    'daily_reward', 'scratch_first_touch', 'circus_recharge',
)]

# Rough seconds on the GitHub runner, only to balance the shards. Unknown tests count as 30.
SECONDS = {
    'villain_dice': 175, 'special_feedback': 141, 'powerups': 108, 'tony': 83, 'bigwin_flight': 69,
    'preview_motion': 68, 'circus_payout': 54, 'blast': 100, 'daily_reward': 42, 'shield_wallet': 41, 'coffer': 45,
    'circus_recharge': 39, 'royal_lines': 25, 'royal_grid': 45, 'circus_layout': 34,
    'circus_feedback': 40, 'spin_press': 20, 'circus_symbols': 15, 'scenery': 12,
    'preview_balance': 11, 'reel_motion': 10, 'scratch_first_touch': 10, 'mobile_fullscreen': 4,
}

# These compare milliseconds between animations. A second browser on the same machine delays them.
SOLO = {'preview_motion_browser.py', 'spin_press_browser.py'}

def shard(index, count):
    """Every test lands in exactly one shard; longest first, always into the lightest shard."""
    weight = lambda name: SECONDS.get(name.removesuffix('_browser.py'), 30) * (2 if name in SOLO else 1)
    groups = [[] for _ in range(count)]
    for name in sorted(TESTS, key=lambda n: (-weight(n), n)):
        min(groups, key=lambda g: sum(map(weight, g))).append(name)
    return groups[index - 1]

def run(name):
    result = subprocess.run([sys.executable, 'tests/' + name], capture_output=True, text=True, timeout=480)
    Path('work').mkdir(exist_ok=True)
    Path('work/' + name + '.log').write_text(result.stdout + result.stderr)
    return name, result

args = sys.argv[1:]
if args and args[0].startswith('--shard='):
    index, count = map(int, args[0].split('=')[1].split('/'))
    if len(args) != 1 or not 1 <= index <= count:
        raise SystemExit('Use --shard=1/4 sozinho')
    selected = shard(index, count)
else:
    selected = args or TESTS
if os.environ.get('KING_RICO_LIST_TESTS'):
    print('\n'.join(selected))
    raise SystemExit
if set(selected) - set(TESTS):
    raise SystemExit('Unknown preview test')
server = None
if not os.environ.get('KING_RICO_TEST_URL'):
    class QuietHandler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory='dist', **kwargs)
        def log_message(self, *args):
            pass
    server = ThreadingHTTPServer(('127.0.0.1', 0), QuietHandler)
    os.environ['KING_RICO_TEST_URL'] = f'http://127.0.0.1:{server.server_port}'
    threading.Thread(target=server.serve_forever, daemon=True).start()
failed = False
for workers, group in ((1, [n for n in selected if n in SOLO]), (2, [n for n in selected if n not in SOLO])):
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for future in as_completed([pool.submit(run, name) for name in group]):
            try:
                name, result = future.result()
                print(f'{name}: ' + ('PASS' if result.returncode == 0 else 'FAIL'), flush=True)
                if result.returncode:
                    failed = True
                    print(result.stdout + result.stderr, flush=True)
            except Exception as error:
                failed = True
                print(str(error), flush=True)
if server:
    server.shutdown()
sys.exit(1 if failed else 0)
