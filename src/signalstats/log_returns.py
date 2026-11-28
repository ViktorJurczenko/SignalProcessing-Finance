"""Log returns of a price series, the input signal of the filters downstream."""

import numpy as np
import pandas as pd


def _check_prices(prices: pd.Series) -> None:
    """Raise if `prices` is not a sorted, NaN-free series of finite, positive prices."""
    if not isinstance(prices, pd.Series):
        raise TypeError(f"prices must be a pd.Series, got {type(prices).__name__}")
    # shift(1) pairs each price with the previous row, which is only the previous day if sorted.
    if not prices.index.is_monotonic_increasing or not prices.index.is_unique:
        raise ValueError("prices index must be strictly increasing (sorted, no duplicate dates)")
    if prices.isna().any():
        raise ValueError(
            "prices contains NaN. Drop them first (prices.dropna()), so no return is silently lost"
        )
    if not np.isfinite(prices).all() or (prices <= 0).any():
        raise ValueError("prices must be finite and strictly positive to take their log")


def to_log_return(prices: pd.Series) -> pd.Series:
    """Daily log returns `r_t = ln(P_t / P_{t-1})` of one asset's price series.

    Each return is labelled with the date its period ends: the return dated Tuesday covers Monday's
    close to Tuesday's close, so it is only known after Tuesday's close.

    Args:
        prices (pd.Series): one asset's prices (e.g. `load_prices(t)["Close"]`) on its own trading
            days. The index must be strictly increasing, and every price finite and positive. For a
            column of `load_closes()`, call `.dropna()` first: the NaN rows of other assets'
            calendars would otherwise erase the returns next to them.

    Returns:
        pd.Series: same index and length as `prices`. The first value is NaN, since the first day
        has no previous price.

    Raises:
        TypeError: if `prices` is not a `pd.Series`.
        ValueError: if the index is not strictly increasing, or a price is NaN, infinite, zero or
            negative.
    """
    _check_prices(prices)
    returns = (prices / prices.shift(1)).apply(np.log)
    return returns


def to_log_price(prices: pd.Series) -> pd.Series:
    """Natural log of one asset's prices, the signal whose low-frequency part is the trend.

    Args:
        prices (pd.Series): as in `to_log_return`.

    Returns:
        pd.Series: `ln(P_t)`, same index as `prices`.

    Raises:
        TypeError: if `prices` is not a `pd.Series`.
        ValueError: as in `to_log_return`.
    """
    _check_prices(prices)
    return prices.apply(np.log)


def cumulative_growth(log_returns: pd.Series) -> pd.Series:
    """Value of 1 unit invested at the first date, from log returns: `exp(r_1 + ... + r_t)`.

    Log returns add over time, so their running sum is the log of the total growth. The first
    value is always replaced by 0, so the growth is exactly 1 on the first date and `r_0` is unused.

    Args:
        log_returns (pd.Series): output of `to_log_return`, optionally sliced. Only the first value
            may be NaN, since it is ignored.

    Returns:
        pd.Series: same index as `log_returns`, starting at 1.

    Raises:
        TypeError: if `log_returns` is not a `pd.Series`.
        ValueError: if it is empty, or a value after the first is NaN.
    """
    if not isinstance(log_returns, pd.Series):
        raise TypeError(f"log_returns must be a pd.Series, got {type(log_returns).__name__}")
    if log_returns.empty:
        raise ValueError("log_returns is empty")
    if log_returns.iloc[1:].isna().any():
        raise ValueError("log_returns contains NaN after its first value")
    steps = log_returns.copy()
    steps.iloc[0] = 0.0
    return steps.cumsum().apply(np.exp)
