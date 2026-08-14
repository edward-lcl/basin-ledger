from __future__ import annotations

from collections import Counter


def cohen_kappa(left: list[str], right: list[str]) -> float:
    if len(left) != len(right):
        raise ValueError("label lists must be the same length")
    n = len(left)
    if n == 0:
        raise ValueError("need at least one paired label")
    agree = sum(a == b for a, b in zip(left, right, strict=True))
    p_o = agree / n
    left_c = Counter(left)
    right_c = Counter(right)
    labels = set(left_c) | set(right_c)
    p_e = sum((left_c[k] / n) * (right_c[k] / n) for k in labels)
    if p_e == 1:
        return 1.0 if p_o == 1 else 0.0
    return (p_o - p_e) / (1 - p_e)
