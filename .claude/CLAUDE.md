# CLAUDE.md

## Project

Trend-following research framed as filter design. Treat asset prices as noisy signals, extract the trend with causal low-pass filters (SMA, EMA, MACD, Kalman), use the filtered slope as a trading signal, and evaluate it rigorously out of sample, net of costs.

This is a learning project (EPFL CS student, background in DSP from audio, new to finance). Favour clarity over cleverness, and explain the math behind design choices (frequency response, group delay, Riccati, etc.) when introducing them.

## Stack

Python 3.11+, numpy, pandas, scipy, matplotlib, yfinance, pytest. No backtesting frameworks: everything is built from scratch.

## Tooling

- Lint and format with **ruff**: `ruff check .` and `ruff format .`
- Run tests with **pytest**: `pytest`
- Downloaded market data goes in `data/` (git-ignored).

## Workflow

- **Work in the main checkout, on `main`.** No git worktrees, no feature branches, for the main session and every subagent alike.
- **Tests:** follow the `write-tests` skill. `tests/` mirrors the source tree. Use `test-agent` only when I ask for it, otherwise write tests inline.
- **Docs:** follow the `write-docs` skill for the README, docs, docstrings and theory notes.
- **Review before committing**, with the `review-changes` skill:
  - any change to code logic: `deep-review-agent` (Sonnet 5.5);
  - docs-only or test-only changes, or a small fix after a deep review: `quick-review-agent` (Haiku 5.5).
- Show me the commit message before committing.
