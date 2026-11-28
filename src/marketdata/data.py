"""Daily price data from Yahoo Finance, cached as CSV files in `data/`.

The project studies four assets, chosen to cover different kinds of markets:

- SPY, from 29.01.1993: the SPDR S&P 500 ETF, a fund that tracks the S&P 500 index of 500 large
  US companies. It stands for the US stock market.
- TLT, from 30.07.2002: the iShares 20+ Year Treasury Bond ETF, a fund of US government bonds
  maturing in more than 20 years. It stands for long-term interest rates.
- GLD, from 18.11.2004: SPDR Gold Shares, a fund backed by physical gold. It follows the gold price.
- BTC-USD, from 17.09.2014: the price of bitcoin, the largest cryptocurrency, in US dollars.

The three funds (ETFs, exchange-traded funds) trade on US exchanges on weekdays, except market
holidays. Bitcoin trades every day. All prices are in USD.

This is the only module that touches the network. Everything downstream (filters, signals, backtest)
receives the DataFrames it returns.

Prices are adjusted for splits and dividends (yfinance's `auto_adjust=True`), so a change in `Close`
is the asset's total return, not an artefact of a split or a dividend payment.
"""

from pathlib import Path

import pandas as pd
import yfinance as yf

# The project's data/ folder: src/marketdata/data.py -> parents[2] is the project root.
DATA_DIR = Path(__file__).resolve().parents[2] / "data"

# The assets studied in this project, described in the module docstring.
TICKERS = ("SPY", "TLT", "GLD", "BTC-USD")

COLUMNS = ["Open", "High", "Low", "Close", "Volume"]


def _normalize(prices: pd.DataFrame) -> pd.DataFrame:
    """Give a fresh download and a cache read the same format: sorted naive index, same dtypes.

    Without it, the two paths differ in the index's time resolution (seconds against microseconds),
    so the same data would compare unequal depending on whether it came from the cache.
    """
    prices = prices.sort_index()
    prices.index = pd.DatetimeIndex(prices.index).tz_localize(None).astype("datetime64[ns]")
    prices.index.name = "Date"
    return prices.astype({c: "float64" for c in COLUMNS})


def cache_path(ticker: str, data_dir: Path = DATA_DIR) -> Path:
    """Path of the CSV file that caches `ticker`, such as `data/BTC-USD.csv`."""
    return Path(data_dir) / f"{ticker}.csv"


def download_prices(ticker: str) -> pd.DataFrame:
    """Download the full daily history of `ticker` from Yahoo Finance. Needs network access.

    Args:
        ticker (str): a Yahoo Finance ticker, such as "SPY" or "BTC-USD".

    Returns:
        pd.DataFrame: columns `Open`, `High`, `Low`, `Close` (adjusted, in the asset's currency) and
        `Volume`, on a sorted, timezone-naive `DatetimeIndex` named "Date". Rows are trading days.

    Raises:
        ValueError: if Yahoo returns no data (unknown ticker, or a failed request).
    """
    raw = yf.download(
        ticker,
        period="max",
        interval="1d",
        auto_adjust=True,
        progress=False,
        multi_level_index=False,
    )
    if raw is None or raw.empty:
        raise ValueError(f"No data returned for ticker {ticker!r}")
    return _normalize(raw[COLUMNS])


def load_prices(ticker: str, data_dir: Path = DATA_DIR, refresh: bool = False) -> pd.DataFrame:
    """Daily prices of `ticker`, read from the CSV cache, downloaded first if it isn't there.

    Args:
        ticker (str): a Yahoo Finance ticker, such as "SPY" or "BTC-USD".
        data_dir (Path): folder holding the CSV cache. Defaults to the project's `data/`.
        refresh (bool): if True, download again and overwrite the cache, to get recent days.

    Returns:
        pd.DataFrame: same format as `download_prices`.

    Raises:
        ValueError: if the cache is missing (or `refresh` is set) and the download returns nothing.
    """
    path = cache_path(ticker, data_dir)
    if refresh or not path.exists():
        prices = download_prices(ticker)
        path.parent.mkdir(parents=True, exist_ok=True)
        prices.to_csv(path)
        return prices
    return _normalize(pd.read_csv(path, index_col="Date", parse_dates=True))


def load_closes(
    tickers: tuple[str, ...] | list[str] = TICKERS,
    data_dir: Path = DATA_DIR,
    refresh: bool = False,
) -> pd.DataFrame:
    """Adjusted close prices of several tickers side by side, one column per ticker.

    The dates are the union of every ticker's trading days, and nothing is filled in. A cell is NaN
    where that asset did not trade (a weekend for SPY while BTC trades, or a date before its first
    listing). Choosing how to align the calendars is left to the caller.

    Args:
        tickers (tuple[str, ...] | list[str]): Yahoo Finance tickers. Defaults to `TICKERS`.
        data_dir (Path): folder holding the CSV cache.
        refresh (bool): if True, download every ticker again, as in `load_prices`.

    Returns:
        pd.DataFrame: one column per ticker, in the order given, on a sorted `DatetimeIndex`.
    """
    closes = {t: load_prices(t, data_dir, refresh)["Close"] for t in tickers}
    return pd.DataFrame(closes).sort_index()
