# Troubleshooting

| Symptom | Action |
|---|---|
| Backend cannot import a module | Run pip with the same virtual-environment Python used for uvicorn. Run from repository root. |
| Model unavailable / health 503 | Ensure models/best.pt exists, install Ultralytics 8.4.60, inspect startup logs, and verify its hash against evaluation/model_inspection.json. Never substitute arbitrary weights. |
| Frontend cannot reach server | Open /health directly. Check VITE_API_URL, backend startup, HTTPS and exact CORS origin. A sleeping Space may need time to start. |
| Advisor says not configured | Set GEMINI_API_KEY only in the backend secret environment and restart. |
| Advisor quota exhausted | Wait for the quota window; inspect your Google account limits. Do not keep retrying rapidly. |
| Advisor 502 | Verify key restrictions, model availability and outbound connectivity. Try a supported model through GEMINI_MODEL. Do not expose keys in screenshots. |
| Database unavailable | Check dedicated-role password, URL encoding, pooler host, SSL and Supabase pause status. Run schema.sql once if not provisioned. |
| No results on a leaf | Improve lighting/framing or adjust confidence. No results never establishes health. |
| Unexpected results on another crop | Only lychee leaves are supported; there is no out-of-distribution rejection model. |
| Boxes rotated unexpectedly | The browser and server use EXIF-oriented dimensions. Convert problematic images to PNG and retry; retain the original for debugging. |
| HEIC image rejected | Export JPEG/PNG/WebP on the phone first. |
| History disappeared | Check the original browser profile and session expiry. Clearing local storage loses access; use downloaded reports. |
| 429 during detection | Another inference may be running or your session reached the minute limit. Wait and retry. |
| Free Space lost SQLite records | Container disk is not persistent. Configure Supabase before public use. |
| npm install fails | Check Node version and network/proxy access. Use npm ci when package-lock.json is present. |

Never commit a diagnostic dump containing `.env`, session tokens, personal questions or database credentials. To recreate isolated functional checks, run `python -m pytest tests -v`; it uses a temporary database and does not erase the application database.
