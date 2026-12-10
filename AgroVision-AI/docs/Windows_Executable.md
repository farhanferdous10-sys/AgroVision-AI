# Windows executable

The Windows edition bundles the React build, Python runtime, FastAPI backend,
CPU inference libraries and the supplied best.pt. It is a portable folder build:
extract the complete Windows ZIP, then double-click **AgroVisionAI.exe**.
The adjacent `_internal` folder is required. Python, Node.js and terminal commands
are not needed on the destination computer.

The launcher shows startup status and opens your default browser at
`http://127.0.0.1:18765`. Keep the launcher open; closing it stops the local backend.
The server only listens on loopback and checks the Host header. A second launcher
instance reopens the same browser address instead of starting another model.

Use **AI advisor settings** in the launcher to configure an optional Gemini API key
and model. Detection does not require internet; the advisor does. The key is saved
as plaintext in your Windows user data folder, not in the executable or frontend.
Keep that folder private. Gemini quota and service charges remain account-dependent.

## Local data

`%LOCALAPPDATA%\AgroVisionAI` contains `history.db`, `.env`, runtime caches and
`desktop.log`. **Open data folder** opens this location. Photos are processed in
memory, not retained. Browser session access and its 30-day expiry still apply.
This edition uses a separate database from the development server. Copying the
application to a new machine does not transfer your private history or settings.

## Rebuild from source

Use Windows x64, Python 3.12 and Node.js 22+. Install backend requirements and
`desktop/requirements-build.txt` into the same virtual environment. From frontend/:

```powershell
$env:VITE_API_URL='/'
npm ci
npm run build -- --outDir dist-desktop
```

Then, from the repository root:

```powershell
.\.venv\Scripts\python -m PyInstaller --noconfirm --distpath release --workpath build\desktop desktop\AgroVisionAI.spec
```

The application appears in `release/AgroVisionAI/`. Preserve this entire folder.
The desktop build uses same-origin API requests; the ordinary Vercel build is
unchanged. The optional `AGROVISION_ENV_FILE` setting lets the launcher load its
user-specific configuration without modifying bundled files.

## Verification

The executable supports `--self-test --data-dir PATH` to start its bundled server
on a temporary port, exercise real-model inference, local persistence, reports,
invalid images and Host-header checks, then shut down. It writes `self-test.json`
and logs to the chosen directory. The normal UI requires no command-line arguments.
See `evaluation/windows_executable_checks.json` for the executed build's result.

The build is unsigned. Windows may show an unrecognized-publisher warning;
no signing certificate or Windows Store certification is claimed. Do not disable
antivirus. A clean-machine installation and all Windows versions have not been
tested. Keep the included license and matching source archive with redistributed
copies, and resolve the model/dataset publication rights noted in Licenses.md.
