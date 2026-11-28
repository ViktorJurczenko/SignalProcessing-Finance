"""Tests for signalstats.log_returns."""

import numpy as np
import pandas as pd
import pytest

from signalstats.log_returns import cumulative_growth, to_log_price, to_log_return


def series(values, start: str = "2024-01-01") -> pd.Series:
    return pd.Series(values, index=pd.date_range(start, periods=len(values)), dtype=float)


def test_log_return_matches_hand_computed_values():
    # 100 -> 110 -> 99: ln(1.1) and ln(0.9), computed independently of the code under test.
    returns = to_log_return(series([100.0, 110.0, 99.0]))
    assert np.isnan(returns.iloc[0])
    np.testing.assert_allclose(returns.iloc[1:], [np.log(1.1), np.log(0.9)], rtol=1e-15)


def test_log_return_keeps_index_and_labels_return_with_period_end_date():
    # Guards against pandas index alignment dividing each date by itself (all zeros), and against
    # a return being labelled with the start of its period, which would leak it one day early.
    prices = series([100.0, 200.0])
    returns = to_log_return(prices)
    pd.testing.assert_index_equal(returns.index, prices.index)
    assert returns.loc["2024-01-02"] == pytest.approx(np.log(2.0), rel=1e-15)


def test_log_returns_sum_to_log_of_total_growth():
    # The defining property of log returns: they add over time. Tolerance ~1e-12 covers float
    # rounding over a few hundred additions.
    rng = np.random.default_rng(0)
    prices = series(100.0 * np.exp(np.cumsum(rng.normal(0.0, 0.01, 500))))
    total = to_log_return(prices).sum()  # sum() skips the leading NaN
    assert total == pytest.approx(np.log(prices.iloc[-1] / prices.iloc[0]), abs=1e-12)


def test_log_return_is_scale_invariant():
    # Only ratios between days matter, as with Yahoo's adjusted prices.
    prices = series([24.05, 24.22, 24.28, 24.53])
    pd.testing.assert_series_equal(to_log_return(prices), to_log_return(1000.0 * prices))


def test_constant_prices_give_zero_returns():
    returns = to_log_return(series([50.0, 50.0, 50.0]))
    assert (returns.iloc[1:] == 0.0).all()


@pytest.mark.parametrize(
    ("values", "expected_len"),
    [([], 0), ([100.0], 1)],
    ids=["empty", "single-price"],
)
def test_too_short_series_give_no_finite_return(values, expected_len):
    returns = to_log_return(series(values))
    assert len(returns) == expected_len
    assert returns.isna().all()


def test_irregular_trading_days_use_previous_row_not_calendar_day():
    # Friday -> Monday is one trading-day return, not three calendar days with gaps.
    prices = pd.Series([100.0, 105.0], index=pd.DatetimeIndex(["2024-01-05", "2024-01-08"]))
    assert to_log_return(prices).loc["2024-01-08"] == pytest.approx(np.log(1.05), rel=1e-15)


def test_rejects_dataframe():
    frame = pd.DataFrame({"Close": [1.0, 2.0]})
    with pytest.raises(TypeError, match="pd.Series"):
        to_log_return(frame)


@pytest.mark.parametrize(
    "index",
    [
        pd.DatetimeIndex(["2024-01-02", "2024-01-01", "2024-01-03"]),
        pd.DatetimeIndex(["2024-01-01", "2024-01-01", "2024-01-02"]),
    ],
    ids=["unsorted", "duplicate-date"],
)
def test_rejects_index_that_is_not_strictly_increasing(index):
    with pytest.raises(ValueError, match="strictly increasing"):
        to_log_return(pd.Series([1.0, 2.0, 3.0], index=index))


def test_rejects_nan_so_no_return_is_silently_lost():
    # A NaN (e.g. a weekend row of load_closes) would erase the returns on both sides of it.
    with pytest.raises(ValueError, match="NaN"):
        to_log_return(series([100.0, np.nan, 102.0]))


@pytest.mark.parametrize("bad", [0.0, -5.0, np.inf], ids=["zero", "negative", "inf"])
def test_rejects_prices_with_no_finite_log(bad):
    with pytest.raises(ValueError, match="finite and strictly positive"):
        to_log_return(series([100.0, bad, 102.0]))


# --- to_log_price ---


def test_log_price_is_natural_log_with_same_index():
    prices = series([1.0, np.e, 100.0])
    log_p = to_log_price(prices)
    np.testing.assert_allclose(log_p, [0.0, 1.0, np.log(100.0)], rtol=1e-15)
    pd.testing.assert_index_equal(log_p.index, prices.index)


@pytest.mark.parametrize(
    "prices",
    [series([1.0, -1.0]), series([1.0, np.nan]), pd.DataFrame({"Close": [1.0, 2.0]})],
    ids=["negative", "nan", "dataframe"],
)
def test_log_price_applies_same_checks_as_log_return(prices):
    with pytest.raises((TypeError, ValueError)):
        to_log_price(prices)


# --- cumulative_growth ---


def test_cumulative_growth_equals_price_ratio_to_first_price():
    # Independent reference: growth of 1 unit is P_t / P_0.
    prices = series([24.05, 24.22, 23.90, 25.10, 26.00])
    growth = cumulative_growth(to_log_return(prices))
    np.testing.assert_allclose(growth, prices / prices.iloc[0], rtol=1e-12)
    pd.testing.assert_index_equal(growth.index, prices.index)


def test_cumulative_growth_starts_at_one_even_if_first_return_is_known():
    # A slice of returns starts mid-history: its first return belongs to the period before the
    # investment, so it is ignored.
    growth = cumulative_growth(series([0.5, np.log(2.0)]))
    np.testing.assert_allclose(growth, [1.0, 2.0], rtol=1e-15)


def test_cumulative_growth_does_not_modify_its_input():
    returns = series([np.nan, 0.1])
    cumulative_growth(returns)
    assert np.isnan(returns.iloc[0])


def test_cumulative_growth_of_single_value_is_one():
    assert cumulative_growth(series([np.nan])).tolist() == [1.0]


def test_cumulative_growth_rejects_nan_after_first_value():
    # A NaN mid-series would silently reset or break the running sum.
    with pytest.raises(ValueError, match="NaN"):
        cumulative_growth(series([np.nan, 0.1, np.nan, 0.2]))


def test_cumulative_growth_rejects_empty_and_non_series():
    with pytest.raises(ValueError, match="empty"):
        cumulative_growth(series([]))
    with pytest.raises(TypeError):
        cumulative_growth(np.array([0.1, 0.2]))
