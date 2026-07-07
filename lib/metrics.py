"""Content-validity statistics for the simulated Delphi (pure functions).

All functions operate on a list of integer ratings (1..c) given by the panel
for a single item on a single dimension, or on a matrix of such lists.
"""
from __future__ import annotations
import math
import statistics
from typing import Sequence


def i_cvi(ratings: Sequence[int], relevant_min: int = 3) -> float:
    """Item-level content validity index.

    Proportion of panelists rating the item >= relevant_min. On a 4-point
    scale, categories 3-4 ("quite"/"highly") count as endorsing the item.
    """
    if not ratings:
        return 0.0
    return sum(1 for r in ratings if r >= relevant_min) / len(ratings)


def s_cvi_ave(item_ratings: Sequence[Sequence[int]], relevant_min: int = 3) -> float:
    """Scale-level CVI / Average = mean of the item I-CVIs."""
    icvis = [i_cvi(r, relevant_min) for r in item_ratings]
    return sum(icvis) / len(icvis) if icvis else 0.0


def aiken_v(ratings: Sequence[int], c: int = 4, lo: int = 1) -> float:
    """Aiken's V = sum(r - lo) / (N * (c - 1)); c = number of scale categories."""
    n = len(ratings)
    if n == 0:
        return 0.0
    return sum(r - lo for r in ratings) / (n * (c - 1))


def modified_kappa(icvi: float, n: int, pe_half: float = 0.5) -> float:
    """Modified kappa for one item (Polit, Beck & Owen, 2007).

    k* = (I-CVI - Pc) / (1 - Pc), with chance agreement
    Pc = C(N, A) * 0.5^N and A = round(I-CVI * N).
    """
    a = round(icvi * n)
    pc = math.comb(n, a) * (pe_half ** n)
    if pc >= 1.0:
        return 1.0
    return (icvi - pc) / (1 - pc)


def pct_agreement(ratings: Sequence[int], threshold: int = 3) -> float:
    """Proportion of ratings at or above threshold."""
    if not ratings:
        return 0.0
    return sum(1 for r in ratings if r >= threshold) / len(ratings)


def median(xs: Sequence[float]) -> float:
    return float(statistics.median(xs))


def iqr(xs: Sequence[float]) -> float:
    """Inter-quartile range via Tukey's median-of-halves (hinges).

    The standard, unambiguous method for the small integer panels used in
    Delphi consensus reporting: Q1 = median of the lower half, Q3 = median of
    the upper half (the central value is excluded from both halves when N is
    odd).
    """
    n = len(xs)
    if n < 2:
        return 0.0
    s = sorted(xs)
    half = n // 2
    lower = s[:half]
    upper = s[half + 1:] if n % 2 else s[half:]
    return float(statistics.median(upper) - statistics.median(lower))
