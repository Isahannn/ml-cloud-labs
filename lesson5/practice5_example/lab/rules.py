from src.const import DENY, FALLBACK_KM, THRESHOLD


def decide(score, step=THRESHOLD, deny=DENY):
    if score >= deny:
        return "deny"
    if score >= step:
        return "step-up"
    return "allow"


def fallback_input(body):
    """Поле тела запроса, по которому считается fallback: дистанция заказа."""
    return body.distance_km


def fallback_for(distance_km):
    """Нет модели: distance_km > FALLBACK_KM -> (-1.0, "step-up"), иначе (-1.0, "allow").

    score = -1.0 — явный маркер «это не вероятность модели», а не пустое значение.
    """
    if float(distance_km) > FALLBACK_KM:
        return -1.0, "step-up"
    return -1.0, "allow"


def row_vector(payload, columns):
    """Список чисел строго по именам columns, порядок ключей в payload не важен."""
    missing = [name for name in columns if name not in payload]
    if missing:
        raise KeyError("missing features: {0}".format(missing))
    return [payload[name] for name in columns]
