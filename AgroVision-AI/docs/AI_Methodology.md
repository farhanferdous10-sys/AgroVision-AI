# AI methodology and evidence

## Source artifact

The user supplied `lychee leaf disease detection (Yolo26n).zip`. `evaluation/archive_manifest.json` records every non-directory entry, byte count and SHA-256. The archive contains duplicate `train/` and `content/my_model/train/` trees, duplicate standalone model checkpoints, training batches, validation label/prediction montages, curves, confusion matrices, results.csv, args.yaml, and best/last weights. Only one copy of each evaluation artifact and the best native/TorchScript weights is shipped in this repository.

The export's embedded `best/extra/config.txt` was read without executing a model. It identifies YOLO26n, Ultralytics 8.4.60, detection task, stride 32, 640 × 640 input, batch 1, RGB channels 3 and end-to-end mode. `export_metadata.json` is that metadata. `scripts/inspect_model.py` separately loads the native checkpoint, verifies its exact names, records parameter count and checkpoint metrics, and runs CPU smoke measurements.

## Verified class IDs

| ID | Exact native label |
|---|---|
| 0 | lychee Curl_Leaf |
| 1 | lychee Deficiency_Leaf |
| 2 | lychee Felt_Leaf |
| 3 | lychee Fungal_Leaf_Spot |
| 4 | lychee Healthy_Leaf |
| 5 | lychee Leaf_Blight |
| 6 | lychee Leaf_Gall |

## Training evidence

`args.yaml` specifies `yolo26n.pt`, 120 epochs, patience 20, batch 16, image size 640, seed 0, pretrained initialization, deterministic mode, and the Colab dataset path `/content/Lychee-Disease-Detection-2/data.yaml`. The actual CSV contains 107 epochs. Early stopping is consistent with the configuration and history, but no separate trainer console log was supplied, so it is not asserted as an independently observed event.

The best recorded validation mAP50-95 is 0.65741 at epoch 87, with precision 0.96161, recall 0.97663 and mAP50 0.99126. The UI labels these as the best CSV epoch, avoiding an unsupported claim that a new evaluation reproduced them. The stripped checkpoint may have epoch -1; its `train_metrics` are retained in model_inspection.json for comparison. No single overall classification accuracy is inferred from these detection metrics.

## Inference pipeline

Upload bytes are capped at 8 MB. Pillow validates JPEG/PNG/WebP content, rejects corrupted and oversized images, applies EXIF orientation and converts RGB. OpenCV converts to the BGR ndarray convention expected by Ultralytics. A singleton native YOLO model predicts on CPU with configurable confidence, input size 640 and at most 100 detections. Ultralytics handles resizing/letterboxing and returns boxes mapped to original oriented dimensions. The frontend uses an SVG viewBox with those dimensions, so overlays scale with the image at any screen size. Timing covers conversion and prediction, not upload and network latency.

The server serializes inference to bound CPU and memory pressure. Concurrent inference gets a retryable 429. The detector is loaded once at startup and checked against known class metadata. There is no fallback to another model and no fabricated detection response.

## Generative component

The client submits a stored record ID, question and language. The server loads the record only if it belongs to the authenticated private session, then submits its actual detections to Gemini. Prompts distinguish observations from diagnosis, constrain scope to lychee, prohibit inventing detections, and require uncertainty and expert confirmation. Empty detections remain inconclusive. Keys remain on the server; raw images are never sent to Gemini. The response is retained with its language, question, model identifier and time. Prompt constraints reduce but do not eliminate hallucination risk.

## Experimental limitations

The ZIP does not contain raw train/validation/test splits, data.yaml, a data license, a dataset card, or independent field samples. Sample sizes, leakage, geographical representativeness, per-class test metrics and field accuracy cannot be established from these artifacts alone. Existing plots and montages are reproduced as supplied, not presented as new experiments. Newly timed inference uses an annotated validation montage and is a functional/performance smoke check, not an accuracy study. Negative-image rejection and out-of-distribution recognition are not separate trained capabilities. D-RISE is omitted because a faithful mask-based implementation and runtime validation would require additional scope and CPU budget.

## References

- Ultralytics documentation: https://docs.ultralytics.com/
- Ultralytics licensing: https://www.ultralytics.com/license
- Google generateContent API: https://ai.google.dev/api/generate-content
- Primary experimental evidence: supplied archive; preserved under evaluation/.
