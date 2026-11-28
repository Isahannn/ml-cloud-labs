SEED = 2207
EXPERIMENT = "exp-delay-q1"
MODEL_NAME = "delay-risk"
FIXTURE_ID = "O-2207"
THRESHOLD = 0.45
DENY = 0.70
FN_COST = 50
FP_COST = 10
METRIC_AUC = "valid_auc"
METRIC_COST = "valid_cost"
METRIC_FIX = "fixture_score"
FEATURES = ["distance_km", "hour", "items", "rain", "courier_load"]
FIXTURE = {
    "distance_km": 12.5,
    "hour": 18,
    "items": 3,
    "rain": 1,
    "courier_load": 0.4,
}
RAW_PATH = "data/raw/orders.parquet"
