"""Create and inspect a credential-free GitHub source archive."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT.parent / 'AgroVision-AI-GitHub.zip'
blocked_dirs = {'.git', '.venv', 'venv', 'node_modules', 'build', 'release',
                'dist', 'dist-desktop', 'tmp', '__pycache__', '.pytest_cache'}
patterns = [rb'AIza[0-9A-Za-z_-]{30,}', rb'AQ\.[0-9A-Za-z_-]{35,}',
            rb'sk-(?:proj-)?[0-9A-Za-z_-]{30,}', rb'gh[pousr]_[0-9A-Za-z]{30,}',
            rb'github_pat_[0-9A-Za-z_]{30,}',
            rb'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----']
files = subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0')
files = [name for name in files if name]
for name in files:
    p = Path(name)
    assert not blocked_dirs.intersection(p.parts), 'Private/build folder found in tracked files.'
    assert not (p.name.startswith('.env') and p.name != '.env.example'), 'Private environment file found.'
    assert p.suffix.lower() not in {'.db', '.log', '.pem', '.key', '.p12', '.pfx', '.exe', '.dll'}, 'Private or compiled file found.'
    data = (ROOT / name).read_bytes()
    assert not any(re.search(pattern, data) for pattern in patterns), 'Potential credential found in ' + name

with zipfile.ZipFile(DEST, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
    for name in files:
        archive.write(ROOT / name, 'AgroVision-AI/' + name)
with zipfile.ZipFile(DEST) as archive:
    assert archive.testzip() is None
    for item in archive.infolist():
        assert not any(re.search(pattern, archive.read(item)) for pattern in patterns), 'Archive credential check failed.'

summary = {'file': DEST.name, 'files': len(files), 'bytes': DEST.stat().st_size,
           'sha256': hashlib.sha256(DEST.read_bytes()).hexdigest(),
           'zip_integrity': 'passed', 'common_provider_secret_scan': 'passed',
           'private_configs_databases_and_builds': 'excluded'}
DEST.with_suffix('.manifest.json').write_text(json.dumps(summary, indent=2))
print(json.dumps(summary, indent=2))
