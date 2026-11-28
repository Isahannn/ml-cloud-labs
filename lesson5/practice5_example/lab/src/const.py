import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from variants import get_variant


def _active():
    path = _ROOT / "variant.txt"
    if not path.is_file():
        raise RuntimeError(
            "Нет variant.txt. Сначала: python show_variant.py НОМЕР  (номер 1–15)"
        )
    return get_variant(path.read_text().strip())


_V = _active()

VARIANT_ID = _V["id"]
SEED = _V["seed"]
N_EACH = _V["n_each"]
EXPERIMENT = _V["experiment"]
MODEL_NAME = _V["model_name"]
FIXTURE_ID = _V["fixture_id"]
THRESHOLD = _V["threshold"]
DENY = _V["deny"]
FN_COST = _V["fn_cost"]
FP_COST = _V["fp_cost"]
FALLBACK_KM = _V["fallback_km"]
TREE_DEPTH = _V["tree_depth"]
RUN_CONST = _V["run_const"]
RUN_LOGREG = _V["run_logreg"]
RUN_TREE = _V["run_tree"]
METRIC_AUC = "valid_auc"
METRIC_COST = "valid_cost"
METRIC_FIX = "fixture_score"
FEATURES = ["distance_km", "hour", "items", "rain", "courier_load"]
FIXTURE = dict(_V["fixture"])
RAW_PATH = "data/raw/orders.parquet"
