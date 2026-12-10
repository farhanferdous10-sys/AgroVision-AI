# Build from repository root with: python -m PyInstaller desktop/AgroVisionAI.spec
from pathlib import Path
import importlib.util
from PyInstaller.utils.hooks import collect_data_files, collect_submodules, copy_metadata

root = Path(SPECPATH).parent
datas = collect_data_files('ultralytics')
datas += copy_metadata('ultralytics')
datas += [(str(root / 'models/best.pt'), 'models'),
          (str(root / 'evaluation'), 'evaluation'),
          (str(root / 'frontend/dist-desktop'), 'frontend/dist-desktop'),
          (str(root / 'LICENSE'), '.')]
hidden = ['ultralytics.models.yolo', 'ultralytics.nn.tasks', 'uvicorn.logging',
          'uvicorn.loops.asyncio', 'uvicorn.protocols.http.h11_impl',
          'uvicorn.lifespan.on', 'sqlalchemy.dialects.sqlite', 'PIL.JpegImagePlugin',
          'PIL.PngImagePlugin', 'PIL.WebPImagePlugin']
hidden += collect_submodules('ultralytics.nn')
# New torchvision wheels use _C_stable/image_stable rather than _C/image.
# They are loaded by filename; older PyInstaller hooks miss these extensions.
vision_dir = Path(importlib.util.find_spec('torchvision').origin).parent
vision_binaries = [(str(p), 'torchvision') for p in vision_dir.iterdir()
                   if p.suffix.lower() in {'.pyd', '.dll'}]

a = Analysis([str(root / 'desktop/launcher.py')], pathex=[str(root)],
             binaries=vision_binaries, datas=datas, hiddenimports=hidden,
             excludes=['pytest', 'IPython', 'notebook', 'tensorboard', 'tensorflow',
                       'pymupdf', 'fitz', 'reportlab', 'onnxruntime', 'onnx',
                       'psycopg', 'psycopg_binary', 'triton', 'sympy.testing'],
             noarchive=False)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name='AgroVisionAI',
          debug=False, bootloader_ignore_signals=False, strip=False, upx=False,
          console=False, disable_windowed_traceback=False)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name='AgroVisionAI')
