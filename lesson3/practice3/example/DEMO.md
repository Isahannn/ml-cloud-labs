```bash
cd /example
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -U pip
python -m pip install -r requirements.txt
```

На Windows активация: 
```bash
.venv\Scripts\activate
```

```bash
pytest -q
python src/demo.py
```