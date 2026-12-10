# Testing and validation report

Development and verification: 10-11 December 2026 (Asia/Dhaka). The three requested review rounds were performed locally. Results below distinguish executed checks from deployment tasks requiring credentials. No public URL is asserted.

## Review 1 - Functional testing

**Final API suite: 13 passed.** Command: `python -m pytest tests -v --junitxml=evaluation/pytest-results.xml`. Tests use the actual supplied best.pt and a temporary SQLite database, not simulated prediction responses.

- Model loads, class IDs/names match all seven metadata entries, original metrics and completed epochs are exposed.
- Real inference on the documented first validation tile returns a detection with in-bounds coordinates.
- History creation, retrieval, text filtering, report download and deletion work; analytics counts match actual returned objects.
- A second session cannot read, download, delete or request advice for the first session's record.
- Blank white image at 95% confidence yields no boxes and status inconclusive.
- English/Bengali advisor request schema and actual-result context serialization are checked. A test-only HTTP transport stub validates the contract, not live Gemini quality. Missing-key behavior is tested as 503.
- A two-tile crop at the permitted 5% threshold returns multiple actual detections. The lower threshold is explicit; it is not a new accuracy result. Busy inference returns 429.

**Frontend:** TypeScript compilation and Vite production build passed. Two Vitest presentation checks passed (missing confidence is not a fabricated score; condition labels preserve their meaning). Output was approximately 262 kB JavaScript / 81 kB gzip and 20 kB CSS / 5.4 kB gzip.

**Browser:** 11 assertions passed in local headless Chrome; zero page runtime errors. These cover real upload/box rendering, honest missing-Gemini state, reopening a report, JSON download, history search, actual analytics bars, mobile overview width, mobile navigation, mobile detection width and deletion. Results: `evaluation/browser_checks.json`. Captures: `screenshots/`. Desktop viewport was 1440 x 1100; mobile viewport 390 x 844. Actual hardware camera capture and assistive-technology testing were not executed.

## Review 2 - Performance and security

`scripts/inspect_model.py` verified 2,506,530 model parameters and the exact native checkpoint classes. Checkpoint train_metrics match the best CSV row: precision 0.96161, recall 0.97663, mAP50 0.99126 and mAP50-95 0.65741. The checkpoint is stripped (epoch -1); CSV epoch 87 supplies the best-epoch provenance.

The recorded five warm CPU runs on the first annotated validation tile were **89.02, 68.90, 67.62, 73.49, 74.07 ms**, median **73.49 ms**, using two PyTorch threads. Process RSS after runs was **400.8 MB**. These are local measurements, not peak memory, independent test-set results or promised hosting latency. See `evaluation/model_inspection.json`.

Executed robustness/security checks include corrupted content, truncated PNG, unsupported BMP disguised as JPEG, invalid thresholds, oversized files, oversized decoded pixel counts, EXIF rotation, invalid/missing tokens, invalid IDs, rate limiting, disallowed CORS origins, session expiry and cascading deletion. A chunked multipart upload without trusted Content-Length is capped and returns 413 before parsing. No keys are embedded in the frontend or example environments; credential fields are empty or clearly documented templates.

`npm audit` initially reported three test-tool dependency vulnerabilities. Upgrading Vitest to 5.1.2 removed them; the subsequent install/audit reported **zero vulnerabilities**. This is an npm advisory check, not a complete software supply-chain audit. Python dependencies were installed successfully and exact versions captured in requirements-lock.txt; no dedicated Python vulnerability scanner or external penetration test was executed.

## Review 3 - Final submission review

The original archive was fully inventoried by path, size and SHA-256. Duplicate train trees and copied best checkpoints are identical. All original evaluation plots and train/validation image montages were inspected; originals are retained. The first-tile crop has a separate provenance record. Proposal and final-report PDFs are generated from evidence, constrained to two and five pages respectively, rendered to PNG and visually checked. Actual app screenshots show desktop/mobile layouts and the missing-Gemini state rather than a fabricated response.

The repository includes source, actual weights, schema/RLS policies, Docker/Vercel configuration, env examples, license/provenance notes, install/API/model/security/user/deployment/troubleshooting guides and reproducible checks. Git commits record actual implementation work. The distribution excludes virtual environments, node_modules, databases, secrets and transient caches.

## Issues found and corrected

1. Ultralytics patched Pillow's image opener and attempted to resolve optional HEIF support for corrupted bytes. The app now retains Pillow's original opener and disables runtime package auto-install; corrupt inputs return clear 422 responses.
2. The full 1920-pixel validation montage returned no detections at default settings. It is a grid of 16 labelled images, not a single raw leaf photo. A documented first 480-pixel tile is used for positive-path smoke testing. The original outcome is preserved in the fixture provenance; it is not hidden or used to invent accuracy.
3. A request-body limit originally surfaced as a generic multipart 400 for chunked oversized input. A bounded ASGI body middleware now returns an explicit 413 before the multipart parser runs; the regression check passes.
4. Two validation tiles produced one detection at 25% confidence; the second is below that threshold. The multiple-object check uses an explicit 5% threshold and verifies actual outputs.
5. Frontend development dependencies had published advisories; the test runner was upgraded and the audit cleared.
6. Sandboxed processes could not communicate over localhost. End-to-end browser checks ran against explicitly authorized local servers outside the sandbox. This was an execution-environment issue, not a fabricated browser pass.

## Remaining limitations and acceptance work

- **Gemini:** no real key was supplied; live English/Bengali responses, quota behavior and agronomic quality remain unverified. The key must be privately configured.
- **Supabase:** schema and role/RLS design are provided, but hosted PostgreSQL execution and persistence across a Space restart remain unverified. SQLite operations and HTTP owner isolation passed.
- **Hosting:** no GitHub remote was provided, the GitHub plugin was not connected, and Hugging Face/Vercel/Supabase accounts were not configured. No public deployment or real URL is claimed. Docker is not installed here, so the Linux image build remains unexecuted.
- **Dataset/model rights:** the archive lacks dataset provenance and redistribution terms. Resolve these before publishing model/evaluation artifacts publicly. The project source follows AGPL-3.0-only.
- **Scientific validation:** raw splits and independent field images were not supplied. No field accuracy, leakage assessment, class-wise independent test results or disease-loss reduction is asserted.
- **Operations:** anonymous browser sessions have no cross-device recovery; local rate limits reset on restart; history aggregation is intended for small session datasets. Upgrade these before large-scale service use.
- **Optional XAI:** D-RISE is not implemented. No artificial heatmap is shown.
- **Test warning:** the installed FastAPI/Starlette test client emits an httpx transport deprecation warning. It did not fail the suite; review transport support when updating dependencies.

Follow docs/Deployment.md acceptance steps before marking public deployment or external integrations complete. Keep actual URLs and logs private where appropriate, and update this report only with executed evidence.

## Windows executable follow-up

The user subsequently requested an executable. A portable Windows x64 build now
bundles Python, the frontend, FastAPI and the supplied best.pt. Seven frozen-app
checks passed with PATH restricted to Windows directories: static frontend assets,
model/class loading, real leaf-gall inference, SQLite history/analytics/reports,
deletion/corrupt-image handling, inconclusive blank-image behavior and Host-header
rejection. The measured test inference was 66.74 ms; it is a single smoke-test
measurement, not a benchmark replacement. The native launcher initialized, enabled
its open/settings controls and exited cleanly. The existing 13 API tests also passed
after adding the per-user environment configuration path.

The initial frozen test exposed missing torchvision `_C_stable` and
`image_stable` native extensions. These and their DLL dependencies are now explicitly
included in the build specification and release. Final results are in
evaluation/windows_executable_checks.json. No clean-machine compatibility test,
code signing, live Gemini call or public deployment is claimed by this follow-up.
See Windows_Executable.md for operation and rebuild steps.
