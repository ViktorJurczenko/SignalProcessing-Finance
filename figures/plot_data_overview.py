"""Save overview figures of every project ticker's prices and log returns.

Run from the project root (downloads the data first if it isn't cached):
    python figures/plot_data_overview.py     # PNGs in figures/output/data_overview/
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # write files only, no window

import matplotlib.pyplot as plt  # noqa: E402

import plotting  # noqa: E402  (figures/plotting.py, next to this script)
from marketdata.data import TICKERS, load_prices  # noqa: E402
from signalstats.log_returns import to_log_return  # noqa: E402

OUT_DIR = Path(__file__).resolve().parent / "output" / "data_overview"


def main() -> None:
    prices = {t: load_prices(t)["Close"] for t in TICKERS}
    returns = {t: to_log_return(p).dropna() for t, p in prices.items()}

    figures = {
        "1_prices": plotting.plot_prices(prices),
        "2_growth_comparison": plotting.plot_growth_comparison(prices),
        "3_log_returns": plotting.plot_log_returns(returns),
        "4_return_histograms": plotting.plot_return_histograms(returns),
        "5_qq_plots": plotting.plot_qq(returns),
        "6_rolling_volatility": plotting.plot_rolling_volatility(returns),
        "7_autocorrelation": plotting.plot_autocorrelation(returns),
        "8_power_spectra": plotting.plot_power_spectra(prices),
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, fig in figures.items():
        path = OUT_DIR / f"{name}.png"
        fig.savefig(path, dpi=150)
        plt.close(fig)
        print(path)


if __name__ == "__main__":
    main()
