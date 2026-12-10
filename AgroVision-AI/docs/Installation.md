# Installation and environment

Use Python 3.12 and Node.js 22+. Allow several gigabytes for the Python environment; PyTorch is the largest dependency. The model weights themselves are approximately 5.4 MB. Run all backend commands from the repository root.

1. Extract the delivered ZIP to a writable directory.
2. Follow the two-terminal commands in README.md. Python dependency downloads need internet access. In a CPU-only environment, install `torch torchvision --index-url https://download.pytorch.org/whl/cpu` before the backend requirements to avoid unnecessary GPU packages.
3. The first backend startup creates `data.db` for local persistence and verifies the loaded class mapping against the archive metadata. It warms the detector once. Do not start multiple workers on free hosting.
4. Open `/health`. A 200 response means model and database are available. Advisor availability is reported separately.
5. Open the frontend. A private session is created when the first protected operation is used. Its random bearer token stays in localStorage. Keep this browser profile to retain access for the session lifetime.
6. Use a clear real lychee image for a field trial. The supplied validation montage is already annotated and is not a substitute for a new raw image or test dataset.

## Environment variables

| Variable | Location | Purpose |
|---|---|---|
| DATABASE_URL | backend | SQLAlchemy PostgreSQL URL; unset uses local SQLite |
| GEMINI_API_KEY | backend secret | Google API key |
| GEMINI_MODEL | backend | Default gemini-2.5-flash; select an available model for your account |
| CORS_ORIGINS | backend | Comma-separated exact frontend origins, no trailing slash |
| MODEL_PATH | backend | Optional alternative path to supplied compatible export |
| TORCH_THREADS | backend | Default 2 CPU threads |
| SESSION_DAYS | backend | Default 30-day private session lifetime |
| VITE_API_URL | frontend build | API origin; public, never a secret |

Frontend `.env` is in `frontend/`; backend `.env` is in the root. Restart Vite after changes. For production, changing VITE_API_URL requires rebuilding/redeploying. Do not check either `.env` into Git.

`backend/requirements-lock.txt` records the versions actually installed during local validation. `requirements.txt` pins Ultralytics to the model export version and bounds the remaining direct dependencies. The frontend package-lock.json fixes its dependency tree. A fresh Linux container build remains a separate deployment acceptance step.
