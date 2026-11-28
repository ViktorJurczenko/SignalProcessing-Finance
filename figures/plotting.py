"""Figures for exploring price series and their log returns.

Every function takes one series per asset, each on its own trading calendar with no NaN (a dict
`{ticker: series}`), and returns a matplotlib `Figure`. Saving or showing it is left to the caller,
so the figure scripts next to this module stay thin.

This module only draws. Every computation (returns, autocorrelation, spectra, volatility) comes
from the tested `signalstats` package.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.figure import Figure

from signalstats.distribution import excess_kurtosis, fitted_normal_pdf, normal_qq
from signalstats.log_returns import cumulative_growth, to_log_price, to_log_return
from signalstats.spectral import autocorrelation, power_spectral_density, white_noise_band
from signalstats.volatility import rolling_volatility

# One fixed color per asset, the same in every figure, so an asset is recognized at a glance.
# Validated categorical palette (blue, orange, aqua, yellow), in this order.
ASSET_COLORS = {"SPY": "#2a78d6", "TLT": "#eb6834", "GLD": "#1baf7a", "BTC-USD": "#eda100"}
FALLBACK_COLORS = ["#e87ba4", "#008300", "#6250d6", "#e34948"]
TEXT = "#0b0b0b"
TEXT_SECONDARY = "#52514e"
REFERENCE = "#8a8984"  # neutral gray for reference curves (normal fit, confidence band)
GRID = "#e4e3df"

STYLE = {
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": TEXT_SECONDARY,
    "axes.labelcolor": TEXT,
    "axes.titlesize": 11,
    "axes.titleweight": "bold",
    "axes.labelsize": 9,
    "axes.grid": True,
    "grid.color": GRID,
    "grid.linewidth": 0.6,
    "xtick.color": TEXT_SECONDARY,
    "ytick.color": TEXT_SECONDARY,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "legend.fontsize": 8,
    "legend.frameon": False,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
}


def asset_color(ticker: str, position: int) -> str:
    """The asset's fixed color, or a fallback by position for a ticker outside `ASSET_COLORS`."""
    return ASSET_COLORS.get(ticker, FALLBACK_COLORS[position % len(FALLBACK_COLORS)])


def _grid(n: int, title: str) -> tuple[Figure, np.ndarray]:
    """A figure with one panel per asset, two columns wide."""
    rows = int(np.ceil(n / 2))
    fig, axes = plt.subplots(rows, 2, figsize=(11, 3.2 * rows), squeeze=False, layout="constrained")
    for ax in axes.flat[n:]:
        ax.set_visible(False)
    fig.suptitle(title, fontsize=13, fontweight="bold", color=TEXT)
    return fig, axes.flat


def plot_prices(prices: dict[str, pd.Series]) -> Figure:
    """Each asset's adjusted close over its full history, on a logarithmic price axis.

    On a log axis, equal vertical distances are equal percentage moves, so a steady growth rate is
    a straight line and a 50% fall looks the same in 1995 as in 2025.
    """
    with plt.rc_context(STYLE):
        fig, axes = _grid(len(prices), "Adjusted close prices (log scale)")
        for i, (ax, (ticker, p)) in enumerate(zip(axes, prices.items(), strict=False)):
            ax.plot(p.index, p.to_numpy(), color=asset_color(ticker, i), linewidth=1.2)
            ax.set_yscale("log")
            ax.set_title(ticker, loc="left")
            ax.set_ylabel("price in USD (log scale)")
    return fig


def plot_growth_comparison(prices: dict[str, pd.Series]) -> Figure:
    """Growth of 1 USD invested in each asset on the first date they all trade, on a log axis.

    Rebasing to a common start puts assets with very different price levels on one axis, so their
    paths, drawdowns and final growth compare directly.
    """
    start = max(p.index[0] for p in prices.values())
    with plt.rc_context(STYLE):
        fig, ax = plt.subplots(figsize=(11, 4.8), layout="constrained")
        for i, (ticker, p) in enumerate(prices.items()):
            growth = cumulative_growth(to_log_return(p.loc[start:]))
            color = asset_color(ticker, i)
            ax.plot(growth.index, growth.to_numpy(), color=color, linewidth=1.4, label=ticker)
            # Direct label at the line's end, in text ink next to a colored marker.
            ax.plot(growth.index[-1], growth.iloc[-1], "o", color=color, markersize=5)
            ax.annotate(
                f" {ticker} ×{growth.iloc[-1]:.1f}",
                (growth.index[-1], growth.iloc[-1]),
                color=TEXT,
                fontsize=8,
                va="center",
            )
        ax.set_yscale("log")
        ax.axhline(1.0, color=REFERENCE, linewidth=0.8, linestyle="--")
        ax.set_ylabel("value of 1 USD invested (log scale)")
        ax.set_title(f"Growth of 1 USD invested on {start:%d.%m.%Y}", loc="left")
        ax.legend(loc="upper left")
        ax.margins(x=0.08)
    return fig


def plot_log_returns(returns: dict[str, pd.Series]) -> Figure:
    """Daily log returns over time, one panel per asset. Each panel has its own vertical scale.

    The returns hover around zero with no visible trend, and calm and turbulent periods come in
    bursts: volatility clustering.
    """
    with plt.rc_context(STYLE):
        fig, axes = _grid(len(returns), "Daily log returns")
        for i, (ax, (ticker, r)) in enumerate(zip(axes, returns.items(), strict=False)):
            ax.plot(r.index, r.to_numpy(), color=asset_color(ticker, i), linewidth=0.5)
            limit = np.nanmax(np.abs(r.to_numpy())) * 1.05
            ax.set_ylim(-limit, limit)
            ax.axhline(0.0, color=TEXT_SECONDARY, linewidth=0.6)
            ax.set_title(f"{ticker}   (σ = {r.std():.4f} per day)", loc="left")
            ax.set_ylabel("log return")
    return fig


def plot_return_histograms(returns: dict[str, pd.Series], bins: int = 120) -> Figure:
    """Distribution of daily log returns against a normal curve of the same mean and std.

    The density axis is logarithmic, which makes the tails visible. A normal density is a downward
    parabola on that axis, so returns far outside it are the fat tails.
    """
    with plt.rc_context(STYLE):
        fig, axes = _grid(len(returns), "Distribution of daily log returns (log density)")
        for i, (ax, (ticker, r)) in enumerate(zip(axes, returns.items(), strict=False)):
            counts, _, _ = ax.hist(
                r, bins=bins, density=True, color=asset_color(ticker, i), alpha=0.85
            )
            x = np.linspace(r.min(), r.max(), 400)
            ax.plot(x, fitted_normal_pdf(r, x), color=REFERENCE, linewidth=1.5, label="normal")
            ax.set_yscale("log")
            # Bottom: half the density of a single return in a bin, so lone tail days stay visible.
            ax.set_ylim(0.5 / (len(r) * (r.max() - r.min()) / bins), 3 * counts.max())
            kurt = excess_kurtosis(r)
            ax.set_title(f"{ticker}   (excess kurtosis {kurt:.1f}, normal = 0)", loc="left")
            ax.set_xlabel("log return")
            ax.set_ylabel("density (log scale)")
            ax.legend(loc="upper right")
    return fig


def plot_qq(returns: dict[str, pd.Series]) -> Figure:
    """Quantile-quantile plot of standardized log returns against a standard normal distribution.

    Each point pairs the k-th smallest standardized return with where the k-th smallest of a normal
    sample is expected. Normal data falls on the diagonal. Points bending away at both ends mean
    extreme days happen far more often than a normal model predicts.
    """
    with plt.rc_context(STYLE):
        fig, axes = _grid(len(returns), "Quantile-quantile plot against a normal distribution")
        for i, (ax, (ticker, r)) in enumerate(zip(axes, returns.items(), strict=False)):
            theoretical, z = normal_qq(r)
            ax.plot(theoretical, z, "o", color=asset_color(ticker, i), markersize=2.5)
            lim = max(np.abs(z).max(), np.abs(theoretical).max()) * 1.05
            ax.plot([-lim, lim], [-lim, lim], color=REFERENCE, linewidth=1, label="normal")
            ax.set_xlim(-lim, lim)
            ax.set_ylim(-lim, lim)
            ax.set_title(ticker, loc="left")
            ax.set_xlabel("normal quantile (std devs)")
            ax.set_ylabel("return quantile (std devs)")
            ax.legend(loc="upper left")
    return fig


def plot_rolling_volatility(returns: dict[str, pd.Series], window: int = 63) -> Figure:
    """Annualized volatility over a rolling window, all assets on one axis.

    Volatility is the std of daily log returns over the last `window` samples, scaled by the square
    root of the samples per year (about 252 for the funds, 365 for BTC). The scaling assumes
    uncorrelated daily returns, whose variances add.
    """
    with plt.rc_context(STYLE):
        fig, ax = plt.subplots(figsize=(11, 4.8), layout="constrained")
        for i, (ticker, r) in enumerate(returns.items()):
            vol = rolling_volatility(r, window)
            ax.plot(
                vol.index,
                vol.to_numpy() * 100,
                color=asset_color(ticker, i),
                linewidth=1.1,
                label=ticker,
            )
        ax.set_yscale("log")
        ax.set_ylabel("annualized volatility in % (log scale)")
        ax.set_title(f"Rolling volatility, {window}-sample window", loc="left")
        ax.legend(loc="upper left", ncols=len(returns))
    return fig


def plot_autocorrelation(returns: dict[str, pd.Series], max_lag: int = 40) -> Figure:
    """Autocorrelation of log returns and of their absolute value, for lags 1 to `max_lag` days.

    The gray band is ±1.96/√n, where 95% of the sample autocorrelations of white noise fall. Returns
    sit near the band: yesterday's direction says almost nothing about today's. Absolute returns sit
    well above it for many lags: the size of moves is predictable, which is volatility clustering.
    """
    lags = np.arange(1, max_lag + 1)
    with plt.rc_context(STYLE):
        fig, axes = _grid(len(returns), "Autocorrelation of returns and of absolute returns")
        for i, (ax, (ticker, r)) in enumerate(zip(axes, returns.items(), strict=False)):
            band = white_noise_band(len(r))
            ax.axhspan(-band, band, color=REFERENCE, alpha=0.25, linewidth=0)
            acf_r = autocorrelation(r, max_lag)
            acf_abs = autocorrelation(r.abs(), max_lag)
            ax.plot(
                lags,
                acf_abs,
                "o-",
                color=asset_color(ticker, i),
                markersize=3,
                linewidth=1.2,
                label="|log return|",
            )
            ax.plot(
                lags,
                acf_r,
                "o-",
                color=TEXT_SECONDARY,
                markersize=3,
                linewidth=1.2,
                label="log return",
            )
            ax.axhline(0.0, color=TEXT_SECONDARY, linewidth=0.6)
            ax.set_title(ticker, loc="left")
            ax.set_xlabel("lag (samples)")
            ax.set_ylabel("autocorrelation")
            ax.legend(loc="upper right")
    return fig


def plot_power_spectra(prices: dict[str, pd.Series], nperseg: int = 512) -> Figure:
    """Power spectral density of log prices and of log returns (Welch's method), log-log axes.

    Log returns have a roughly flat spectrum, like white noise. The log price is their running sum,
    an integrator with gain 1/|2 sin(πf)| ≈ 1/(2πf) at low frequency, so its spectrum falls about as
    1/f² (a slope of -2 decades per decade). The trend this project wants is the low-frequency end.
    """
    with plt.rc_context(STYLE):
        fig, axes = _grid(len(prices), "Power spectral density (Welch), log price and log returns")
        for i, (ax, (ticker, p)) in enumerate(zip(axes, prices.items(), strict=False)):
            # A linear detrend per segment removes the drift, which would leak into every bin.
            f, psd_price = power_spectral_density(to_log_price(p), nperseg, detrend="linear")
            f_r, psd_ret = power_spectral_density(to_log_return(p).iloc[1:], nperseg)
            color = asset_color(ticker, i)
            ax.loglog(f[1:], psd_price[1:], color=color, linewidth=1.3, label="log price")
            ax.loglog(f_r[1:], psd_ret[1:], color=TEXT_SECONDARY, linewidth=1.1, label="log return")
            # Reference 1/f² line through the price spectrum's lowest bin.
            ref = psd_price[1] * (f[1] / f[1:]) ** 2
            ax.loglog(f[1:], ref, color=REFERENCE, linewidth=1, linestyle="--", label="∝ 1/f²")
            ax.set_title(ticker, loc="left")
            ax.set_xlabel("frequency (cycles per sample)")
            ax.set_ylabel("PSD (log scale)")
            ax.legend(loc="lower left")
    return fig
