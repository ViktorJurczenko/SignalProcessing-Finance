"""Volatility of returns: how large the noise is, and how it changes over time."""

import numpy as np
import pandas as pd


def periods_per_year(series: pd.Series) -> float:
    """Average number of samples per year of a dated series: about 252 for funds, 365 for BTC.

    Computed as the number of steps between samples divided by the years between the first and last
    date, so it adapts to each asset's own trading calendar.

    Args:
        series (pd.Series): a series on a sorted `DatetimeIndex`, at least 2 samples on different
            dates.

    Returns:
        float: samples per year.

    Raises:
        ValueError: if there are fewer than 2 samples or the dates span no time.
    """
    if len(series) < 2:
        raise ValueError("series needs at least 2 samples")
    years = (series.index[-1] - series.index[0]).days / 365.25
    if years <= 0:
        raise ValueError("series dates must span a positive amount of time")
    return (len(series) - 1) / years


def rolling_volatility(returns: pd.Series, window: int, periods: float | None = None) -> pd.Series:
    """Annualized volatility of `returns` over a rolling window of past samples.

    The std of the last `window` returns (ddof=1), times `sqrt(periods)`. The square-root scaling
    assumes uncorrelated returns, whose variances add over a year. The window is causal: the value
    at date t uses returns up to and including t.

    Args:
        returns (pd.Series): log returns on a sorted `DatetimeIndex`, with no NaN.
        window (int): samples per window, >= 2.
        periods (float | None): samples per year. None infers it with `periods_per_year`.

    Returns:
        pd.Series: same index as `returns`, as a fraction (0.2 is 20% per year). The first
        `window - 1` values are NaN, since the window is not full yet.

    Raises:
        ValueError: if `window < 2`, `periods <= 0`, or `returns` contains NaN.
    """
    if window < 2:
        raise ValueError(f"window must be >= 2, got {window}")
    if returns.isna().any():
        raise ValueError("returns contains NaN")
    if periods is None:
        periods = periods_per_year(returns)
    if periods <= 0:
        raise ValueError(f"periods must be positive, got {periods}")
    return returns.rolling(window).std() * np.sqrt(periods)
