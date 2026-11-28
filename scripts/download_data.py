"""Download (or refresh) the daily prices of every project ticker into data/, and summarize them.

Run from the project root:
    python scripts/download_data.py            # download only what isn't cached yet
    python scripts/download_data.py --refresh  # download everything again
"""

import argparse

from marketdata.data import TICKERS, cache_path, load_prices


def main() -> None:
    parser = argparse.ArgumentParser(description="Download the project tickers into data/.")
    parser.add_argument("--refresh", action="store_true", help="download again, overwrite cache")
    args = parser.parse_args()

    for ticker in TICKERS:
        prices = load_prices(ticker, refresh=args.refresh)
        first, last = prices.index[0].date(), prices.index[-1].date()
        print(f"{ticker:8} {len(prices):6} days  {first} to {last}  -> {cache_path(ticker)}")


if __name__ == "__main__":
    main()
