---
title: AgroVision AI
emoji: 🌿
colorFrom: green
colorTo: yellow
sdk: docker
app_port: 7860
license: agpl-3.0
---

<h1 align="center">🌿 AgroVision AI</h1>
<p align="center"><strong>An Intelligent Lychee Leaf Disease Detection and Advisory System Using YOLO26n and Generative AI</strong></p>
<p align="center">AI Capstone Project • Computer Vision • Full-Stack Development • Precision Agriculture</p>
<p align="center">
  <img src="https://img.shields.io/badge/YOLO-26n-237a45" alt="YOLO26n">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB" alt="Python">
  <img src="https://img.shields.io/badge/React-19-149eca" alt="React">
  <img src="https://img.shields.io/badge/FastAPI-Backend-009688" alt="FastAPI">
  <img src="https://img.shields.io/badge/Gemini-API-4285F4" alt="Gemini">
  <img src="https://img.shields.io/badge/License-AGPL--3.0-blue" alt="License">
</p>

![AgroVision AI home page](AgroVision-AI/screenshots/01-home-desktop.png)

## Table of contents

- [Project overview](#project-overview)
- [Demonstration video](#demonstration-video)
- [Features and screenshots](#features-and-screenshots)
- [System architecture](#system-architecture)
- [AI model and evaluation](#ai-model-and-evaluation)
- [Technology stack](#technology-stack)
- [Getting started](#getting-started)
- [Gemini API setup](#gemini-api-setup)
- [How to use the application](#how-to-use-the-application)
- [Database and API](#database-and-api)
- [Deployment](#deployment)
- [Testing](#testing)
- [Repository structure](#repository-structure)
- [Capstone deliverables](#capstone-deliverables)
- [Troubleshooting](#troubleshooting)
- [Limitations and license](#limitations-and-license)

## Project overview

Lychee growers may struggle to distinguish disease symptoms, pest-related damage and nutritional deficiencies through visual inspection alone. Access to specialist guidance may also be limited. AgroVision AI provides an accessible first-pass screening tool that locates visible lychee leaf conditions and connects those findings to contextual agricultural guidance.

The system combines a previously trained YOLO26n object detector, a React frontend, a FastAPI backend, persistent session-based records, and the Google Gemini API. It is designed for students, agricultural researchers and growers. Only lychee leaves are within the trained model's scope; seven classes are supported, including healthy leaves.

**Objectives:** locate visible leaf conditions with bounding boxes; provide understandable model findings and bilingual advice; preserve observations and calculate useful analytics; and demonstrate a complete, reproducible AI application.

## Demonstration video

https://github.com/user-attachments/assets/c86f0ffe-1ce7-4ce4-88c2-5185129ead9c

The 2 minute 32 second demonstration uses actual application footage, including the Windows EXE launch, leaf image selection, YOLO26n inference, healthy and affected leaf detections, Gemini advisory in English and Bangla, retry after an API error, history, analytics and model evaluation.

[![Animated AgroVision AI demonstration preview](AgroVision-AI/demo/preview.gif)](AgroVision-AI/demo/AgroVision_AI_Demo_GitHub.mp4)

**[Watch or download the full demonstration (MP4)](AgroVision-AI/demo/AgroVision_AI_Demo_GitHub.mp4)**

The video attachment above is intended for native GitHub playback. If the player does not load, use the MP4 link or animated preview.

## Features and screenshots

### 1. Windows desktop launcher

The portable Windows x64 build bundles the frontend, Python runtime, FastAPI service, CPU inference libraries and trained model. Opening `AgroVisionAI.exe` starts the local server and opens the web interface in the default browser. The adjacent `_internal` directory is required.

![Windows executable launch from recorded demo](AgroVision-AI/screenshots/09-windows-launch.jpg)

### 2. Intelligent leaf detection

Upload a JPEG, PNG or WebP image, choose a confidence threshold, and run the detector. The application displays bounding boxes, class labels, confidence scores, object count and inference time. It handles multiple detections and reports a zero-detection image as inconclusive rather than healthy.

![Actual detection interface](AgroVision-AI/screenshots/02-detection-desktop.png)

The automated screenshot uses a supplied validation tile with an existing ground-truth annotation; the application renders its own detection overlay. It is a smoke-test example, not independent field validation.

### 3. Bilingual agricultural advisor

The user's question, selected language and actual stored YOLO findings are sent by the backend to Google Gemini. The original leaf image is not sent to Gemini. The advisor can discuss symptoms, possible causes, prevention, general management and next steps in English or Bangla. It requires a valid operator-provided API key and internet access.

**English response — recorded demonstration**

![English Gemini advisory](AgroVision-AI/screenshots/10-gemini-english.jpg)

**Bangla response — recorded demonstration**

![Bangla Gemini advisory](AgroVision-AI/screenshots/11-gemini-bangla.jpg)

The local automated test suite separately checks missing-key behavior and request contracts using a test transport stub. The recorded demonstration shows the user's live application response; it does not establish independently evaluated agronomic accuracy.

<details>
<summary>View the unconfigured advisor state</summary>

![Missing Gemini configuration](AgroVision-AI/screenshots/03-advisor-unconfigured.png)

</details>

### 4. Detection history and reporting

Search or filter previous observations, reopen an advisory, download a JSON report, print the visible report as PDF through the browser, or delete an observation. History is isolated by private browser session.

![Detection history](AgroVision-AI/screenshots/04-history-desktop.png)

### 5. Analytics dashboard

Analytics are calculated from saved records, including number of scans, detected objects, condition distribution, mean object confidence and activity by date. These are session statistics, not estimates of orchard disease prevalence.

![Analytics dashboard](AgroVision-AI/screenshots/05-analytics-desktop.png)

### 6. Model performance and documentation

The About page displays original training evidence, verified classes, performance figures and model limitations.

![Model performance page](AgroVision-AI/screenshots/06-model-desktop.png)

### 7. Responsive mobile interface

<table>
<tr><th>Mobile home</th><th>Mobile detection</th></tr>
<tr><td><img src="AgroVision-AI/screenshots/07-home-mobile.png" width="280" alt="Mobile home page"></td><td><img src="AgroVision-AI/screenshots/08-detection-mobile.png" width="280" alt="Mobile detection page"></td></tr>
</table>

## System architecture

```mermaid
flowchart TD
    A["User: browser / Windows launcher"] --> B["React + Tailwind CSS frontend"]
    B -->|"REST API: upload, session token"| C["FastAPI backend"]
    C --> D["Image validation and preprocessing"]
    D --> E["YOLO26n CPU inference"]
    E --> F["Boxes, labels, confidence and timing"]
    F --> C
    C --> G["SQLite / configured Supabase PostgreSQL"]
    C -->|"Question + stored findings"| H["Google Gemini API"]
    H -->|"English / Bangla guidance"| C
    C --> B
```

The detector is loaded and warmed once on startup. The backend validates files and runs inference, then returns oriented image coordinates and saves the observation. The frontend renders the results. The advisor is a separate request contextualized by saved detections; Gemini does not perform the bounding-box inference.

## AI model and evaluation

The project uses the supplied trained `models/best.pt` checkpoint directly. No additional training was performed during app development. `best.torchscript` is also retained as an exported artifact.

| Parameter | Recorded value |
|---|---|
| Model | YOLO26n |
| Task | Object detection |
| Parameters | 2,506,530 |
| Training resolution | 640 × 640 |
| Configured epochs | 120 |
| Recorded completed epochs | 107 |
| Best recorded validation mAP@50–95 epoch | 87 |
| Ultralytics export version | 8.4.60 |
| Median warm CPU inference (local smoke check) | 73.49 ms |

### Class mapping

| Class ID | Display label |
|---:|---|
| 0 | Lychee Curl Leaf |
| 1 | Lychee Deficiency Leaf |
| 2 | Lychee Felt Leaf |
| 3 | Lychee Fungal Leaf Spot |
| 4 | Lychee Healthy Leaf |
| 5 | Lychee Leaf Blight |
| 6 | Lychee Leaf Gall |

### Validation results at epoch 87

| Metric | Recorded value |
|---|---:|
| Precision | 96.16% |
| Recall | 97.66% |
| mAP@50 | 99.13% |
| mAP@50–95 | 65.74% |

These values match the checkpoint metrics and original training CSV. They are **validation metrics**, not independently measured field accuracy. The CPU timing is a local five-run smoke-check median, not a deployment latency guarantee.

<details>
<summary>Training curves, confusion matrix and example validation predictions</summary>

![Training curves](AgroVision-AI/evaluation/results.png)

![Confusion matrix](AgroVision-AI/evaluation/confusion_matrix.png)

![Precision recall curve](AgroVision-AI/evaluation/BoxPR_curve.png)

![Original validation prediction montage](AgroVision-AI/evaluation/val_batch0_pred.jpg)

</details>

Evidence: [training CSV](AgroVision-AI/evaluation/results.csv), [training summary](AgroVision-AI/evaluation/training_summary.json), [model inspection](AgroVision-AI/evaluation/model_inspection.json), [AI methodology](AgroVision-AI/docs/AI_Methodology.md).

## Technology stack

| Layer | Implementation |
|---|---|
| Frontend | React 19, TypeScript, Tailwind CSS, Vite |
| Backend | Python 3.12, FastAPI, Uvicorn |
| AI | YOLO26n, Ultralytics, PyTorch |
| Image handling | Pillow, OpenCV |
| Generative AI | Google Gemini API |
| Database | SQLAlchemy, local SQLite; optional Supabase PostgreSQL |
| Desktop packaging | PyInstaller (Windows x64) |
| Testing | pytest, Vitest, Playwright / headless Chrome |
| Hosting configuration | Docker / Hugging Face Spaces, Vercel |
| Version control | Git, GitHub |

## Getting started

### Option A — Windows executable (no Python or Node installation needed)

1. Obtain the complete Windows portable distribution separately.
2. Extract the ZIP; do not run the executable directly inside it.
3. Keep `AgroVisionAI.exe` and `_internal/` together.
4. Double-click `AgroVisionAI.exe` and allow the local backend to initialize.
5. Use the launcher to open the application at `http://127.0.0.1:18765`.
6. Keep the launcher running while using the application. Closing it stops the backend.
7. For AI advice, use **AI advisor settings** and enter your own Gemini API key privately.

The build is unsigned; do not disable antivirus. See [Windows executable instructions](AgroVision-AI/docs/Windows_Executable.md) for rebuild and verification steps. The portable binary is distributed separately from source.

### Option B — Run from source (Windows PowerShell)

#### Step 1: Install prerequisites

Install [Python 3.12](https://www.python.org/downloads/), [Node.js 22 or newer](https://nodejs.org/), and [Git](https://git-scm.com/downloads). Allow several GB of disk space for dependencies.

#### Step 2: Clone or extract the repository

The GitHub repository contains an inner `AgroVision-AI/` project directory. Run all source setup and testing commands from that inner directory.

```powershell
git clone https://github.com/farhanferdous10-sys/AgroVision-AI.git
cd AgroVision-AI/AgroVision-AI
```

If you downloaded the repository ZIP, extract it and open PowerShell in the inner `AgroVision-AI/` directory containing `backend/`, `frontend/`, and `Dockerfile`.

#### Step 3: Create the Python environment and install dependencies

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install --upgrade pip
.\.venv\Scripts\python -m pip install -r backend\requirements.txt
Copy-Item .env.example .env
```

For a CPU-only setup, you may run the following command before installing `backend\\requirements.txt` in Step 3:

```powershell
.\.venv\Scripts\python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
```

#### Step 4: Start the backend

```powershell
.\.venv\Scripts\python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Keep this terminal open. Visit [health check](http://127.0.0.1:8000/health) and [Swagger API documentation](http://127.0.0.1:8000/docs).

#### Step 5: Start the frontend in a second terminal

Open a second PowerShell window in the inner `AgroVision-AI/` project directory (the directory containing `backend/` and `frontend/`):

```powershell
cd frontend
npm ci
Copy-Item .env.example .env
npm run dev
```

#### Step 6: Open the application

Visit **http://127.0.0.1:5173** in your browser. Detection, history and analytics work locally without Gemini or Supabase credentials.

### Option C — Linux / macOS source setup

From the inner `AgroVision-AI/` project directory (the directory containing `backend/` and `frontend/`):

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r backend/requirements.txt
cp .env.example .env
.venv/bin/python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

In a second terminal, first enter the inner project directory:

```bash
cd frontend
npm ci
cp .env.example .env
npm run dev
```

Platform-specific dependencies may differ. See [installation guide](AgroVision-AI/docs/Installation.md).

## Gemini API setup

1. Sign in to [Google AI Studio](https://aistudio.google.com/apikey).
2. Create an API key according to your account's available quota.
3. Open the **root** `.env` file locally, not `frontend/.env`.
4. Configure the following values:

```dotenv
GEMINI_API_KEY=YOUR_PRIVATE_API_KEY
GEMINI_MODEL=gemini-2.5-flash
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
TORCH_THREADS=2
SESSION_DAYS=30
```

5. Replace the example key privately. Select a Gemini model that is actually available to your account if the configured default is unavailable.
6. Restart FastAPI. Analyze an image, open AI advisor, choose English or Bangla, and ask a question.

For Windows executable users, configure the key through the launcher's settings. The desktop settings file is stored in `%LOCALAPPDATA%\AgroVisionAI\.env` and is plaintext; keep it private.

**Never commit a real `.env`, API key, bearer token or database password.** The frontend environment holds only a public backend URL (`VITE_API_URL`). Gemini free quotas and pricing are account-dependent.

## How to use the application

1. Open **Leaf detection** and choose an image or supported mobile camera input.
2. Use a clear lychee leaf photo; JPEG, PNG and WebP are accepted (maximum 8 MB and 20 megapixels).
3. Start with the default 25% confidence threshold and click **Analyze leaf**.
4. Review boxes, detected labels, confidence and inference time. No boxes means inconclusive.
5. Click **Ask the advisor** or open **AI advisor**, select a language and submit a question.
6. Save the report as JSON or use **Print / PDF** from the browser.
7. Review previous scans in **My history** and statistics in **Analytics**.

The model supports only the seven listed classes; it cannot identify every disease or confirm a diagnosis. Consult a qualified agricultural specialist for uncertain or severe symptoms.

## Database and API

### Local database

SQLite is used by default. The backend creates the local database automatically. The original image is processed in memory, not stored. Records include detection coordinates, image dimensions/hash, findings, timing, timestamps and saved advice. Private anonymous sessions expire after 30 days by default; clearing browser storage may remove access to history.

### Optional Supabase PostgreSQL

1. Create a Supabase project.
2. Run [database/schema.sql](AgroVision-AI/database/schema.sql) once in its SQL Editor.
3. Set a private password for the dedicated `agrovision_app` role using the documented SQL example.
4. Obtain the session-pooler database connection URL, using the dedicated role and SSL.
5. Save it as the backend-only `DATABASE_URL`; restart the backend and verify `/health`.
6. Check session isolation and row-level security before real use.

Follow the complete [database and security guide](AgroVision-AI/docs/Database_and_Security.md). Hosted PostgreSQL acceptance testing is still required.

### REST endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Service readiness |
| GET | `/classes` | Verified class mapping |
| GET | `/model-info` | Model and evaluation metadata |
| POST | `/session` | Issue a private session token |
| POST | `/predict` | Upload image and save model inference |
| POST | `/advisor` | Request contextual Gemini guidance |
| GET | `/history` | List or filter observations |
| GET | `/history/{id}` | Retrieve a record |
| GET | `/history/{id}/report` | Download JSON report |
| DELETE | `/history/{id}` | Delete observation and advice |
| GET | `/analytics` | Calculate session analytics |
| GET | `/evaluation/{file}` | Retrieve original evaluation figure |

Protected routes require a bearer session token. See [API documentation](AgroVision-AI/docs/API_Documentation.md) for request contracts, status codes and rate limits.

## Deployment

The inner project directory includes Docker and Vercel configuration. **Public deployment is not verified or claimed here.** Resolve dataset and weight redistribution rights before publishing artifacts.

| Component | Intended hosting |
|---|---|
| Backend + model | Hugging Face Docker Spaces (CPU) |
| Frontend | Vercel |
| Persistent database | Supabase PostgreSQL |
| Source repository | GitHub |

1. The [GitHub source repository](https://github.com/farhanferdous10-sys/AgroVision-AI) is public. Its application source is in the inner `AgroVision-AI/` directory. Review `.gitignore` and publication permissions before deploying.
2. Provision Supabase as described above.
3. Create a Hugging Face Docker Space on CPU Basic. Upload the contents of the inner `AgroVision-AI/` project directory to the Space root (not the enclosing folder), including the Dockerfile, trained weights and required evaluation assets. Retain the Space-compatible README YAML metadata.
4. Add `DATABASE_URL` and `GEMINI_API_KEY` as Space secrets; configure `GEMINI_MODEL` and `CORS_ORIGINS` as appropriate.
5. After a successful build, open the direct Space URL ending in `.hf.space` and verify `/health`.
6. Import the GitHub repository into Vercel. Set root directory `AgroVision-AI/frontend`, framework Vite, build command `npm run build`, output `dist`, and `VITE_API_URL` to the direct backend HTTPS origin.
7. Update the backend `CORS_ORIGINS` to the actual Vercel production origin, restart the Space, and test the application end-to-end.
8. Add the actual live URL to the repository and capstone submission after verification.

Provider quotas may change; free hosting is a target, not a guarantee. See [deployment guide](AgroVision-AI/docs/Deployment.md) for detailed acceptance steps and [GitHub upload guide](AgroVision-AI/docs/GitHub_Upload.md).

## Testing

The original project records the following executed local checks:

| Check | Recorded result |
|---|---|
| Backend API pytest | 13 passed |
| Frontend Vitest | 2 passed |
| Headless browser assertions | 11 passed |
| Frontend production build | Passed |
| Frozen Windows app checks | 7 passed |

The API suite uses actual model inference and temporary SQLite. It includes owner isolation, report deletion, invalid images, multiple detections and inconclusive results. Automated Gemini contract tests use a stub; hosted services and clean-machine compatibility require additional testing.

Run the checks from the inner `AgroVision-AI/` project directory:

```powershell
.\.venv\Scripts\python -m pip install -r tests\requirements.txt
.\.venv\Scripts\python -m pytest tests -v
.\.venv\Scripts\python scripts\inspect_model.py
cd frontend
npm test
npm run build
```

With both development servers running and Playwright's browser installed, run `node browser-check.mjs` from `frontend/` to reproduce the browser checks. See [testing and validation](AgroVision-AI/docs/Testing_and_Validation.md) and [test evidence](AgroVision-AI/evaluation/pytest-results.xml).

## Repository structure

```text
AgroVision-AI/                # GitHub repository root
├── README.md                 # This documentation
└── AgroVision-AI/            # Application project root
    ├── backend/              # FastAPI, detector, Gemini advisor, persistence
    ├── frontend/             # React/TypeScript/Vite application
    ├── models/               # best.pt and best.torchscript
    ├── database/             # PostgreSQL schema and policies
    ├── evaluation/           # Original training evidence and recorded tests
    ├── desktop/              # Windows launcher and packaging configuration
    ├── screenshots/          # Actual app captures and demo stills
    ├── demo/                 # Animated preview and demonstration MP4
    ├── docs/                 # Academic reports and technical guides
    ├── scripts/              # Inspection, report and packaging utilities
    ├── tests/                # Backend tests
    ├── Dockerfile
    ├── .env.example
    ├── .gitignore
    ├── LICENSE
    └── README.md             # Original project / Space documentation
```

## Capstone deliverables

| Requirement | Supporting artifact |
|---|---|
| Project proposal (1–2 pages) | [Project proposal PDF](AgroVision-AI/docs/Project_Proposal.pdf) |
| Frontend and backend | [frontend](AgroVision-AI/frontend/) / [backend](AgroVision-AI/backend/) |
| AI model and methodology | [models](AgroVision-AI/models/) / [AI methodology](AgroVision-AI/docs/AI_Methodology.md) |
| Documentation and screenshots | This README, [user guide](AgroVision-AI/docs/User_Guide.md), [screenshots](AgroVision-AI/screenshots/) |
| Final report (3–5 pages) | [Final report PDF](AgroVision-AI/docs/Final_Report.pdf) |
| Demonstration | [Demo video](AgroVision-AI/demo/AgroVision_AI_Demo_GitHub.mp4) |
| Git/GitHub | [Public source repository](https://github.com/farhanferdous10-sys/AgroVision-AI) and authentic commit history |
| Public deployment | Configuration included; live URL and external acceptance pending |

See the [requirements matrix](AgroVision-AI/docs/Requirements_Matrix.md) for rubric mapping.

## Troubleshooting

| Issue | What to check |
|---|---|
| Backend fails to start | Python environment, dependency installation, `models/best.pt`, startup logs |
| Frontend cannot connect | Backend `/health`, `VITE_API_URL`, exact `CORS_ORIGINS` |
| Gemini unavailable or quota error | Private API key, available model, quota, internet; restart or retry as appropriate |
| No detections | Image quality and threshold; no detection is inconclusive |
| History missing | Original browser profile and session expiry; download important reports |
| EXE does not launch | Extract complete Windows build with `_internal`, check launcher logs |
| Hosted app takes time to respond | Free Space cold start; check build/runtime logs and health |

More: [troubleshooting guide](AgroVision-AI/docs/Troubleshooting.md).

## Limitations and license

- The model is restricted to lychee leaves and the seven trained classes. Confidence is not a calibrated diagnostic probability.
- The original validation evidence is not an independent field test. Raw dataset splits and independent field data were not supplied.
- Gemini guidance is informational and may contain errors. The recorded demo is not a controlled agronomic evaluation.
- Public hosting, hosted database persistence and live-service acceptance require operator configuration. D-RISE is not implemented.
- No private API key or database credential belongs in a public repository.
- Application source is licensed under [AGPL-3.0-only](AgroVision-AI/LICENSE). Model and dataset redistribution permissions must be confirmed independently; the supplied training archive did not document those rights. See [license and provenance notes](AgroVision-AI/docs/Licenses.md).

---

<p align="center"><strong>AgroVision AI — Small leaf. Meaningful insight.</strong><br>AI Capstone Project | Precision Agriculture</p>
