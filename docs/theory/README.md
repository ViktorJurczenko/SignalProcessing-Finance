# Theory notes

These notes explain each part of the project from first principles to the code: what it computes, why I made each choice, what it assumes and where those assumptions break. They are written for a reader who knows programming but may be new to signal processing or to finance. The figures are the ones saved by the scripts in [figures/](../../figures/).

| Note | Covers | Code |
|---|---|---|
| [Autocorrelation and power spectrum](autocorrelation-and-psd.md) | stationarity, the classic autocorrelation estimator and its white-noise band, Welch's PSD, why returns look white and prices look integrated | [spectral.py](../../src/signalstats/spectral.py) |
| [Distribution of returns](return-distribution.md) | the normal benchmark, excess kurtosis, Q-Q plots, and how fat the tails of daily returns are | [distribution.py](../../src/signalstats/distribution.py) |
| [Volatility](volatility.md) | annualizing a daily σ, samples per year, the rolling volatility as a causal low-pass filter, and how volatility moves in regimes and crises | [volatility.py](../../src/signalstats/volatility.py) |
