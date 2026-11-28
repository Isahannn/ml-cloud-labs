Из главной директории:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -U pip
python -m pip install -r requirements.txt
```

На Windows:

```powershell
.venv\Scripts\activate
```

```bash
python example/demo.py
```

```bash
python -m pytest -q lab/tests
python -m lab.run_lab --variant 7
```

```bash
python -m json.tool artifacts/lab_passport.json
```