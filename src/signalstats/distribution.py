"""How a sample of returns compares with a normal distribution: tails, quantiles, fitted density."""

import numpy as np
import pandas as pd
from scipy import stats


def _clean(x: pd.Series | np.ndarray, min_size: int) -> np.ndarray:
    values = np.asarray(x, dtype=float)
    if np.isnan(values).any():
        raise ValueError("x contains NaN")
    if len(values) < min_size:
        raise ValueError(f"x needs at least {min_size} samples, got {len(values)}")
    if np.ptp(values) == 0:
        raise ValueError("x is constant, so it has no spread to compare")
    return values


def excess_kurtosis(x: pd.Series | np.ndarray) -> float:
    """Excess kurtosis of `x`: `E[(x - μ)^4] / σ^4 - 3`, which is 0 for a normal distribution.

    A positive value means fat tails: extreme values are more frequent than a normal model of the
    same std predicts.

    Args:
        x (pd.Series | np.ndarray): a sample with no NaN, at least 4 values, not constant.

    Returns:
        float: the excess kurtosis (population estimator, no small-sample correction).

    Raises:
        ValueError: if `x` contains NaN, has fewer than 4 values, or is constant.
    """
    return float(stats.kurtosis(_clean(x, 4), fisher=True, bias=True))


def normal_qq(x: pd.Series | np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Quantile pairs for a Q-Q plot of standardized `x` against a standard normal distribution.

    The k-th smallest standardized value is paired with the normal quantile at probability
    `(k - 0.5) / n`. Normal data gives pairs on the diagonal.

    Args:
        x (pd.Series | np.ndarray): a sample with no NaN, at least 2 values, not constant.

    Returns:
        tuple[np.ndarray, np.ndarray]: `(theoretical, sample)`, both of shape `(n,)` and sorted,
        in standard deviations. `sample` uses the sample std (ddof=1).

    Raises:
        ValueError: if `x` contains NaN, has fewer than 2 values, or is constant.
    """
    values = _clean(x, 2)
    n = len(values)
    sample = np.sort((values - values.mean()) / values.std(ddof=1))
    theoretical = stats.norm.ppf((np.arange(1, n + 1) - 0.5) / n)
    return theoretical, sample


def fitted_normal_pdf(x: pd.Series | np.ndarray, grid: np.ndarray) -> np.ndarray:
    """Density on `grid` of the normal distribution with the mean and std (ddof=1) of `x`.

    Args:
        x (pd.Series | np.ndarray): a sample with no NaN, at least 2 values, not constant.
        grid (np.ndarray): points where the density is evaluated.

    Returns:
        np.ndarray: the density at each point of `grid`, same shape as `grid`.

    Raises:
        ValueError: if `x` contains NaN, has fewer than 2 values, or is constant.
    """
    values = _clean(x, 2)
    return stats.norm.pdf(grid, values.mean(), values.std(ddof=1))
