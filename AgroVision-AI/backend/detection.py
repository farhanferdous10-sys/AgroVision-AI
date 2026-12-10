import io
import json
import threading
import time
import warnings
import numpy as np
import cv2
from PIL import Image, ImageOps, UnidentifiedImageError
from PIL.Image import open as pillow_open
from fastapi import HTTPException
from .config import ROOT, settings

METADATA = json.loads((ROOT / 'evaluation/export_metadata.json').read_text())
NAMES = {int(k): v for k, v in METADATA['names'].items()}


def classes():
    return [{'id': i, 'name': n, 'display_name': n.replace('_', ' ').title()} for i, n in NAMES.items()]


def decode_image(data):
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('error', Image.DecompressionBombWarning)
            with pillow_open(io.BytesIO(data)) as im:
                if im.format not in {'JPEG', 'PNG', 'WEBP'}:
                    raise HTTPException(415, 'Use a JPEG, PNG, or WebP image.')
                if im.width * im.height > settings.max_image_pixels:
                    raise HTTPException(413, 'Image exceeds the 20 megapixel limit.')
                im.verify()
            with pillow_open(io.BytesIO(data)) as im:
                return ImageOps.exif_transpose(im).convert('RGB')
    except HTTPException:
        raise
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError, Image.DecompressionBombWarning):
        raise HTTPException(422, 'The image is corrupted or cannot be decoded.')


class Detector:
    def __init__(self):
        self.model = None
        self.lock = threading.Lock()
        self.error = None

    def load(self):
        import torch
        from ultralytics import YOLO
        torch.set_num_threads(settings.torch_threads)
        self.model = YOLO(settings.model_path, task='detect')
        # Warm up once; TorchScript metadata is validated after backend initialization.
        self.model.predict(np.zeros((640, 640, 3), dtype=np.uint8), device='cpu', verbose=False)
        actual = {int(k): v for k, v in self.model.names.items()}
        if actual != NAMES:
            self.model = None
            raise RuntimeError('Model class metadata does not match verified archive metadata.')

    def predict(self, image, threshold):
        if self.model is None:
            raise HTTPException(503, 'The trained model is unavailable. Check server startup logs.')
        if not self.lock.acquire(blocking=False):
            raise HTTPException(429, 'Inference is busy. Please retry shortly.')
        try:
            start = time.perf_counter()
            # OpenCV conversion preserves Ultralytics BGR ndarray convention.
            bgr = cv2.cvtColor(np.asarray(image), cv2.COLOR_RGB2BGR)
            prediction = self.model.predict(bgr, conf=threshold, imgsz=640, device='cpu', verbose=False, max_det=100)[0]
            elapsed = (time.perf_counter() - start) * 1000
            detections = []
            for box in prediction.boxes:
                class_id = int(box.cls.item())
                coords = [round(float(v), 2) for v in box.xyxy[0].tolist()]
                coords = [max(0, min(v, image.width if i % 2 == 0 else image.height)) for i, v in enumerate(coords)]
                detections.append({'class_id': class_id, 'class_name': NAMES[class_id],
                                   'confidence': round(float(box.conf.item()), 6), 'box': coords})
            return {'width': image.width, 'height': image.height, 'threshold': threshold,
                    'inference_ms': round(elapsed, 2), 'detections': detections,
                    'status': 'detected' if detections else 'inconclusive', 'model': 'YOLO26n',
                    'notice': 'Informational screening only. No detection does not establish a healthy leaf.'}
        finally:
            self.lock.release()


detector = Detector()
