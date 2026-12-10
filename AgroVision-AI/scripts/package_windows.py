"""Assemble the portable Windows folder with notices and matching source."""
import hashlib
import importlib.metadata
import json
from pathlib import Path
import shutil
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / 'release/AgroVisionAI'
EXE = APP / 'AgroVisionAI.exe'
assert EXE.is_file(), 'Build the executable first.'
SOURCE = ROOT.parent / 'AgroVision-AI.zip'
assert SOURCE.is_file(), 'Run package_project.py before packaging Windows.'
for name in ['README-Windows.txt', 'THIRD_PARTY_NOTICES.txt']:
    shutil.copy2(ROOT / 'desktop' / name, APP / name)
shutil.copy2(ROOT / 'LICENSE', APP / 'LICENSE')
shutil.copy2(SOURCE, APP / 'Source-Code.zip')
shutil.copy2(ROOT / 'evaluation/windows_executable_checks.json', APP / 'Verification.json')

licenses = APP / 'Third-Party-Licenses'
licenses.mkdir(exist_ok=True)
for dist in importlib.metadata.distributions():
    name = dist.metadata['Name']
    for item in dist.files or []:
        if any(word in item.name.lower() for word in ['license', 'copying', 'notice']):
            source = Path(dist.locate_file(item))
            if source.is_file() and source.suffix not in {'.py', '.pyc', '.pyd'}:
                target = licenses / name / str(item).replace('../', '').replace('..\\', '')
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)
python_license = Path(sys.base_prefix) / 'LICENSE.txt'
if python_license.is_file():
    shutil.copy2(python_license, licenses / 'Python-LICENSE.txt')
for name in ['react', 'react-dom', 'tailwindcss', 'lucide-react']:
    for source in (ROOT / 'frontend/node_modules' / name).glob('LICENSE*'):
        if source.is_file():
            target = licenses / name / source.name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)

destination = ROOT.parent / 'AgroVision-AI-Windows.zip'
with zipfile.ZipFile(destination, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
    for source in sorted(APP.rglob('*')):
        if source.is_file():
            assert source.name not in {'.env', 'history.db', 'desktop.log'}
            archive.write(source, 'AgroVisionAI/' + source.relative_to(APP).as_posix())
with zipfile.ZipFile(destination) as archive:
    assert archive.testzip() is None
    count = len(archive.namelist())

def sha256(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

result = {'file': destination.name, 'bytes': destination.stat().st_size,
          'sha256': sha256(destination), 'exe_sha256': sha256(EXE),
          'files': count, 'zip_integrity': 'passed', 'signed': False}
destination.with_suffix('.manifest.json').write_text(json.dumps(result, indent=2))
print(json.dumps(result, indent=2))
