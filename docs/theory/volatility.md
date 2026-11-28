# Volatility

The [autocorrelation note](autocorrelation-and-psd.md) shows that returns are nearly uncorrelated but their size is not, and the [distribution note](return-distribution.md) that extreme days come in crises. Both point to the same thing: the noise level of returns changes over time. This note measures that level, the volatility, and how it moves.

The code is in [volatility.py](../../src/signalstats/volatility.py), and the figures come from [plotting.py](../../figures/plotting.py). The symbols follow the other notes: $r_t$ is the daily log return, $n$ the number of samples and $\sigma$ the standard deviation.

## 1. Volatility is a standard deviation, annualized

The volatility of an asset is the standard deviation of its returns. A daily σ of 0.0117 is hard to read, so finance quotes it per year, as a percentage. The question is how a daily σ turns into a yearly one.

**Derivation.** The log return over a year is the sum of the daily log returns, since the log of a product of price ratios is a sum. With $N_y$ samples per year, the variance of a sum is the sum of the variances plus every covariance between pairs of days:

$$
\large \mathrm{Var}\left( \sum_{t=1}^{N_y} r_t \right) = \sum_{t=1}^{N_y} \mathrm{Var}(r_t) + \sum_{s \ne t} \mathrm{Cov}(r_s, r_t) = N_y \sigma^2
$$

The covariances drop because returns are nearly uncorrelated ([autocorrelation note, section 4](autocorrelation-and-psd.md#4-returns-are-nearly-uncorrelated-their-size-is-not)). Uncorrelated is enough here, so the volatility clustering, which makes returns dependent but not correlated, does not break this step. The variances add up to $N_y \sigma^2$ when every day has the same σ. Taking the square root gives the annualized volatility:

$$
\large \sigma_{\text{year}} = \sigma \sqrt{N_y}
$$

**Worked example.** SPY's daily σ over its full history is 0.01168, and it trades 251.8 days per year (section 2). Then $\sqrt{251.8} = 15.87$, and $\sigma_{\text{year}} = 0.01168 \times 15.87 = 0.185$, so 18.5% per year.

**Checking the square-root rule.** The rule predicts the yearly σ from daily data. It can also be measured directly, without the rule, from yearly returns:

1. Cut each history into consecutive, non-overlapping blocks of $N_y$ samples, so each block covers about one year. SPY's 8511 returns give 33 full blocks, and the leftover samples at the end are dropped.
2. Sum the daily log returns inside each block. Each sum is the log return over that block's year, so SPY gives 33 yearly returns.
3. Take the standard deviation of those yearly returns. It measures how much one year's return typically differs from another's, which is the yearly volatility.

The value is therefore not an average of the yearly returns. It is their spread around their own mean. The table puts the two side by side:

| Asset | Predicted yearly σ in % | Measured σ of the yearly returns in % | Number of yearly blocks $m$ | Relative noise of the measured σ in % |
|---|---|---|---|---|
| SPY | 18.5 | 17.3 | 33 | ±13 |
| TLT | 14.2 | 12.7 | 24 | ±15 |
| GLD | 18.4 | 18.9 | 21 | ±16 |
| BTC-USD | 66.3 | 81.6 | 12 | ±21 |

*Predicted: $\sigma \sqrt{N_y}$, the daily σ over the full history times the square root of the samples per year. Measured: the standard deviation of the $m$ yearly block returns. A standard deviation estimated from only $m$ values is itself uncertain. For normal data its relative standard error is about $1 / \sqrt{2(m-1)}$, given in the last column. For SPY, ±13% of 17.3 is about ±2.2 points. The command is under [Reproducing](#reproducing).*

Every gap between the predicted and the measured σ is within about one standard error, so the rule holds as far as a few dozen years can tell. BTC-USD's gap is the largest, 23%, with only 12 yearly returns to measure it.

## 2. Samples per year

$N_y$ is not the same for every asset. The funds trade on weekdays except market holidays, and BTC-USD trades every day. [`periods_per_year`](../../src/signalstats/volatility.py#L7-L28) measures it from the dates instead of assuming 252 or 365 ([volatility.py](../../src/signalstats/volatility.py#L25-L28)):

```python
years = (series.index[-1] - series.index[0]).days / 365.25
return (len(series) - 1) / years
```

The numerator counts the steps between samples, $n - 1$, and the denominator the years between the first and last date. The 365.25 averages over leap years.

**Worked example.** 366 samples, one per calendar day, span 365 days, so 365 steps over $365 / 365.25$ years give 365.25 samples per year ([test_volatility.py](../../tests/signalstats/test_volatility.py#L17-L19)). On our data, SPY, TLT and GLD give 251.6 to 251.8, and BTC-USD gives 365.25, since it trades every calendar day. A plain weekday calendar would give 260.9, and the gap of about 9 days per year is the market holidays.

**Why measure it.** A fixed 252 would annualize BTC-USD with the wrong factor, $\sqrt{252}$ instead of $\sqrt{365}$, and understate its volatility by 17%.

## 3. Rolling volatility

A single σ over 30 years hides how the volatility changes. [`rolling_volatility`](../../src/signalstats/volatility.py#L31-L58) computes it over a sliding window of the last $W$ returns instead:

$$
\large \sigma_t = \sqrt{N_y} \sqrt{ \frac{1}{W-1} \sum_{j=0}^{W-1} \left( r_{t-j} - \bar{r}_t \right)^2 }
$$

Here $\bar{r}_t$ is the mean of the same $W$ returns. In the code, `window` $= W$ and `periods` $= N_y$ ([volatility.py](../../src/signalstats/volatility.py#L58)):

```python
return returns.rolling(window).std() * np.sqrt(periods)
```

The pandas `std` divides by $W - 1$ by default. The first $W - 1$ values are NaN, because the window is not full yet.

**Why causal.** The value at day $t$ uses returns up to and including $t$, never later ones ([test_volatility.py](../../tests/signalstats/test_volatility.py#L56-L64)). A trading rule can then use it without looking into the future.

**It is a low-pass filter.** Up to the window mean, $\sigma_t^2$ is a moving average of $r_t^2$ over $W$ samples, a filter with $W$ equal taps. That smooths the day-to-day noise of $r_t^2$, at the cost of a delay of $(W - 1)/2$ samples. It is the same trade-off as the trend filters, applied to the size of the returns instead of their level.

**Why $W = 63$.** It is about one quarter of trading days, $252 / 4$. A shorter window reacts faster but is noisier. For normal data, the relative noise of a σ estimated from $W$ samples is about $1 / \sqrt{2(W - 1)}$, so 9% at $W = 63$, and fat tails make it larger. A longer window is smoother but lags more. At 63 the delay is 31 samples, about a month and a half for the funds. For BTC-USD, 63 samples are only about two months of calendar time.

**Why not an exponentially weighted average.** Weighting recent days more reacts faster and fades a crisis out smoothly. The plain window is simpler, and each value is an ordinary σ over a known period. I keep it for now.

## 4. Volatility moves in regimes and spikes in crises

![Rolling 63-sample annualized volatility of SPY, TLT, GLD and BTC-USD on one log axis](../../figures/output/data_overview/6_rolling_volatility.png)

*Annualized volatility over a rolling 63-sample window, all assets on one log axis. Drawn by [`plot_rolling_volatility`](../../figures/plotting.py#L180-L202).*

| Asset | Full-sample σ in % per year | Median rolling σ in % per year | Lowest rolling σ in % per year | Highest rolling σ in % per year | Highest / lowest |
|---|---|---|---|---|---|
| SPY | 18.5 | 13.8 | 5.1 (13.12.2017) | 73.9 (11.12.2008) | 14.4 |
| TLT | 14.2 | 12.6 | 6.0 (01.06.2007) | 37.6 (18.05.2020) | 6.3 |
| GLD | 18.4 | 15.5 | 7.9 (14.08.2018) | 50.1 (10.12.2008) | 6.4 |
| BTC-USD | 66.3 | 59.4 | 18.7 (10.10.2016) | 154.7 (06.02.2018) | 8.3 |

*Full history of each asset through 20.11.2026, the same samples as the other notes. Full-sample σ: one standard deviation over the whole history, annualized as in section 1. Rolling σ: the value of the curve in the figure, one per day, each computed from the 63 returns ending that day and annualized the same way. The median, lowest and highest are taken over all those days. The date next to a value is the last day of its 63-sample window. The command is under [Reproducing](#reproducing).*

**Volatility is far from constant.** Each asset's rolling σ varies by a factor of 6 to 14 over its history. SPY swings from 5% per year in late 2017 to 74% at the end of 2008. A single σ for the whole period describes neither the calm years nor the crises.

**Crises raise every asset at once.** The funds peak together at the end of 2008 and in spring 2020. Diversifying across assets helps less exactly when it is needed most.

**Spikes rise fast and fade slowly.** A crisis lifts the volatility within days, then it takes months to come back down. This is the persistence seen in the autocorrelation of $|r_t|$, which stays positive for many lags ([autocorrelation note, section 4](autocorrelation-and-psd.md#4-returns-are-nearly-uncorrelated-their-size-is-not)). Part of the shape is the window itself. A single huge day keeps the rolling σ high for exactly 63 samples, then drops out at once, which gives the flat tops and sudden falls, the clearest on BTC-USD.

**The median sits below the full-sample σ.** SPY's median rolling σ is 13.8%, but its full-sample σ is 18.5%. The few crisis months pull the full-sample σ up, so a typical quarter is calmer than the headline σ says. This is the same effect as in the [distribution note](return-distribution.md#5-extreme-days-are-far-more-frequent-than-normal-and-they-come-in-crises), where the extreme days inflate the σ they are measured in.

**BTC-USD lives on another scale.** Its median is 59% per year, four times the funds' 12.6 to 15.5%. Even its calmest quarter, 18.7%, is above the funds' typical level. The log axis shows these ratios as equal distances.

## 5. Limits

| Limit | Consequence |
|---|---|
| The window trades noise for delay | $W = 63$ gives about 9% noise and a 31-sample delay. No window is right for both calm and crisis periods |
| A single day enters and leaves the window at once | the rolling σ jumps up on a crash day and drops 63 samples later, with nothing having changed in the market |
| Annualizing assumes uncorrelated returns with a steady σ | the yearly check agrees within its noise, but during a crisis the $\sqrt{N_y}$ scaling turns one bad quarter into an alarming yearly number |
| The window mean is subtracted | over 63 days the mean is noisy, but it is about 0.0004 against a σ of 0.0117 for SPY, so it barely matters |
| $N_y$ is an average | gaps such as weekends count as one sample, so a Monday return covers three calendar days but counts like any other day |
| The full-sample statistics of the other notes mix regimes | they lean on the stationarity assumption, which this figure shows is only approximate for the variance |

## Reproducing

```
python figures/plot_data_overview.py         # downloads the data if not cached, saves 8 PNGs in figures/output/data_overview/
pytest tests/signalstats/test_volatility.py  # the tests that pin both functions, a few seconds
```

The two tables come from this snippet, run from the project root:

```python
import numpy as np
from marketdata.data import TICKERS, load_prices
from signalstats.log_returns import to_log_return
from signalstats.volatility import periods_per_year, rolling_volatility

for t in TICKERS:
    r = to_log_return(load_prices(t)["Close"]).dropna()
    p = periods_per_year(r)
    v = rolling_volatility(r, 63).dropna()
    k = round(p)
    yearly = [r.iloc[i : i + k].sum() for i in range(0, len(r) - k + 1, k)]
    noise = 1 / np.sqrt(2 * (len(yearly) - 1))
    # section 1
    print(t, p, r.std() * np.sqrt(p), np.std(yearly, ddof=1), len(yearly), noise)
    # section 4
    low, high = f"{v.idxmin():%d.%m.%Y}", f"{v.idxmax():%d.%m.%Y}"
    print(t, v.median(), v.min(), low, v.max(), high, v.max() / v.min())
```
