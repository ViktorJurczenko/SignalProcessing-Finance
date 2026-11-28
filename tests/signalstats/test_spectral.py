"""Tests for signalstats.spectral."""

import numpy as np
import pandas as pd
import pytest

from signalstats.spectral import autocorrelation, power_spectral_density, white_noise_band


def ar1(phi: float, n: int, seed: int) -> np.ndarray:
    """An AR(1) process x_t = phi x_{t-1} + e_t, whose autocorrelation at lag k is phi^k."""
    rng = np.random.default_rng(seed)
    e = rng.normal(size=n)
    x = np.empty(n)
    x[0] = e[0]
    for t in range(1, n):
        x[t] = phi * x[t - 1] + e[t]
    return x


# --- autocorrelation ---


def test_autocorrelation_matches_hand_computed_values():
    # x = 1..4: mean 2.5, deviations (-1.5, -0.5, 0.5, 1.5), sum of squares 5.
    # Lag 1: 0.75 - 0.25 + 0.75 = 1.25. Lag 2: -0.75 - 0.75 = -1.5. Lag 3: -2.25.
    acf = autocorrelation(np.array([1.0, 2.0, 3.0, 4.0]), max_lag=3)
    np.testing.assert_allclose(acf, [1.25 / 5, -1.5 / 5, -2.25 / 5], rtol=1e-14)


def test_autocorrelation_of_ar1_decays_geometrically():
    # Theory: rho(k) = 0.5^k. The estimator's standard error is about 0.01 at n = 20000,
    # so 0.04 is a 4-sigma tolerance.
    acf = autocorrelation(ar1(0.5, 20_000, seed=1), max_lag=4)
    np.testing.assert_allclose(acf, 0.5 ** np.arange(1, 5), atol=0.04)


def test_autocorrelation_of_alternating_signal_is_minus_one_at_lag_one():
    # +1, -1, +1, ...: each sample is the negative of the previous one. The estimator divides
    # n - 1 products by n squares, so the value is -(n - 1) / n.
    n = 10
    acf = autocorrelation(np.tile([1.0, -1.0], n // 2), max_lag=2)
    np.testing.assert_allclose(acf, [-(n - 1) / n, (n - 2) / n], rtol=1e-14)


def test_white_noise_autocorrelation_stays_mostly_inside_band():
    # About 5% of lags fall outside a 95% band. With 200 lags, 1% to 10% is a loose bound
    # around the expected 10 lags (binomial std about 3).
    x = np.random.default_rng(2).normal(size=5000)
    acf = autocorrelation(x, max_lag=200)
    outside = np.mean(np.abs(acf) > white_noise_band(len(x)))
    assert 0.01 <= outside <= 0.10


def test_autocorrelation_accepts_series_like_array():
    values = np.random.default_rng(3).normal(size=50)
    series = pd.Series(values, index=pd.date_range("2024-01-01", periods=50))
    np.testing.assert_array_equal(autocorrelation(series, 5), autocorrelation(values, 5))


def test_autocorrelation_max_lag_can_reach_len_minus_one():
    acf = autocorrelation(np.array([1.0, 2.0, 4.0]), max_lag=2)
    assert acf.shape == (2,)


@pytest.mark.parametrize("max_lag", [0, 5], ids=["zero", "equal-to-length"])
def test_autocorrelation_rejects_out_of_range_lag(max_lag):
    with pytest.raises(ValueError, match="max_lag"):
        autocorrelation(np.arange(5.0), max_lag)


def test_autocorrelation_rejects_nan():
    with pytest.raises(ValueError, match="NaN"):
        autocorrelation(np.array([1.0, np.nan, 3.0, 4.0]), 1)


@pytest.mark.parametrize("value", [3.0, 0.1], ids=["exact", "inexact-float"])
def test_autocorrelation_rejects_constant_signal(value):
    # Zero variance: the estimator would divide by zero. 0.1 has no exact float, so its computed
    # mean differs from it by rounding and the deviations are tiny but not exactly 0.
    with pytest.raises(ValueError, match="constant"):
        autocorrelation(np.full(7, value), 2)


# --- white_noise_band ---


@pytest.mark.parametrize(("confidence", "z"), [(0.95, 1.959964), (0.99, 2.575829)])
def test_white_noise_band_is_normal_quantile_over_sqrt_n(confidence, z):
    # z values from a standard normal table, to 6 decimals.
    assert white_noise_band(100, confidence) == pytest.approx(z / 10, abs=1e-6)


@pytest.mark.parametrize(
    ("n", "confidence"), [(0, 0.95), (100, 0.0), (100, 1.0)], ids=["n=0", "conf=0", "conf=1"]
)
def test_white_noise_band_rejects_invalid_arguments(n, confidence):
    with pytest.raises(ValueError):
        white_noise_band(n, confidence)


# --- power_spectral_density ---


def test_white_noise_psd_is_flat_at_twice_its_variance():
    # One-sided PSD at fs = 1: the variance σ^2 spreads over [0, 0.5], so the level is 2 σ^2.
    # With 2^16 samples, Welch averages ~255 segments, so the mean level is within ~1%.
    x = np.random.default_rng(4).normal(scale=2.0, size=2**16)
    f, psd = power_spectral_density(x, nperseg=512)
    assert f[0] == 0.0
    assert f[-1] == pytest.approx(0.5)
    assert psd[1:-1].mean() == pytest.approx(2 * 4.0, rel=0.03)


def test_random_walk_psd_falls_as_one_over_f_squared():
    # A random walk integrates white noise, so at low frequency its PSD goes as 1/f^2: slope -2
    # on log-log axes. 0.3 allows for the estimate's noise and the window's leakage.
    walk = np.cumsum(np.random.default_rng(5).normal(size=2**16))
    f, psd = power_spectral_density(walk, nperseg=1024, detrend="linear")
    band = (f > 0.005) & (f < 0.05)
    slope = np.polyfit(np.log(f[band]), np.log(psd[band]), 1)[0]
    assert slope == pytest.approx(-2.0, abs=0.3)


def test_psd_clips_segment_length_for_short_signal():
    # nperseg = 10 gives 10 // 2 + 1 = 6 frequency bins.
    f, psd = power_spectral_density(np.random.default_rng(6).normal(size=10), nperseg=512)
    assert len(f) == len(psd) == 6


@pytest.mark.parametrize(
    "x", [np.array([1.0, np.nan, 3.0]), np.array([1.0])], ids=["nan", "single-sample"]
)
def test_psd_rejects_invalid_signal(x):
    with pytest.raises(ValueError):
        power_spectral_density(x)
