# Free-tier deployment guide

Checked against provider documentation on 10 December 2026. This project supplies deployment configuration; it does not claim an existing public deployment. You need accounts on GitHub, Hugging Face, Vercel and Supabase, plus a Gemini API key to enable advice. Keep payment upgrades disabled unless you intentionally accept charges.

## Hosting fit

- Hugging Face CPU Basic advertises 2 vCPU, 16 GB RAM and 50 GB nonpersistent disk. Use Docker Spaces for FastAPI, CPU PyTorch and port 7860. Free Spaces can sleep; cold starts are expected. Store records in Supabase, not the container filesystem. Source: https://huggingface.co/docs/hub/spaces-overview and https://huggingface.co/docs/hub/spaces-sdks-docker
- Vercel Hobby is intended for personal, noncommercial use. This fits a personal academic submission; a commercial rollout needs a fresh plan review. Source: https://vercel.com/docs/plans/hobby
- Supabase Free offers a 500 MB database and up to two active free projects; inactivity can pause projects. Source: https://supabase.com/pricing and https://supabase.com/kb/faqs/platform/free-postgres-for-side-projects
- Gemini API free quotas and data-use terms depend on model, region and account. Check availability in AI Studio; no unlimited or guaranteed-zero-cost inference is promised. Source: https://ai.google.dev/gemini-api/docs/pricing

## 1. Prepare the source repository

Review `docs/Licenses.md` before public publication. The supplied archive lacks dataset/image redistribution permissions. Confirm those permissions with the training-data owner. Keep the repository private until resolved; privacy does not remove applicable licensing obligations.

Create an empty repository in GitHub, then from this project directory:

```powershell
git remote add origin https://github.com/YOUR_ACCOUNT/AgroVision-AI.git
git push -u origin main
```

Use your actual repository URL. Authenticate with Git Credential Manager or GitHub CLI; never put tokens into the URL. Existing commits represent real work performed during development. If starting from a ZIP without `.git`, run `git init -b main`, `git add .`, and a single honest initial commit first. Review `git status` and ensure `.env`, local databases and node_modules are excluded.

## 2. Provision Supabase

Follow `docs/Database_and_Security.md`: run schema.sql, set a dedicated application-role password privately, and obtain the session-pooler URL with `sslmode=require`. Do not use a privileged database owner in the app. Verify RLS with separate session identities.

## 3. Deploy the backend

1. In Hugging Face choose **New Space**, select **Docker** and **CPU Basic**. Choose appropriate repository visibility after resolving artifact permissions.
2. Push the repository contents to the Space repository. Its README already has `sdk: docker` and `app_port: 7860`. Include models/best.pt and evaluation; the Dockerfile uses them directly.
3. In Space Settings add secrets `DATABASE_URL` and `GEMINI_API_KEY`. Add variables `GEMINI_MODEL` and `CORS_ORIGINS`; initially CORS can use the frontend URL once created. Never bake secrets into Docker layers.
4. Wait for the image build. CPU-only torch wheels are installed first. The container starts as a non-root user and uses one worker.
5. Open the Space's direct app URL, usually `https://YOUR-ACCOUNT-YOUR-SPACE.hf.space/health`. Expect status ok and model_loaded true. `/docs` should expose the API. Read private build/runtime logs if it fails.
6. Save this direct backend URL for the frontend. Do not use the Hugging Face repository page URL as VITE_API_URL.

## 4. Deploy the frontend

1. Import the GitHub repository into Vercel.
2. Set root directory to `frontend`, framework to Vite, build command `npm run build`, and output directory `dist`.
3. Set `VITE_API_URL` to the direct HTTPS backend origin without a trailing slash.
4. Deploy. Copy the actual production frontend origin.
5. Set backend `CORS_ORIGINS` to that exact origin and restart the Space. Add preview origins only when deliberately testing them; do not use wildcard CORS.
6. If the backend URL changes, update the frontend variable and redeploy.

## 5. Acceptance checks before claiming deployment

Open the public app on a desktop and phone. Verify health; upload a real lychee photo; confirm nonzero inference time, correctly aligned boxes and stored history; test an unsupported file and inconclusive image; request both Bengali and English Gemini advice; refresh and reopen history; confirm analytics match records; download and delete a report. Use an incognito window to verify it cannot access the first session's report. Restart the Space and confirm PostgreSQL records remain. Record actual URLs and results in the testing report only after doing these checks.

## Local Docker alternative

With Docker installed, run `docker build -t agrovision .` then `docker run --rm -p 7860:7860 --env-file .env agrovision`. Set CORS for your frontend. A container-local SQLite database is temporary and unsuitable for lasting hosted history; use external PostgreSQL. The current package was not asserted to have passed a Docker build unless explicitly recorded in the test report.
