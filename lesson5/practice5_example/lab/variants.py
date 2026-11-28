"""15 вариантов лабораторной. Числа индивидуальные, алгоритм общий.

Чужой data_sha и fixture_score не подходят.
Вариант 0 не существует: пример с пары — это O-2207 в practice5_example/example.
"""


def _build():
    specs = [
        # dist, hour, items, rain, load, thr, deny, fn, fp, fb_km, depth, n_each
        (8.5, 9, 2, 0, 0.20, 0.40, 0.70, 40, 8, 15, 3, 320),
        (14.0, 21, 4, 1, 0.55, 0.42, 0.75, 60, 10, 18, 2, 360),
        (6.2, 7, 1, 0, 0.15, 0.38, 0.68, 45, 12, 12, 4, 400),
        (22.0, 23, 6, 1, 0.80, 0.48, 0.80, 70, 15, 25, 3, 280),
        (11.4, 14, 3, 0, 0.33, 0.44, 0.72, 55, 9, 16, 2, 440),
        (18.7, 2, 5, 1, 0.61, 0.36, 0.66, 80, 14, 22, 4, 300),
        (9.9, 11, 2, 0, 0.27, 0.50, 0.78, 35, 7, 14, 3, 380),
        (27.5, 19, 7, 1, 0.90, 0.41, 0.73, 90, 18, 30, 2, 340),
        (4.4, 6, 1, 0, 0.05, 0.33, 0.62, 48, 11, 10, 4, 420),
        (16.8, 16, 4, 1, 0.48, 0.46, 0.77, 65, 13, 20, 3, 360),
        (13.3, 8, 3, 0, 0.22, 0.39, 0.69, 52, 10, 17, 2, 400),
        (19.1, 22, 5, 1, 0.72, 0.43, 0.74, 75, 16, 24, 4, 320),
        (7.7, 13, 2, 0, 0.18, 0.37, 0.67, 42, 9, 13, 3, 280),
        (24.6, 17, 6, 1, 0.84, 0.49, 0.81, 85, 20, 28, 2, 440),
        (10.1, 10, 3, 0, 0.41, 0.45, 0.76, 58, 12, 19, 4, 360),
    ]
    variants = {}
    for index, row in enumerate(specs, start=1):
        dist, hour, items, rain, load, thr, deny, fn, fp, fb_km, depth, n_each = row
        seed = 3000 + index * 13
        variants[index] = {
            "id": index,
            "seed": seed,
            "fixture_id": "O-{0}".format(seed),
            "fixture": {
                "distance_km": dist,
                "hour": hour,
                "items": items,
                "rain": rain,
                "courier_load": load,
            },
            "threshold": thr,
            "deny": deny,
            "fn_cost": fn,
            "fp_cost": fp,
            "fallback_km": fb_km,
            "tree_depth": depth,
            "n_each": n_each,
            "experiment": "exp-delay-v{0:02d}".format(index),
            "model_name": "delay-risk-v{0:02d}".format(index),
            "run_const": "R-{0:02d}01".format(index),
            "run_logreg": "R-{0:02d}02".format(index),
            "run_tree": "R-{0:02d}07".format(index),
        }
    return variants


VARIANTS = _build()


def get_variant(n):
    try:
        n = int(n)
    except (TypeError, ValueError):
        raise SystemExit("Номер варианта должен быть целым от 1 до 15")
    if n not in VARIANTS:
        raise SystemExit("Номер варианта должен быть от 1 до 15, получено {0}".format(n))
    return VARIANTS[n]
