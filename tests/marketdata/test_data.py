"""Tests for marketdata.data. A fake replaces Yahoo Finance, so no test touches the network."""

import numpy as np
import pandas as pd
import pytest

from marketdata import data
from marketdata.data import COLUMNS, cache_path, download_prices, load_closes, load_prices


def make_raw(dates: list[str], tz: str | None = None, start: float = 100.0) -> pd.DataFrame:
    """A frame shaped like yfinance's output: OHLC floats, integer Volume, an extra column."""
    n = len(dates)
    close = start + np.arange(n, dtype=float)
    raw = pd.DataFrame(
        {
            "Open": close - 0.5,
            "High": close + 1.0,
            "Low": close - 1.0,
            "Close": close,
            "Volume": np.arange(1, n + 1, dtype=np.int64) * 1000,
            "Dividends": 0.0,
        },
        index=pd.DatetimeIndex(dates, tz=tz),
    )
    return raw


class FakeDownload:
    """Stands in for yf.download: returns a preset frame per ticker and records each call."""

    def __init__(self, frames: dict[str, pd.DataFrame | None]):
        self.frames = frames
        self.calls: list[tuple[str, dict]] = []

    def __call__(self, ticker, **kwargs):
        self.calls.append((ticker, kwargs))
        return self.frames.get(ticker)


@pytest.fixture
def fake_download(monkeypatch):
    """Install a FakeDownload with no frames. Tests fill `fake.frames` with what Yahoo returns."""
    fake = FakeDownload({})
    monkeypatch.setattr(data.yf, "download", fake)
    return fake


def test_cache_path_is_ticker_csv_in_data_dir(tmp_path):
    assert cache_path("BTC-USD", tmp_path) == tmp_path / "BTC-USD.csv"


def test_download_requests_full_adjusted_daily_history(fake_download):
    # yfinance defaults to one month of history, and adjusted prices are what returns need.
    fake_download.frames["SPY"] = make_raw(["2024-01-02"])
    download_prices("SPY")
    ((ticker, kwargs),) = fake_download.calls
    assert ticker == "SPY"
    assert kwargs["period"] == "max"
    assert kwargs["interval"] == "1d"
    assert kwargs["auto_adjust"] is True
    assert kwargs["multi_level_index"] is False


def test_download_normalizes_index_columns_and_dtypes(fake_download):
    # Unsorted, timezone-aware, with an extra column and integer volume, as yfinance can return.
    fake_download.frames["SPY"] = make_raw(["2024-01-03", "2024-01-02"], tz="America/New_York")
    prices = download_prices("SPY")
    assert list(prices.columns) == COLUMNS
    assert prices.index.is_monotonic_increasing
    assert prices.index.tz is None
    assert prices.index.dtype == "datetime64[ns]"
    assert prices.index.name == "Date"
    assert (prices.dtypes == "float64").all()
    # Sorting kept each row's values with its date (2024-01-03 had Close 100 in the raw frame).
    assert prices.loc["2024-01-03", "Close"] == 100.0
    assert prices.loc["2024-01-02", "Close"] == 101.0


@pytest.mark.parametrize("response", [None, pd.DataFrame()])
def test_download_raises_when_yahoo_returns_nothing(fake_download, response):
    fake_download.frames["NOPE"] = response
    with pytest.raises(ValueError, match="NOPE"):
        download_prices("NOPE")


def test_load_prices_downloads_once_then_reads_cache(fake_download, tmp_path):
    fake_download.frames["GLD"] = make_raw(["2024-01-02", "2024-01-03", "2024-01-04"])
    first = load_prices("GLD", data_dir=tmp_path)
    assert cache_path("GLD", tmp_path).exists()
    second = load_prices("GLD", data_dir=tmp_path)
    assert len(fake_download.calls) == 1
    # The cache must give back exactly what was downloaded, index and dtypes included.
    pd.testing.assert_frame_equal(first, second, check_exact=True)


def test_load_prices_cache_roundtrip_keeps_full_float_precision(fake_download, tmp_path):
    # Adjusted prices have many significant digits. A lossy CSV write would shift returns.
    raw = make_raw(["2024-01-02", "2024-01-03"])
    raw["Close"] = [24.053516387939453, 1 / 3]
    fake_download.frames["SPY"] = raw
    load_prices("SPY", data_dir=tmp_path)
    cached = load_prices("SPY", data_dir=tmp_path)
    assert cached["Close"].tolist() == [24.053516387939453, 1 / 3]


def test_load_prices_refresh_downloads_again_and_overwrites_cache(fake_download, tmp_path):
    fake_download.frames["TLT"] = make_raw(["2024-01-02"], start=100.0)
    load_prices("TLT", data_dir=tmp_path)
    fake_download.frames["TLT"] = make_raw(["2024-01-02", "2024-01-03"], start=200.0)
    refreshed = load_prices("TLT", data_dir=tmp_path, refresh=True)
    assert len(fake_download.calls) == 2
    assert refreshed["Close"].tolist() == [200.0, 201.0]
    # A later plain load sees the new data, not the old cache.
    assert load_prices("TLT", data_dir=tmp_path)["Close"].tolist() == [200.0, 201.0]


def test_load_prices_creates_missing_data_dir(fake_download, tmp_path):
    fake_download.frames["SPY"] = make_raw(["2024-01-02"])
    data_dir = tmp_path / "not" / "yet"
    load_prices("SPY", data_dir=data_dir)
    assert cache_path("SPY", data_dir).exists()


def test_load_prices_failed_download_writes_no_cache(fake_download, tmp_path):
    # Otherwise an empty file would be read back as valid data on the next call.
    with pytest.raises(ValueError):
        load_prices("NOPE", data_dir=tmp_path)
    assert not cache_path("NOPE", tmp_path).exists()


def test_load_closes_aligns_calendars_without_filling(fake_download, tmp_path):
    # BTC trades on the weekend of 2024-01-06/07, SPY does not.
    fake_download.frames["SPY"] = make_raw(["2024-01-05", "2024-01-08"], start=10.0)
    fake_download.frames["BTC-USD"] = make_raw(
        ["2024-01-05", "2024-01-06", "2024-01-07", "2024-01-08"], start=50.0
    )
    closes = load_closes(["SPY", "BTC-USD"], data_dir=tmp_path)
    assert list(closes.columns) == ["SPY", "BTC-USD"]
    assert closes.index.is_monotonic_increasing
    assert len(closes) == 4
    assert closes["BTC-USD"].tolist() == [50.0, 51.0, 52.0, 53.0]
    assert closes.loc["2024-01-05", "SPY"] == 10.0
    assert closes.loc["2024-01-08", "SPY"] == 11.0
    assert closes.loc[["2024-01-06", "2024-01-07"], "SPY"].isna().all()


def test_load_closes_keeps_requested_column_order(fake_download, tmp_path):
    for ticker in ("SPY", "GLD"):
        fake_download.frames[ticker] = make_raw(["2024-01-02"])
    closes = load_closes(["GLD", "SPY"], data_dir=tmp_path)
    assert list(closes.columns) == ["GLD", "SPY"]
