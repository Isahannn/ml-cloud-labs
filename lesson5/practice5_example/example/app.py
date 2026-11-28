import os
from contextlib import asynccontextmanager

import pandas as pd
from fastapi import FastAPI, HTTPException

from rules import decide, fallback_for, fallback_input, row_vector
from schema import ScoreIn, ScoreOut
from src.model_io import STATE
from src.models import predict_proba_pos


def _model_path():
    return os.environ.get("MODEL_PATH", "artifacts/champion.joblib")


@asynccontextmanager
async def lifespan(app):
    STATE.bundle = None
    STATE.ready = False
    try:
        STATE.load(_model_path())
    except (FileNotFoundError, ValueError, KeyError, OSError):
        STATE.bundle = None
        STATE.ready = False
    yield


def build_app():
    app = FastAPI(title="delay-risk", lifespan=lifespan)

    @app.get("/healthz")
    def healthz():
        if not STATE.ready:
            raise HTTPException(status_code=503, detail="model_not_loaded")
        return {
            "status": "ok",
            "model_digest": STATE.digest,
            "fixture_id": STATE.bundle["fixture_id"],
            "fixture_score": STATE.bundle["fixture_score"],
        }

    @app.post("/v1/score", response_model=ScoreOut)
    def score(body: ScoreIn):
        if not STATE.ready:
            fallback_score, decision = fallback_for(fallback_input(body))
            return ScoreOut(
                request_id=body.request_id,
                score=fallback_score,
                decision=decision,
                model_digest="rules-v1",
                fallback=True,
            )
        values = row_vector(body.model_dump(), STATE.columns)
        frame = pd.DataFrame([values], columns=STATE.columns)
        proba = float(predict_proba_pos(STATE.model, frame)[0])
        return ScoreOut(
            request_id=body.request_id,
            score=proba,
            decision=decide(
                proba,
                STATE.bundle["threshold_step"],
                STATE.bundle["threshold_deny"],
            ),
            model_digest=STATE.digest,
            fallback=False,
        )

    return app


app = build_app()
