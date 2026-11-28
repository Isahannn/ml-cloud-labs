from pydantic import BaseModel, ConfigDict, Field


class ScoreIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    request_id: str = Field(min_length=4, max_length=64)
    distance_km: float = Field(gt=0, le=100)
    hour: int = Field(ge=0, le=23)
    items: int = Field(ge=1, le=20)
    rain: int = Field(ge=0, le=1)
    courier_load: float = Field(ge=0, le=1)


class ScoreOut(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    request_id: str
    score: float
    decision: str
    model_digest: str
    fallback: bool
