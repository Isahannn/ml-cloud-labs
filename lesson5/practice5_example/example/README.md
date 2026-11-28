```bash
cd practice5_example/example
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -U pip
python -m pip install -r requirements.txt
pytest -q
python train_demo.py
```

```bash
export MODEL_PATH=artifacts/champion.joblib
uvicorn app:app --host 127.0.0.1 --port 8000
```

```bash
curl -s http://127.0.0.1:8000/healthz
curl -s http://127.0.0.1:8000/v1/score \
  -H 'content-type: application/json' \
  -d '{"request_id":"req-19f2","distance_km":12.5,"hour":18,"items":3,"rain":1,"courier_load":0.4}'
```
