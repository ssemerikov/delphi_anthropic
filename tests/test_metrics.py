import math
from delphi.lib.metrics import (
    i_cvi, s_cvi_ave, aiken_v, modified_kappa, pct_agreement, median, iqr,
)


def test_i_cvi_counts_relevant_on_4pt():
    # 8 of 10 panelists rate >=3 on a 4-pt scale -> 0.8
    assert i_cvi([4, 4, 3, 3, 4, 3, 2, 1, 4, 3]) == 0.8


def test_s_cvi_ave_is_mean_of_item_cvis():
    # item A I-CVI = 1.0 (all >=3); item B I-CVI = 0.5 -> mean 0.75
    assert s_cvi_ave([[4, 3, 4, 3], [4, 1, 3, 1]]) == 0.75


def test_aiken_v_full_agreement_is_one():
    assert aiken_v([4, 4, 4, 4], c=4, lo=1) == 1.0


def test_aiken_v_known_value():
    # ratings [4,3,3,2], lo=1, c=4 -> sum(r-1)=8 ; N*(c-1)=12 ; 8/12
    assert round(aiken_v([4, 3, 3, 2]), 4) == round(8 / 12, 4)


def test_modified_kappa_perfect():
    assert round(modified_kappa(1.0, n=10), 4) == 1.0


def test_pct_agreement_median_iqr():
    assert pct_agreement([4, 4, 3, 2], threshold=3) == 0.75
    assert median([1, 2, 3, 4]) == 2.5
    assert iqr([1, 2, 3, 4, 5, 6, 7, 8]) == 4.0
