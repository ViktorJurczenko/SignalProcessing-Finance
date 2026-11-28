# CLAUDE.md

## Project

Trend-following research framed as filter design. Treat asset prices as noisy signals, extract the trend with causal low-pass filters (SMA, EMA, MACD, Kalman), use the filtered slope as a trading signal, and evaluate it rigorously out of sample, net of costs.

This is a learning project (EPFL CS student, background in DSP from audio, new to finance). Favour clarity over cleverness, and explain the math behind design choices (frequency response, group delay, Riccati, etc.) when introducing them.

## Stack

Python 3.11+, numpy, pandas, scipy, matplotlib, yfinance, pytest. No backtesting frameworks: everything is built from scratch.

## Layout

| Path | Holds |
|---|---|
| `src/marketdata/` | tested package for the raw data: the tickers studied, and downloading and caching their daily prices (`data.py`), the only code that touches the network |
| `src/signalstats/` | tested package for the input signals: log prices and returns, and their statistics (spectral, distribution, volatility) |
| `src/trendfilter/` | tested package, to come, for the trend extraction: filters, then signals, backtest, metrics |
| `scripts/` | thin entry points for non-figure tasks (e.g. `download_data.py`). No logic of their own |
| `figures/` | plotting code, untested: `plotting.py` (shared plotting functions) and one `plot_<topic>.py` script per set of figures |
| `figures/output/` | the PNGs those scripts save, tracked so the docs can show them |
| `docs/theory/` | theory notes: the assumptions, limits and reasoning behind each component, with the figures |
| `tests/` | mirrors the packages in `src/` (see the `write-tests` skill) |
| `data/` | downloaded datasets, git-ignored |

## Modularity

- **One responsibility per module**, grouped by stage of the pipeline: data, returns, filters, signals, backtest, metrics. A module should be explainable in one sentence.
- **Small, composable functions.** Filters take a series and return a series. Signals take a filtered series and return positions. The backtest takes prices and positions. Any filter can then be swapped into the same pipeline.
- **Pure computation, I/O at the edges.** Downloading, file reads and writes, and plotting stay out of the computation modules, so the math is testable without network or display.
- **Plotting lives in `figures/`, outside the package**, because figures are not tested. Plotting functions in `figures/plotting.py` return a matplotlib `Figure`, and the `plot_<topic>.py` scripts call them and save the result. Any computation a figure needs beyond a one-liner (a filter, a metric) goes in the package with tests, and the figure code only calls it.
- **No premature abstraction.** Extract a shared helper or a base class when a second real use appears, not before.

## Tooling

- Set up: `python -m venv .venv`, activate it, then `pip install -r requirements.txt` (installs the package in editable mode).
- Lint and format with **ruff**: `ruff check .` and `ruff format .` (config in `pyproject.toml`).
- Run tests with **pytest**: `pytest`
- Scripts run from the project root: `python scripts/<name>.py`, and figures with `python figures/plot_<topic>.py`.

## Workflow

- **Work in the main checkout, on `main`.** No git worktrees, no feature branches, for the main session and every subagent alike.
- **Tests:** follow the `write-tests` skill. `tests/` mirrors the source tree. Use `test-agent` only when I ask for it, otherwise write tests inline.
- **Docs:** follow the `write-docs` skill for the README, docs, docstrings and theory notes.
- **Review before committing**, with the `review-changes` skill:
  - any change to code logic: `deep-review-agent` (Sonnet 5.5);
  - docs-only or test-only changes, or a small fix after a deep review: `quick-review-agent` (Haiku 5.5).
- Show me the commit message before committing.
