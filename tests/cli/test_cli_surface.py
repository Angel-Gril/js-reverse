import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCRIPTS = os.path.join(ROOT, 'skills', 'js-reverse', 'scripts')


def test_every_script_has_help():
    for name in sorted(os.listdir(SCRIPTS)):
        if not name.endswith('.py'):
            continue
        p = subprocess.run([sys.executable, '-B', os.path.join(SCRIPTS, name), '--help'],
                           capture_output=True, text=True,
                           encoding='utf-8', errors='replace')
        assert p.returncode == 0, (name, p.stderr)
        assert p.stdout.strip(), name
