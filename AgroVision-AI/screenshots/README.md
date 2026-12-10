# Actual application captures

Captured from the running React frontend connected to the real FastAPI/YOLO26n backend using headless Chrome. Desktop viewport: 1440 x 1100; mobile viewport: 390 x 844. Full-page images extend beyond those viewport heights.

01: overview; 02: real model detection; 03: advisor's honest missing-key state; 04: stored history; 05: calculated analytics; 06: original model evidence; 07: mobile overview; 08: mobile detection upload.

The detection fixture is the first 480 x 480 tile cropped from the supplied val_batch0_labels.jpg. Its red ground-truth annotation is already part of the input image. The app's gold overlay is the newly computed detection. It is not an independent field image, and the screenshot does not establish diagnostic accuracy. The advisor screenshot does not claim a successful Gemini call.

Run `node browser-check.mjs` from frontend/ while both local servers are running. Set APP_URL if using another frontend origin. The script creates and deletes its own local scan and stores its assertions in evaluation/browser_checks.json.
