from src.const import DENY, THRESHOLD


def decide(score, step=THRESHOLD, deny=DENY):
    if score >= deny:
        return "deny"
    if score >= step:
        return "step-up"
    return "allow"


def fallback_input(body):
    return body.distance_km


def fallback_for(distance_km):
    if distance_km > 20:
        return -1.0, "step-up"
    return -1.0, "allow"


def row_vector(payload, columns):
    return [payload[name] for name in columns]
