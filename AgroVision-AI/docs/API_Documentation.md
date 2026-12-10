# API documentation

Base URL locally: `http://127.0.0.1:8000`. Interactive OpenAPI: `/docs`; machine schema: `/openapi.json`.

Create a private session with `POST /session` (no body). It returns `{token, expires_in_days}`. For protected endpoints send `Authorization: Bearer <token>`. Tokens are 32-byte random secrets; only their SHA-256 hashes are stored. Never expose a token in a URL, screenshot, or repository.

| Method and route | Access | Contract |
|---|---|---|
| GET /health | Public | Readiness, database availability, advisor configuration; 503 if model unavailable |
| GET /classes | Public | Verified ID, native name and display name |
| GET /model-info | Public | Original training summary, architecture, classes, model hash, figure names |
| POST /session | Public, rate limited | Issue a new 30-day private bearer session |
| POST /predict | Private | multipart `file`, `threshold` 0.05-0.95, default 0.25; 201 with saved result |
| POST /advisor | Private | JSON `detection_id`, `language` en/bn, `question` 1-1500 characters |
| GET /history | Private | `q`, `class_id`, `offset`, `limit_count` 1-100; returns total and items |
| GET /history/{id} | Private | Full record, including retained advice |
| GET /history/{id}/report | Private | Downloadable UTF-8 JSON report |
| DELETE /history/{id} | Private | Delete observation and advice, 204 |
| GET /analytics | Private | Scan and object counts, averages, class distribution, UTC-date activity |
| GET /evaluation/{file} | Public | Original static evaluation evidence |

A detection record contains `id`, UTC `created_at`, oriented image `width` and `height`, image SHA-256, threshold, model name, inference_ms, status, notice, detections and advisories. Each detection contains class_id, exact class_name, confidence 0-1 and `box: [x1,y1,x2,y2]` in pixels. Status `inconclusive` always means zero returned detections; it does not imply health. Images are not stored or served.

Analytics distinguish scans from detected objects. Multiple boxes may occur in one scan. Average confidence is over objects; no objects returns null. Healthy objects have class ID 4; other detected classes count as affected. Activity groups UTC timestamps by date. These records do not establish orchard prevalence.

Errors use JSON `detail`: 401 invalid/expired session; 404 missing or other-session record; 413 oversized bytes/pixels; 415 unsupported format; 422 invalid fields/corrupt image; 429 quota or busy inference; 502 upstream advisor failure; 503 storage/model/advisor unavailable. Pydantic validation failures can contain an array of error details.

Limits: 90 protected requests/session/minute, 12 inference requests/session/minute, 5 advisor requests/session/minute and 20 advisor requests globally/minute. Session creation allows 10/client-IP/minute and 100 globally/minute. The single-worker in-memory limiter resets on process restart; add distributed limiting before scaling beyond this deployment design. Proxy headers are disabled in the Docker command, so hosted ingress may share the session-creation limit. Do not blindly trust arbitrary forwarded IP headers.
