"""Integration checks execute the real supplied YOLO weights; no fake predictions."""
import io
import json
import os
import tempfile
from pathlib import Path
import pytest
from PIL import Image

TEMP = tempfile.TemporaryDirectory(prefix='agrovision-tests-')
os.environ['DATABASE_URL'] = 'sqlite:///' + str(Path(TEMP.name) / 'tests.db').replace('\\', '/')
os.environ['GEMINI_API_KEY'] = ''
from fastapi.testclient import TestClient
from backend.main import app, rates
from backend.config import ROOT, settings
from backend.database import engine


@pytest.fixture(scope='session')
def client():
    with TestClient(app) as c:
        yield c
    engine.dispose()
    TEMP.cleanup()


@pytest.fixture(autouse=True)
def reset_rates():
    rates.clear()


def headers(client):
    response = client.post('/session')
    assert response.status_code == 201
    return {'Authorization': 'Bearer ' + response.json()['token']}


def image_bytes(color='white', size=(640, 640), fmt='PNG'):
    data = io.BytesIO()
    Image.new('RGB', size, color).save(data, format=fmt)
    return data.getvalue()


def test_model_metadata_and_readiness(client):
    assert client.get('/health').status_code == 200
    names = client.get('/classes').json()
    assert [c['id'] for c in names] == list(range(7))
    assert names[4]['name'] == 'lychee Healthy_Leaf'
    info = client.get('/model-info').json()
    assert info['completed_epochs'] == 107
    assert info['best_csv_epoch_by_map5095']['metrics/mAP50-95(B)'] == .65741


def test_real_inference_history_analytics_ownership_report_delete(client):
    a, b = headers(client), headers(client)
    image = (ROOT / 'evaluation/smoke_test_tile.jpg').read_bytes()
    r = client.post('/predict', headers=a, files={'file': ('validation.jpg', image, 'image/jpeg')}, data={'threshold': '.25'})
    assert r.status_code == 201, r.text
    result = r.json()
    assert result['detections']  # first annotated tile from supplied montage; smoke test only
    for d in result['detections']:
        x1,y1,x2,y2 = d['box']
        assert 0 <= x1 <= x2 <= result['width']
        assert 0 <= y1 <= y2 <= result['height']
        assert 0.25 <= d['confidence'] <= 1
    rid = result['id']
    assert client.get('/history',headers=a).json()['total'] == 1
    assert client.get('/history',headers=b).json()['items'] == []
    assert client.get(f'/history/{rid}',headers=b).status_code == 404
    assert client.get(f'/history/{rid}/report',headers=b).status_code == 404
    assert client.delete(f'/history/{rid}',headers=b).status_code == 404
    assert client.post('/advisor',headers=b,json={'detection_id':rid}).status_code == 404
    assert client.get(f'/history/{rid}/report',headers=a).json()['id'] == rid
    stats = client.get('/analytics',headers=a).json()
    assert stats['total_scans'] == 1 and stats['total_objects'] == len(result['detections'])
    assert stats['healthy_objects'] + stats['affected_objects'] == stats['total_objects']
    assert client.get('/history?q=NONEXISTENT',headers=a).json()['total'] == 0
    assert client.post('/advisor',headers=a,json={'detection_id':rid}).status_code == 503
    assert client.delete(f'/history/{rid}',headers=a).status_code == 204
    assert client.get('/analytics',headers=a).json()['total_scans'] == 0


def test_blank_is_not_healthy(client):
    h = headers(client)
    r = client.post('/predict',headers=h,files={'file':('blank.png',image_bytes(),'image/png')},data={'threshold':'.95'})
    assert r.status_code == 201
    assert r.json()['detections'] == [] and r.json()['status'] == 'inconclusive'


@pytest.mark.parametrize('data,status', [(b'not an image',422),(b'\x89PNG\r\n\x1a\n',422),(image_bytes(fmt='BMP'),415)])
def test_bad_uploads(client,data,status):
    assert client.post('/predict',headers=headers(client),files={'file':('bad.jpg',data,'image/jpeg')}).status_code == status


def test_limits_and_validation(client):
    h = headers(client)
    assert client.get('/history').status_code == 401
    assert client.get('/history',headers={'Authorization':'Bearer invalid'}).status_code == 401
    assert client.post('/predict',headers=h,files={'file':('x.png',image_bytes())},data={'threshold':2}).status_code == 422
    assert client.post('/predict',headers=h,files={'file':('big.jpg',b'x'*(settings.max_upload_bytes+1))}).status_code == 413
    assert client.get('/history?limit_count=1000',headers=h).status_code == 422
    assert client.post('/advisor',headers=h,json={'detection_id':'invalid','language':'fr'}).status_code == 422
    assert client.get('/history/not-a-uuid',headers=h).status_code == 422


def test_exif_orientation_and_pixel_limit(client):
    from backend.detection import decode_image
    im=Image.new('RGB',(80,40)); exif=im.getexif(); exif[274]=6
    buf=io.BytesIO(); im.save(buf,format='JPEG',exif=exif)
    decoded=decode_image(buf.getvalue())
    assert decoded.size == (40,80)
    h=headers(client)
    assert client.post('/predict',headers=h,files={'file':('huge.png',image_bytes(size=(5000,4100)))}).status_code == 413


def test_rate_limit_and_cors(client):
    for _ in range(10):
        assert client.post('/session').status_code == 201
    assert client.post('/session').status_code == 429
    good=client.options('/predict',headers={'Origin':'http://localhost:5173','Access-Control-Request-Method':'POST'})
    bad=client.options('/predict',headers={'Origin':'https://untrusted.example','Access-Control-Request-Method':'POST'})
    assert good.headers.get('access-control-allow-origin') == 'http://localhost:5173'
    assert 'access-control-allow-origin' not in bad.headers


def test_advisor_request_contract(monkeypatch):
    """HTTP transport stub tests context wiring only, NOT live Gemini success."""
    from backend import advisor
    captured={}
    import httpx
    def post(url, **kwargs):
        captured.update(kwargs)
        return httpx.Response(200,json={'candidates':[{'content':{'parts':[{'text':'Contract test response'}]},'finishReason':'STOP'}]},request=httpx.Request('POST',url))
    monkeypatch.setattr(advisor.settings,'gemini_api_key','test-only')
    monkeypatch.setattr(advisor.httpx,'post',post)
    result={'detections':[], 'status':'inconclusive'}
    assert advisor.generate_advice(result,'Explain','bn')['language']=='bn'
    sent=json.loads(captured['json']['contents'][0]['parts'][0]['text'])
    assert sent['verified_model_output']==result and sent['language']=='Bengali'


def test_multiple_detections_and_busy_inference(client):
    from backend.detection import detector
    h=headers(client)
    tile=Image.open(ROOT/'evaluation/val_batch0_labels.jpg').crop((0,0,960,480))
    buf=io.BytesIO(); tile.save(buf,format='PNG')
    r=client.post('/predict',headers=h,files={'file':('two-tiles.png',buf.getvalue(),'image/png')},data={'threshold':'.05'})
    assert r.status_code==201 and len(r.json()['detections'])>=2
    detector.lock.acquire()
    try:
        assert client.post('/predict',headers=h,files={'file':('blank.png',image_bytes())}).status_code==429
    finally:
        detector.lock.release()


def test_expired_session_and_cascade(client):
    import hashlib
    from backend.database import transaction, Visitor, Record
    h=headers(client)
    result=client.post('/predict',headers=h,files={'file':('blank.png',image_bytes())}).json()
    token_hash=hashlib.sha256(h['Authorization'][7:].encode()).hexdigest()
    with transaction() as db:
        db.get(Visitor,token_hash).expires_at=0
    assert client.get('/history',headers=h).status_code==401
    client.post('/session')  # expires and cascades records
    with transaction() as db:
        assert db.get(Record,result['id']) is None


def test_chunked_body_limit(client):
    h=headers(client)
    def chunks():
        yield b'--boundary\r\nContent-Disposition: form-data; name="file"; filename="big.jpg"\r\nContent-Type: image/jpeg\r\n\r\n'
        for _ in range(10):
            yield b'x' * (1024 * 1024)
        yield b'\r\n--boundary--\r\n'
    r=client.post('/predict',headers={**h,'Content-Type':'multipart/form-data; boundary=boundary'},content=chunks())
    assert r.status_code==413, r.text
