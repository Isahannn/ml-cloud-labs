import hashlib
import pickle

from .const import DENY, FEATURES, FIXTURE_ID, THRESHOLD


def make_bundle(model, fixture_score, run_id, data_sha):
    digest = hashlib.sha256(pickle.dumps(model)).hexdigest()[:12]
    return {
        "model": model,
        "columns": list(FEATURES),
        "threshold_step": THRESHOLD,
        "threshold_deny": DENY,
        "fixture_id": FIXTURE_ID,
        "fixture_score": float(fixture_score),
        "digest": digest,
        "run_id": run_id,
        "data_sha": data_sha,
        "owner_metric": "valid_cost",
    }
