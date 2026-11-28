"""Second-order statistics of a signal: its autocorrelation in time and its power spectrum.

The two are a Fourier pair, so they describe the same structure: a white noise has zero
autocorrelation at every nonzero lag and a constant power spectral density.
"""

import numpy as np
import pandas as pd
from scipy import signal, stats


def autocorrelation(x: pd.Series | np.ndarray, max_lag: int) -> np.ndarray:
    """Sample autocorrelation of `x` at lags 1 to `max_lag`.

    Computes the classic statistical estimator of the autocorrelation,
    `rho(k) = sum_t (x_t - m)(x_{t+k} - m) / sum_t (x_t - m)^2`, with `m` the mean of the whole
    series. The numerator has `n - k` terms but the denominator all `n`, which pulls large lags
    slightly toward 0 and keeps `|rho(k)| <= 1`. Its white-noise confidence band is
    `white_noise_band`. It assumes `x` is stationary (see `docs/theory/autocorrelation-and-psd.md`).

    Args:
        x (pd.Series | np.ndarray): a 1-D signal with no NaN, at least 2 samples.
        max_lag (int): the largest lag, in samples. Must satisfy 1 <= max_lag < len(x).

    Returns:
        np.ndarray: shape `(max_lag,)`. Entry `k - 1` is the autocorrelation at lag `k`.

    Raises:
        ValueError: if `x` contains NaN, is constant, or `max_lag` is out of range.
    """
    values = np.asarray(x, dtype=float)
    if np.isnan(values).any():
        raise ValueError("x contains NaN")
    if not 1 <= max_lag < len(values):
        raise ValueError(f"max_lag must be between 1 and len(x) - 1, got {max_lag}")
    centered = values - values.mean()
    variance_sum = centered @ centered
    if np.ptp(values) == 0:
        raise ValueError("x is constant, so its autocorrelation is undefined")
    return np.array([centered[:-k] @ centered[k:] for k in range(1, max_lag + 1)]) / variance_sum


def white_noise_band(n: int, confidence: float = 0.95) -> float:
    """Half-width of the band where a white noise's sample autocorrelation falls, at each lag.

    For white noise of length `n`, each sample autocorrelation is approximately normal with mean 0
    and std `1 / sqrt(n)`, so the band is `z / sqrt(n)` (z = 1.96 at 95%).

    Args:
        n (int): number of samples, >= 1.
        confidence (float): probability inside the band, strictly between 0 and 1.

    Returns:
        float: the half-width of the band.

    Raises:
        ValueError: if `n < 1` or `confidence` is not strictly between 0 and 1.
    """
    if n < 1:
        raise ValueError(f"n must be >= 1, got {n}")
    if not 0 < confidence < 1:
        raise ValueError(f"confidence must be strictly between 0 and 1, got {confidence}")
    return float(stats.norm.ppf(0.5 + confidence / 2) / np.sqrt(n))


def power_spectral_density(
    x: pd.Series | np.ndarray, nperseg: int = 512, detrend: str = "constant"
) -> tuple[np.ndarray, np.ndarray]:
    """One-sided power spectral density of `x` by Welch's method, at one sample per unit time.

    Welch's method averages the periodograms of overlapping, Hann-windowed segments, which trades
    frequency resolution (`1 / nperseg`) for a much lower variance than a single periodogram.

    Args:
        x (pd.Series | np.ndarray): a 1-D signal with no NaN.
        nperseg (int): samples per segment. Clipped to `len(x)` for a short signal.
        detrend (str): what to remove from each segment before its FFT. "constant" removes the
            mean, "linear" a straight line, which suits a drifting series such as a log price.

    Returns:
        tuple[np.ndarray, np.ndarray]: frequencies in cycles per sample, from 0 to 0.5, and the
        PSD at each one. A white noise of variance σ² has a flat PSD of 2 σ².

    Raises:
        ValueError: if `x` contains NaN or has fewer than 2 samples.
    """
    values = np.asarray(x, dtype=float)
    if np.isnan(values).any():
        raise ValueError("x contains NaN")
    if len(values) < 2:
        raise ValueError("x needs at least 2 samples")
    return signal.welch(values, fs=1.0, nperseg=min(nperseg, len(values)), detrend=detrend)
