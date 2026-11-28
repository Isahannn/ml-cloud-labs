import json


def build_audit(response, bundle):
    """Карточка одного ответа сервиса: какой файл ответил, из какого run, на каком снимке данных.

    fallback=True -> цепочки нет: run_id, data_sha, owner_metric = None, бандл игнорируется.
    Иначе цепочка берётся из бандла, digest ответа обязан совпасть с digest бандла.
    Алиас (champion, @) конкретный ответ не обозначает и в карточку не попадает.
    """
    if bool(response.get("fallback")):
        card = {
            "request_id": response["request_id"],
            "model_digest": response["model_digest"],
            "run_id": None,
            "data_sha": None,
            "owner_metric": None,
            "decision": response["decision"],
            "fallback": True,
            "lineage_complete": False,
        }
    else:
        if bundle is None:
            raise ValueError("bundle required when fallback is false")
        if response["model_digest"] != bundle["digest"]:
            raise ValueError(
                "digest mismatch: response {0} != bundle {1}".format(
                    response["model_digest"], bundle["digest"]
                )
            )
        card = {
            "request_id": response["request_id"],
            "model_digest": bundle["digest"],
            "run_id": bundle["run_id"],
            "data_sha": bundle["data_sha"],
            "owner_metric": "valid_cost",
            "decision": response["decision"],
            "fallback": False,
            "lineage_complete": True,
        }
    blob = json.dumps(card, ensure_ascii=False)
    if "champion" in blob or "@" in blob:
        raise ValueError("alias is not an identity")
    return card
