from pathlib import Path

import pandas as pd
import yaml

from .const import RAW_PATH


def main():
    params = yaml.safe_load(Path("params.yaml").read_text())["prepare"]
    frame = pd.read_parquet(RAW_PATH)
    train = frame.loc[frame["snapshot_month"] == 1].copy()
    valid = frame.loc[frame["snapshot_month"] == 2].copy()
    out = Path("data/prepared")
    out.mkdir(parents=True, exist_ok=True)
    train.to_parquet(out / "train.parquet", index=False)
    valid.to_parquet(out / "valid.parquet", index=False)
    (out / "seed.txt").write_text(str(params["seed"]))
    print("prepare", len(train), len(valid), "held_out_month", 3)


if __name__ == "__main__":
    main()
