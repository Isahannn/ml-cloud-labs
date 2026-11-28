from pathlib import Path

import joblib

from .const import FEATURES
from .data import fixture_frame
from .models import predict_proba_pos


class ModelState(object):
    def __init__(self):
        self.bundle = None
        self.model = None
        self.columns = None
        self.digest = None
        self.ready = False

    def load(self, path):
        path = Path(path)
        if not path.is_file():
            raise FileNotFoundError(str(path))
        bundle = joblib.load(path)
        if list(bundle["columns"]) != list(FEATURES):
            raise ValueError("columns_mismatch")
        score = float(predict_proba_pos(bundle["model"], fixture_frame())[0])
        if abs(score - float(bundle["fixture_score"])) > 1e-6:
            raise ValueError("fixture_failed")
        self.bundle = bundle
        self.model = bundle["model"]
        self.columns = list(bundle["columns"])
        self.digest = bundle["digest"]
        self.ready = True
        return score


STATE = ModelState()
