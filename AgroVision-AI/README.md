---
title: AgroVision AI
emoji: 🌿
colorFrom: green
colorTo: yellow
sdk: docker
app_port: 7860
license: agpl-3.0
---

# AgroVision AI

**An Intelligent Lychee Leaf Disease Detection and Advisory System Using YOLO26n and Generative AI**

A React + Tailwind application and FastAPI service using the supplied, trained YOLO26n weights. It detects seven lychee leaf conditions, retains private session records, calculates analytics from those records, and requests English or Bengali guidance from Gemini using actual saved detections.

## What is included

- Drag-and-drop upload, mobile camera input, original preview, confidence adjustment, multiple bounding boxes in original oriented coordinates, inference timing, JSON reports and browser print-to-PDF.
- Searchable/filterable history, report viewing and deletion, stored advice, session isolation, and analytics.
- Original training CSV, plots, validation montages, verified class mapping, model inspection and archive hashes.
- Local SQLite for immediate use; Supabase PostgreSQL schema and dedicated-role row-level security for hosting.
- Docker configuration, Vercel configuration, proposal/report PDFs, source documentation, and executable checks.

## Current scope and honest limits

The trained model is included and used directly; there are no simulated predictions. No retraining was performed. Local validation evidence is documented in [Testing and validation](docs/Testing_and_Validation.md). Public deployment, real Gemini responses and hosted PostgreSQL require owner accounts/secrets and are not claimed as completed. No independent raw test dataset was supplied; existing montage images support smoke checks, not a new accuracy experiment. Dataset redistribution permissions were not included in the archive; resolve them before making model artifacts public. D-RISE was deliberately omitted rather than generating misleading heatmaps.

## Quick start on Windows

For the packaged desktop edition, extract `AgroVision-AI-Windows.zip` and
double-click `AgroVisionAI.exe`. Keep its `_internal` folder beside it. No Python
or Node.js installation is needed. See [Windows executable](docs/Windows_Executable.md).
The commands below are for running the source project.

Install Python 3.12, Node.js 22 or newer, and Git. Open PowerShell inside this repository (the folder containing this README).

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r backend\requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Keep that terminal running. In a second terminal:

```powershell
cd frontend
npm ci
Copy-Item .env.example .env
npm run dev
```

Open **http://127.0.0.1:5173**. API documentation: **http://127.0.0.1:8000/docs**. Check **/health** for model and database readiness. The first startup takes longer because it loads and warms the model once.

Linux/macOS use `python3 -m venv .venv` and `.venv/bin/python` in place of the Windows Python path; use `cp` in place of `Copy-Item`.

Detection, history and analytics run locally without external credentials. To enable the advisor, privately set `GEMINI_API_KEY` in root `.env`, then restart the backend. `GEMINI_MODEL` is configurable for models available to your account. Never put secrets in frontend variables. Images stay in server memory; advice sends only the question and detection metadata to Google.

## Verified training evidence

The supplied export identifies Ultralytics 8.4.60, YOLO26n, 640 × 640 input, and seven classes. Training was configured for 120 epochs; the CSV contains 107 epochs. The maximum recorded validation mAP50-95 occurs at epoch 87:

| Metric | Value |
|---|---:|
| Precision | 0.96161 |
| Recall | 0.97663 |
| mAP@50 | 0.99126 |
| mAP@50-95 | 0.65741 |

These are **validation metrics from the original training run**, not real-world accuracy. The exact labels and zero-based IDs are in `evaluation/export_metadata.json`; ID 4 is the healthy class. A blank detection list is explicitly **inconclusive**.

## Quality checks

```powershell
.\.venv\Scripts\python -m pip install -r tests\requirements.txt
.\.venv\Scripts\python -m pytest tests -v
.\.venv\Scripts\python scripts\inspect_model.py
cd frontend
npm test
npm run build
```

The API tests execute the actual model and use a temporary SQLite database. The advisor transport contract test is explicitly a stub; it does not establish live Gemini correctness. See the testing report for executed results and exclusions.

## Documentation

- [Installation and environment](docs/Installation.md)
- [AI methodology and provenance](docs/AI_Methodology.md)
- [API documentation](docs/API_Documentation.md)
- [Database and security](docs/Database_and_Security.md)
- [User guide](docs/User_Guide.md)
- [Deployment](docs/Deployment.md)
- [Troubleshooting](docs/Troubleshooting.md)
- [Testing and validation](docs/Testing_and_Validation.md)
- [Proposal PDF](docs/Project_Proposal.pdf) and [final report PDF](docs/Final_Report.pdf)
- [License and provenance notes](docs/Licenses.md)

## Repository map

`frontend/` React UI; `backend/` API, inference, persistence and advisor; `models/` supplied best.pt and TorchScript; `evaluation/` original evidence and derived audits; `database/` Supabase SQL; `tests/` API tests; `scripts/` model inspection, PDF creation and browser checks; `screenshots/` actual app captures; `docs/` reports and guides.

## License

Application source is distributed under AGPL-3.0-only to align with the supplied Ultralytics model metadata. See `LICENSE` and the provenance notes. Public network deployments must satisfy applicable source-availability requirements. The archive does not establish the dataset's provenance or permission to redistribute its images; no additional dataset rights are implied.
