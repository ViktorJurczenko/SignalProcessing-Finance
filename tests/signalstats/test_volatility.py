"""Tests for signalstats.volatility."""

import numpy as np
import pandas as pd
import pytest

from signalstats.volatility import periods_per_year, rolling_volatility


def daily(values, freq: str = "D") -> pd.Series:
    return pd.Series(values, index=pd.date_range("2023-01-02", periods=len(values), freq=freq))


# --- periods_per_year ---


def test_periods_per_year_of_calendar_days_is_365_25():
    # 366 samples, one per day: 365 steps over 365 days = 365 / (365 / 365.25) = 365.25.
    assert periods_per_year(daily(np.ones(366))) == pytest.approx(365.25, rel=1e-12)


def test_periods_per_year_of_weekdays_is_about_261():
    # Weekdays only, two years: 5/7 of 365.25 = 260.9 per year.
    assert periods_per_year(daily(np.ones(522), freq="B")) == pytest.approx(260.9, abs=0.5)


def test_periods_per_year_rejects_single_sample():
    with pytest.raises(ValueError, match="at least 2"):
        periods_per_year(daily([1.0]))


def test_periods_per_year_rejects_dates_spanning_no_time():
    series = pd.Series([1.0, 2.0], index=pd.DatetimeIndex(["2024-01-01", "2024-01-01"]))
    with pytest.raises(ValueError, match="positive"):
        periods_per_year(series)


# --- rolling_volatility ---


def test_rolling_volatility_matches_numpy_std_times_sqrt_periods():
    r = daily(np.random.default_rng(0).normal(0, 0.01, 100))
    vol = rolling_volatility(r, window=20, periods=252)
    for t in (19, 50, 99):
        expected = np.std(r.to_numpy()[t - 19 : t + 1], ddof=1) * np.sqrt(252)
        assert vol.iloc[t] == pytest.approx(expected, rel=1e-12)


def test_rolling_volatility_has_nan_until_window_is_full():
    vol = rolling_volatility(daily(np.random.default_rng(1).normal(size=30)), window=10)
    assert vol.iloc[:9].isna().all()
    assert vol.iloc[9:].notna().all()
    pd.testing.assert_index_equal(vol.index, daily(np.zeros(30)).index)


def test_rolling_volatility_is_causal():
    # Changing a future return must not change any earlier volatility.
    r = daily(np.random.default_rng(2).normal(size=50))
    changed = r.copy()
    changed.iloc[40] = 10.0
    before = rolling_volatility(r, 10, periods=252)
    after = rolling_volatility(changed, 10, periods=252)
    pd.testing.assert_series_equal(before.iloc[:40], after.iloc[:40])
    assert after.iloc[40] != before.iloc[40]


def test_rolling_volatility_infers_periods_from_calendar():
    # Calendar days give 365.25 samples per year (see periods_per_year).
    r = daily(np.random.default_rng(3).normal(size=366))
    inferred = rolling_volatility(r, 30)
    explicit = rolling_volatility(r, 30, periods=365.25)
    pd.testing.assert_series_equal(inferred, explicit, rtol=1e-12)


def test_rolling_volatility_of_constant_returns_is_zero():
    vol = rolling_volatility(daily(np.full(20, 0.001)), 5, periods=252)
    np.testing.assert_allclose(vol.iloc[4:], 0.0, atol=1e-18)


@pytest.mark.parametrize(
    ("values", "window", "periods", "match"),
    [
        (np.zeros(10), 1, 252, "window"),
        (np.array([0.1, np.nan, 0.2]), 2, 252, "NaN"),
        (np.zeros(10), 3, 0, "periods"),
    ],
    ids=["window-1", "nan", "periods-0"],
)
def test_rolling_volatility_rejects_invalid_arguments(values, window, periods, match):
    with pytest.raises(ValueError, match=match):
        rolling_volatility(daily(values), window, periods)
