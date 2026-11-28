#!/usr/bin/env python3
import argparse
import os

import mlflow

from src.const import EXPERIMENT
from src.data import data_sha, make_frames
from src.tracking import log_run

SERIES = [
    {"name": "R-2201", "family": "const", "max_depth": None},
    {"name": "R-2202", "family": "logreg", "max_depth": None},
    {"name": "R-2207", "family": "tree", "max_depth": 3},
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", default="")
    parser.add_argument("--series", action="store_true")
    args = parser.parse_args()

    uri = os.environ.get("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db")
    mlflow.set_tracking_uri(uri)
    mlflow.set_experiment(EXPERIMENT)

    train_df, valid_df, _test = make_frames()
    # Март (_test) в fit и в метрики не входит.
    sha = data_sha(train_df, valid_df)
    print("data_sha", sha)
    if args.name:
        chosen = [cfg for cfg in SERIES if cfg["name"] == args.name]
        if not chosen:
            raise SystemExit("unknown run name " + args.name)
    else:
        chosen = SERIES
    for cfg in chosen:
        log_run(cfg, train_df, valid_df, sha)


if __name__ == "__main__":
    main()
