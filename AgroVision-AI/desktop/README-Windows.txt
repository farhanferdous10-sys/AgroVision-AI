AgroVision AI - Windows edition

1. Extract the entire ZIP to a folder on your computer.
2. Double-click AgroVisionAI.exe.
3. Wait for the model to load. Your default browser opens the application.
4. Upload a lychee leaf image and click Analyze leaf.

No Python, Node.js, terminal commands or paid service is needed for detection.
Keep the launcher window open while using the app. Close it to stop the service.
The app binds only to this computer: http://127.0.0.1:18765

IMPORTANT: Keep the _internal folder next to AgroVisionAI.exe. Do not run the
executable from inside the ZIP. The full extracted folder is the application.

AI advisor: click AI advisor settings in the launcher and enter your own Gemini
API key. Advice requires internet access and available Google quota. Detection,
history and analytics work locally without a key.

Your local history, optional key settings and logs are stored in:
%LOCALAPPDATA%\AgroVisionAI
The key is stored in your Windows user folder as plaintext configuration. Do not
share that folder or its .env file. Uploaded images are not retained by the app.

Existing browser-development history is separate from this desktop edition.
Session access still depends on the browser profile and the 30-day session.

This is a locally built, unsigned Windows x64 executable. Windows may identify
it as an unrecognized publisher. It has no code-signing certificate. Source and
license information are included with this release. Do not disable antivirus.

If startup fails, use Open data folder and inspect desktop.log. Another app using
port 18765 must be closed before starting AgroVision AI. Initial startup can take
longer on older computers. The bundled CPU inference libraries make this package
larger than an ordinary small desktop utility.

This model supports only lychee leaf observations. No detection is inconclusive,
not proof of a healthy leaf. Seek expert confirmation for uncertain findings.
