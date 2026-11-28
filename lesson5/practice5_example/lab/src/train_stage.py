from pathlib import Path

import joblib
import pandas as pd
import yaml

from .const import FEATURES, SEED


def main():
    params = yaml.safe_load(Path("params.yaml").read_text())["train"]
    train = pd.read_parquet("data/prepared/train.parquet")
    from .models import build_model

    model = build_model("tree", params["max_depth"])
    model.fit(train[FEATURES], train["late"])
    Path("models").mkdir(parents=True, exist_ok=True)
    joblib.dump(model, "models/delay.pkl")
    print("train", "max_depth", params["max_depth"], "seed", SEED)


if __name__ == "__main__":
    main()
