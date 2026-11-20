# CLAUDE.md

## Project

Trend-following research framed as filter design. Treat asset prices as noisy signals, extract the trend with causal low-pass filters (SMA, EMA, MACD, Kalman), use the filtered slope as a trading signal, and evaluate it rigorously out of sample, net of costs.

This is a learning project (EPFL CS student, background in DSP from audio, new to finance). Favour clarity over cleverness, and explain the math behind design choices (frequency response, group delay, Riccati, etc.) when introducing them.

## Stack

Python 3.11+, numpy, pandas, scipy, matplotlib, yfinance, pytest. No backtesting frameworks: everything is built from scratch.

## Layout

| Path | Holds |
|---|---|
| `src/trendfilter/` | the package: data loading, filters, signals, backtest, metrics, plotting functions |
| `scripts/` | thin entry points that load data, run the pipeline and save figures. No logic of their own |
| `tests/` | mirrors `src/trendfilter/` (see the `write-tests` skill) |
| `data/` | downloaded datasets, git-ignored |
| `figures/` | figures saved by the scripts, git-ignored |

## Modularity

- **One responsibility per module**, grouped by stage of the pipeline: data, filters, signals, backtest, metrics, plotting. A module should be explainable in one sentence.
- **Small, composable functions.** Filters take a series and return a series. Signals take a filtered series and return positions. The backtest takes prices and positions. Any filter can then be swapped into the same pipeline.
- **Pure computation, I/O at the edges.** Downloading, file reads and writes, and plotting stay out of the computation modules, so the math is testable without network or display.
- **Plotting functions live in the package** and return a matplotlib `Figure`. Scripts call them and save the result. A script that grows logic moves that logic into the package.
- **No premature abstraction.** Extract a shared helper or a base class when a second real use appears, not before.

## Tooling

- Set up: `python -m venv .venv`, activate it, then `pip install -r requirements.txt` (installs the package in editable mode).
- Lint and format with **ruff**: `ruff check .` and `ruff format .` (config in `pyproject.toml`).
- Run tests with **pytest**: `pytest`
- Scripts run from the project root: `python scripts/<name>.py`.

## Workflow

- **Work in the main checkout, on `main`.** No git worktrees, no feature branches, for the main session and every subagent alike.
- **Tests:** follow the `write-tests` skill. `tests/` mirrors the source tree. Use `test-agent` only when I ask for it, otherwise write tests inline.
- **Docs:** follow the `write-docs` skill for the README, docs, docstrings and theory notes.
- **Review before committing**, with the `review-changes` skill:
  - any change to code logic: `deep-review-agent` (Sonnet 5.5);
  - docs-only or test-only changes, or a small fix after a deep review: `quick-review-agent` (Haiku 5.5).
- Show me the commit message before committing.
