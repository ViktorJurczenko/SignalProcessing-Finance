# Signal processing for finance

This project treats asset prices as noisy signals, and trend following as a filter design problem. The trend is the low-frequency part of a log price, and the day-to-day noise is spread over every frequency. A causal low-pass filter can separate the two, and the slope of the filtered price can serve as a trading signal.

It is a personal learning project. I am a third-year computer science student at EPFL. I have a background in DSP, and this project is where I apply it to finance for the first time. Everything is built from scratch in Python, with numpy, pandas, scipy and matplotlib, and no backtesting framework, so every step can be read and tested. The prices come from Yahoo Finance, through yfinance.

The first part, which measures what the input signals look like, is done. The trend filters themselves are a work in progress (see [Trend filters](#trend-filters-work-in-progress)).

The reasoning behind each part is in the [theory notes](docs/theory/README.md), written from first principles and meant to be read in order:

1. [Autocorrelation and power spectrum](docs/theory/autocorrelation-and-psd.md): what the signals are, and how their structure looks in time and in frequency.
2. [Distribution of returns](docs/theory/return-distribution.md): how far daily returns are from a normal distribution.
3. [Volatility](docs/theory/volatility.md): how large the noise is, and how it changes over time.

## Highlights

These come from the first part of the project, on the full daily history of each asset through 20.11.2026.

- **Daily returns are nearly uncorrelated, but their size is not.** SPY's lag-1 autocorrelation is -0.08 for its returns and 0.28 for their absolute value.
- **Extreme days are far more frequent than a normal distribution predicts.** SPY has 52 days beyond 4 standard deviations, where a normal model of the same σ expects about one half.
- **Volatility moves in regimes and spikes in crises.** SPY's rolling 3-month volatility ranges from 5.1% per year (13.12.2017) to 73.9% per year (11.12.2008).
- **Log prices behave like integrated white noise.** Their power spectrum falls as $1/f^2$, a slope of -2 on log-log axes, while the spectrum of returns is roughly flat, which is the split a low-pass trend filter relies on.

## Assets

| Ticker | What it is | Stands for | History from |
|---|---|---|---|
| SPY | SPDR S&P 500 ETF, a fund tracking 500 large US companies | the US stock market | 29.01.1993 |
| TLT | iShares 20+ Year Treasury Bond ETF | long-term US interest rates | 30.07.2002 |
| GLD | SPDR Gold Shares, a fund backed by physical gold | the gold price | 18.11.2004 |
| BTC-USD | bitcoin, in US dollars | cryptocurrencies | 17.09.2014 |

**Why these four.** They cover different kinds of markets, with different noise levels and calendars. The three funds trade on weekdays, about 252 days a year, and bitcoin trades every day. Prices are daily closes from Yahoo Finance, adjusted for splits and dividends, so a change in price is the asset's total return.

## Methods

| Method | Used for | Explained in |
|---|---|---|
| Log prices and log returns | the signals: log returns add over time, so a filter on them stays linear | [autocorrelation and power spectrum, section 1](docs/theory/autocorrelation-and-psd.md#1-the-signals) |
| Sample autocorrelation and its white-noise band | whether today's return says anything about tomorrow's | [autocorrelation and power spectrum, section 3](docs/theory/autocorrelation-and-psd.md#3-autocorrelation) |
| Power spectral density (PSD), by Welch's method | where prices and returns carry their power in frequency | [autocorrelation and power spectrum, section 5](docs/theory/autocorrelation-and-psd.md#5-power-spectral-density) |
| Excess kurtosis and quantile-quantile (Q-Q) plots | how far returns are from a normal distribution | [distribution of returns](docs/theory/return-distribution.md) |
| Annualized and rolling volatility | how large the noise is, and how it changes over time | [volatility](docs/theory/volatility.md) |

## Project status

| Area | Status |
|---|---|
| Market data: download and cache daily prices | done, tested |
| Signal statistics: returns, autocorrelation, spectrum, distribution, volatility | done, tested, with [theory notes](docs/theory/README.md) |
| Trend filters: SMA, EMA, MACD, Kalman | in progress |
| Trading signals, backtest and performance metrics | planned |

## Results

### Returns look white, prices look integrated

```
python figures/plot_data_overview.py     # downloads the data if not cached, saves 8 PNGs in figures/output/data_overview/
```

![PSD of log prices and log returns, Welch's method, log-log axes, one panel per asset](figures/output/data_overview/8_power_spectra.png)

*One-sided PSD of the log price (color) and of the log return (gray), by Welch's method with 512-sample segments, on log-log axes. The dashed line is a $1/f^2$ reference.*

A log price is the running sum of its returns, so it is the output of an integrator fed with roughly white noise. Its spectrum then falls as $1/f^2$, as the figure shows. This is where the trend filters come in: the trend lives at the low-frequency end, where the price carries most of its power, and the noise is the flat, broadband part. The full analysis, with the autocorrelation side of the same picture, is in the [autocorrelation and power spectrum note](docs/theory/autocorrelation-and-psd.md#6-returns-look-white-prices-look-integrated).

### Returns have fat tails, and volatility comes in clusters

| Asset | Excess kurtosis | Days beyond ±4σ | Expected if normal | Rolling σ in % per year, lowest to highest |
|---|---|---|---|---|
| Normal | 0 | | | |
| SPY | 11.4 | 52 | 0.5 | 5.1 to 73.9 |
| TLT | 3.4 | 16 | 0.4 | 6.0 to 37.6 |
| GLD | 6.5 | 22 | 0.4 | 7.9 to 50.1 |
| BTC-USD | **12.0** | 29 | 0.3 | 18.7 to 154.7 |

*Full history of each asset through 20.11.2026. Rolling σ over a 63-sample window, about 3 months for the funds. The commands are in the [distribution](docs/theory/return-distribution.md#reproducing) and [volatility](docs/theory/volatility.md#reproducing) notes.*

Every asset is far from normal. For SPY, TLT and BTC-USD, the most extreme days cluster in the 2008 crisis and in March 2020. For the filters, this means the noise level is not constant. A filter tuned on calm years will see much larger noise in a crisis. The details are in the [distribution](docs/theory/return-distribution.md) and [volatility](docs/theory/volatility.md) notes.

## Trend filters (work in progress)

This part is being built. What follows is the plan, not a result.

The idea is to extract the trend of a log price with a causal low-pass filter, that is a filter which only uses past and present prices, since a trading rule cannot see the future. Each filter takes a price series and returns a filtered series, so any of them can be swapped into the same pipeline:

| Filter | What it is, for a DSP reader |
|---|---|
| SMA, simple moving average | a boxcar FIR filter, the average of the last $N$ prices |
| EMA, exponential moving average | the one-pole IIR low-pass filter |
| MACD, moving average convergence divergence | the difference of a fast and a slow EMA, a band-pass filter |
| Kalman filter | a trend estimated from a state-space model of price, slope and noise |

**The central trade-off.** A causal filter cannot react to a turn it hasn't seen yet. The smoother it is, the more noise it removes, and the longer it lags behind the trend, which a group delay measures. Choosing a filter is choosing a point on that trade-off.

The slope of the filtered price will then become a position (long, short or flat), and a backtest written from scratch will evaluate it out of sample, that is on data the rule was not tuned on, and net of trading costs.

## Setup

Python 3.11 or later. From the project root:

```
python -m venv .venv
.venv\Scripts\activate          # Windows. On macOS or Linux: source .venv/bin/activate
pip install -r requirements.txt  # dependencies, and the package itself in editable mode
```

## Usage

```
python scripts/download_data.py            # downloads the four assets into data/, skipping cached ones
python scripts/download_data.py --refresh  # downloads everything again, to get recent days
python figures/plot_data_overview.py       # saves the 8 overview figures in figures/output/data_overview/
```

The data is downloaded from Yahoo Finance on first use and cached as CSV files in `data/`, which is not tracked.

## Testing

```
pytest           # unit tests of both packages, no network needed
ruff check .     # lint
ruff format .    # format
```

## Architecture

| Path | Holds |
|---|---|
| `src/marketdata/` | the assets studied, and downloading and caching their daily prices. The only code that touches the network |
| `src/signalstats/` | log prices and returns, and their statistics: spectral, distribution, volatility |
| `scripts/` | thin entry points, such as `download_data.py` |
| `figures/` | plotting code, `plotting.py` and one `plot_<topic>.py` script per set of figures, with the saved PNGs in `figures/output/` |
| `docs/theory/` | [theory notes](docs/theory/README.md): the reasoning, assumptions and limits behind each component |
| `tests/` | unit tests, mirroring the packages in `src/` |

**Why this split.** Computation stays pure and tested, and I/O stays at the edges. Downloading lives in one module, and plotting lives outside the packages, so the math can be tested without network or display.

## License

[MIT](LICENSE)
