# User guide

1. Open AgroVision AI and choose **Leaf detection**.
2. Photograph only a lychee leaf in even light, close enough to see symptoms, without severe blur or glare. Keep the entire leaf visible. Use **Browse images**, drag-and-drop, or **Use camera** on a supported phone. JPEG, PNG and WebP are supported, up to 8 MB and 20 megapixels. Convert HEIC images before uploading.
3. Keep the default 25% confidence threshold for an initial observation. Raising it hides weaker detections; it does not improve the underlying model or confirm the diagnosis.
4. Select **Analyze leaf**. The results show boxes, object count, model confidence and inference time. Toggle boxes to compare the original image. Each number corresponds to a listed finding.
5. If there are no detections, the result is inconclusive. Try better lighting and framing, or ask an agricultural expert. Do not treat the result as healthy.
6. Choose **Report** to download JSON, or **Print / PDF** to save the visible result through your browser. This preserves your selected image in the printed page; the server does not retain it.
7. Open **AI advisor**, select English or Bengali, and ask about descriptions, symptoms, possible causes, prevention, management or next steps. Your question and actual stored model findings are sent to Gemini. Advice appears only when the operator has configured valid credentials. It is not a professional diagnosis or a prescription.
8. Use **My history** to search conditions/dates, filter a class, view a report, open its advisor or delete it. Deletion removes that record and its advice. A confirmation prevents accidental deletion.
9. **Analytics** counts your own scans and detected objects. Multiple objects in one photo are counted separately. The activity chart uses UTC dates. These numbers are not estimates of orchard disease prevalence.
10. **About the model** shows original validation evidence and limitations. Click a figure to inspect it at full resolution.

Keep the browser profile and local storage to preserve session access. Sessions expire after 30 days by default. Download important reports. No account recovery or cross-device history is claimed. Always seek a qualified local agricultural professional for persistent, severe or uncertain symptoms.
