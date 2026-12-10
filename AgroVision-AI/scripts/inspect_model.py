"""Inspect supplied weights and run CPU timing without retraining or downloading models."""
import hashlib
import json
import statistics
import time
import os
import tempfile
from pathlib import Path
import psutil
import torch
os.environ.setdefault('YOLO_CONFIG_DIR', tempfile.gettempdir())
os.environ.setdefault('YOLO_AUTOINSTALL', 'false')
from ultralytics import YOLO

ROOT=Path(__file__).resolve().parents[1]
torch.set_num_threads(2)
start=time.perf_counter()
model=YOLO(ROOT/'models/best.pt')
checkpoint=model.ckpt
metadata=json.loads((ROOT/'evaluation/export_metadata.json').read_text())
assert model.names == {int(k):v for k,v in metadata['names'].items()}
info={'class_names':model.names,'architecture':model.model.yaml.get('yaml_file'),
      'parameter_count':sum(p.numel() for p in model.model.parameters()),
      'checkpoint_epoch':checkpoint.get('epoch'), 'checkpoint_date':checkpoint.get('date'),
      'checkpoint_version':checkpoint.get('version'),
      'checkpoint_train_metrics':checkpoint.get('train_metrics'),
      'weights_sha256':hashlib.sha256((ROOT/'models/best.pt').read_bytes()).hexdigest(),
      'load_ms':round((time.perf_counter()-start)*1000,2)}
sample=ROOT/'evaluation/smoke_test_tile.jpg'
model.predict(sample,device='cpu',verbose=False)
times=[]
for _ in range(5):
    start=time.perf_counter(); results=model.predict(sample,device='cpu',verbose=False)
    times.append(round((time.perf_counter()-start)*1000,2))
info.update({'timing_sample':'first 480x480 annotated tile of supplied val_batch0_labels.jpg; not independent test data',
             'warm_runs_ms':times,'median_warm_ms':statistics.median(times),
             'process_rss_mb':round(psutil.Process().memory_info().rss/1024**2,1),
             'torch_threads':2,'device':'cpu','objects_in_smoke_test':len(results[0].boxes)})
(ROOT/'evaluation/model_inspection.json').write_text(json.dumps(info,indent=2,default=str))
print(json.dumps(info,indent=2,default=str))
