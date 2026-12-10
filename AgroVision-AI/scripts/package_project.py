"""Package only Git-tracked deliverables; never include local databases or secrets."""
import hashlib
import json
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
destination = ROOT.parent / 'AgroVision-AI.zip'
files = subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0')
files = [name for name in files if name]
for name in files:
    p = Path(name)
    assert p.name != '.env' and not name.endswith('.db')
    assert not any(part in {'node_modules', '.venv', 'tmp', '.git'} for part in p.parts)
with zipfile.ZipFile(destination, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
    for name in files:
        archive.write(ROOT / name, 'AgroVision-AI/' + name)
with zipfile.ZipFile(destination) as archive:
    assert archive.testzip() is None
    required = ['models/best.pt', 'frontend/package-lock.json', 'backend/main.py',
                'docs/Project_Proposal.pdf', 'docs/Final_Report.pdf', 'LICENSE']
    for name in required:
        assert 'AgroVision-AI/' + name in archive.namelist()
summary = {'file': destination.name, 'bytes': destination.stat().st_size,
           'sha256': hashlib.sha256(destination.read_bytes()).hexdigest(),
           'tracked_files': len(files), 'zip_integrity': 'passed'}
destination.with_suffix('.manifest.json').write_text(json.dumps(summary, indent=2))
print(json.dumps(summary, indent=2))
