import hashlib
import json
import logging
import secrets
import threading
import time
import uuid
from collections import Counter, deque
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, File, Form, Header, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select, delete, text
from sqlalchemy.exc import SQLAlchemyError
from starlette.concurrency import run_in_threadpool
from .config import ROOT, settings
from .database import initialize, transaction, Visitor, Record, serialize, utcnow
from .detection import detector, classes, decode_image
from .advisor import generate_advice
from .schemas import AdvisorRequest
from .middleware import BodyLimitMiddleware

logger = logging.getLogger('agrovision')
rate_lock = threading.Lock()
rates = {}


def limit(key, maximum, seconds=60):
    now = time.monotonic()
    with rate_lock:
        for old in [k for k, v in rates.items() if not v or v[-1] < now - 3600]:
            del rates[old]
        if key not in rates and len(rates) >= 10000:
            raise HTTPException(429, 'Server request limit reached. Retry later.')
        bucket = rates.setdefault(key, deque())
        while bucket and bucket[0] < now - seconds:
            bucket.popleft()
        if len(bucket) >= maximum:
            raise HTTPException(429, 'Too many requests. Please wait before trying again.', headers={'Retry-After': str(seconds)})
        bucket.append(now)


@asynccontextmanager
async def lifespan(app):
    initialize()
    try:
        await run_in_threadpool(detector.load)
    except Exception:
        logger.exception('Failed to load the supplied model')
    yield


app = FastAPI(title='AgroVision AI', version='1.0.0', lifespan=lifespan)
app.add_middleware(BodyLimitMiddleware, maximum=settings.max_upload_bytes + 256 * 1024)
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins.split(','),
                   allow_methods=['GET', 'POST', 'DELETE'], allow_headers=['Authorization', 'Content-Type'])
app.mount('/evaluation', StaticFiles(directory=ROOT / 'evaluation'), name='evaluation')


@app.middleware('http')
async def safety_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['Referrer-Policy'] = 'no-referrer'
    if request.url.path != '/evaluation':
        response.headers['Cache-Control'] = 'no-store'
    return response


@app.exception_handler(SQLAlchemyError)
async def database_error(request, error):
    logger.error('Database operation failed: %s', type(error).__name__)
    return JSONResponse({'detail': 'Storage is unavailable. Please retry later.'}, 503)


def owner(authorization: str = Header(default='')):
    if not authorization.startswith('Bearer ') or len(authorization) > 200:
        raise HTTPException(401, 'A private session is required.')
    token_hash = hashlib.sha256(authorization[7:].encode()).hexdigest()
    with transaction() as db:
        visitor = db.get(Visitor, token_hash)
        if visitor is None or visitor.expires_at < time.time():
            raise HTTPException(401, 'Session expired or invalid. Start a new session.')
    limit('user:' + token_hash, 90)
    return token_hash


def owned_record(db, record_id, user):
    record = db.scalar(select(Record).where(Record.id == str(record_id), Record.owner == user))
    if record is None:
        raise HTTPException(404, 'Detection not found in this session.')
    return record


@app.post('/session', status_code=201)
def create_session(request: Request):
    limit('session:global', 100)
    limit('session:' + (request.client.host if request.client else 'unknown'), 10)
    token = secrets.token_urlsafe(32)
    with transaction() as db:
        db.execute(delete(Visitor).where(Visitor.expires_at < time.time()))
        db.add(Visitor(token_hash=hashlib.sha256(token.encode()).hexdigest(),
                       expires_at=time.time() + settings.session_days * 86400))
    return {'token': token, 'expires_in_days': settings.session_days}


@app.get('/health')
def health():
    with transaction() as db:
        db.execute(text('SELECT 1'))
    ready = detector.model is not None
    return JSONResponse({'status': 'ok' if ready else 'degraded', 'model_loaded': ready,
                         'database': 'available', 'advisor_configured': bool(settings.gemini_api_key)}, 200 if ready else 503)


@app.get('/classes')
def get_classes():
    return classes()


@app.get('/model-info')
def model_info():
    summary = json.loads((ROOT / 'evaluation/training_summary.json').read_text())
    return {**summary, 'architecture': 'YOLO26n', 'image_size': 640, 'classes': classes(),
            'weights_sha256': hashlib.sha256((ROOT / 'models/best.pt').read_bytes()).hexdigest(),
            'limitations': ['Validation metrics are not field accuracy.', 'No independent test dataset was supplied.',
                           'Non-lychee images can produce false positives.', 'No detections is inconclusive.'],
            'figures': ['confusion_matrix_normalized.png', 'results.png', 'BoxPR_curve.png', 'val_batch0_pred.jpg']}


@app.post('/predict', status_code=201)
async def predict(file: UploadFile = File(...), threshold: float = Form(0.25, ge=0.05, le=0.95), user=Depends(owner)):
    limit('predict:' + user, 12)
    data = await file.read(settings.max_upload_bytes + 1)
    await file.close()
    if len(data) > settings.max_upload_bytes:
        raise HTTPException(413, 'Image must be 8 MB or smaller.')
    image = await run_in_threadpool(decode_image, data)
    result = await run_in_threadpool(detector.predict, image, threshold)
    record_id = str(uuid.uuid4())
    created_at = utcnow()
    result['image_sha256'] = hashlib.sha256(data).hexdigest()
    with transaction(user) as db:
        db.add(Record(id=record_id, owner=user, created_at=created_at, result=result, advisories=[]))
    return {**result, 'id': record_id, 'created_at': created_at, 'advisories': []}


@app.get('/history')
def history(q: str = '', class_id: int | None = None, offset: int = 0, limit_count: int = 20, user=Depends(owner)):
    if len(q) > 100 or offset < 0 or not 1 <= limit_count <= 100 or (class_id is not None and class_id not in range(7)):
        raise HTTPException(422, 'Invalid history filters.')
    with transaction(user) as db:
        records = db.scalars(select(Record).where(Record.owner == user).order_by(Record.created_at.desc())).all()
        items = [serialize(r) for r in records]
    items = [r for r in items if (not q or q.casefold() in json.dumps(r['detections']).casefold() or q in r['created_at'])
             and (class_id is None or any(d['class_id'] == class_id for d in r['detections']))]
    return {'total': len(items), 'items': items[offset:offset + limit_count]}


@app.get('/history/{record_id}')
def detail(record_id: uuid.UUID, user=Depends(owner)):
    with transaction(user) as db:
        return serialize(owned_record(db, record_id, user))


@app.delete('/history/{record_id}', status_code=204)
def remove(record_id: uuid.UUID, user=Depends(owner)):
    with transaction(user) as db:
        db.delete(owned_record(db, record_id, user))
    return Response(status_code=204)


@app.post('/advisor')
def advisor(body: AdvisorRequest, user=Depends(owner)):
    limit('advisor:' + user, 5)
    limit('advisor:global', 20)
    with transaction(user) as db:
        result = dict(owned_record(db, body.detection_id, user).result)
    advice = generate_advice(result, body.question, body.language)
    advice['created_at'] = utcnow()
    with transaction(user) as db:
        record = owned_record(db, body.detection_id, user)
        record.advisories = (record.advisories + [advice])[-20:]
    return advice


@app.get('/analytics')
def analytics(user=Depends(owner)):
    with transaction(user) as db:
        records = db.scalars(select(Record).where(Record.owner == user)).all()
        items = [serialize(r) for r in records]
    boxes = [d for r in items for d in r['detections']]
    distribution = Counter(d['class_name'] for d in boxes)
    activity = Counter(r['created_at'][:10] for r in items)
    return {'total_scans': len(items), 'total_objects': len(boxes),
            'inconclusive_scans': sum(not r['detections'] for r in items),
            'healthy_objects': sum(d['class_id'] == 4 for d in boxes),
            'affected_objects': sum(d['class_id'] != 4 for d in boxes),
            'average_confidence': sum(d['confidence'] for d in boxes) / len(boxes) if boxes else None,
            'distribution': dict(distribution), 'activity': dict(sorted(activity.items())),
            'most_frequent': distribution.most_common(1)[0][0] if boxes else None}


@app.get('/history/{record_id}/report')
def report(record_id: uuid.UUID, user=Depends(owner)):
    with transaction(user) as db:
        record = serialize(owned_record(db, record_id, user))
    return Response(json.dumps(record, indent=2, ensure_ascii=False), media_type='application/json',
                    headers={'Content-Disposition': f'attachment; filename="agrovision-{record_id}.json"'})
