# Distribution of returns

Many standard tools quietly assume that returns are normally distributed. The white-noise band of the [autocorrelation note](autocorrelation-and-psd.md#34-the-white-noise-band) does, and so does any reading of the standard deviation as "the" risk of an asset. This note checks how far daily log returns are from normal, and what that changes.

The code is in [distribution.py](../../src/signalstats/distribution.py), and the figures come from [plotting.py](../../figures/plotting.py). The symbols follow the autocorrelation note: $r_t$ is the daily log return, $n$ the number of samples, $\bar{x}$ the sample mean and $\sigma$ the standard deviation.

## 1. The normal benchmark

A normal distribution is fully set by its mean $\mu$ and its standard deviation $\sigma$. Its density is

$$
\large \varphi(x) = \frac{1}{\sigma\sqrt{2\pi}} \exp\left( -\frac{(x - \mu)^2}{2\sigma^2} \right)
$$

Under it, values far from the mean are very rare. A move beyond 4 standard deviations, in either direction, has a probability of about $6.3 \times 10^{-5}$, so about one day in 16,000 trading days, or once in 63 years.

[`fitted_normal_pdf`](../../src/signalstats/distribution.py#L60-L74) evaluates this density with the sample's mean and standard deviation, which gives the gray reference curve of figure 4 ([distribution.py](../../src/signalstats/distribution.py#L74)):

```python
return stats.norm.pdf(grid, values.mean(), values.std(ddof=1))
```

**Why a log density axis.** Taking the log of $\varphi$ gives $-(x - \mu)^2 / (2\sigma^2)$ plus a constant, a downward parabola. On that axis, any return far outside the parabola is a day the normal model would almost never produce, which a linear axis would hide in a flat line at zero.

## 2. Excess kurtosis

The kurtosis measures how much of a distribution's spread comes from rare, extreme values. It is the average fourth power of the deviations, scaled by $\sigma^4$. The fourth power makes a 10σ day count $10^4$ times as much as a 1σ day, so the extremes dominate. The normal distribution has a kurtosis of exactly 3, so the excess kurtosis subtracts it:

$$
\large \kappa = \frac{\mathbb{E}\left[(x - \mu)^4\right]}{\sigma^4} - 3
$$

A normal sample gives $\kappa \approx 0$. A positive $\kappa$ means values far from the mean are more frequent than under a normal distribution with the same $\sigma$. The regions far from the mean are called the tails, so this is described as fat tails. A negative $\kappa$ means such values are more rare than under a normal distribution.

[`excess_kurtosis`](../../src/signalstats/distribution.py#L19-L34) estimates it with statistical estimators of moments, $\frac{1}{n}\sum (x_t - \bar{x})^4$ over $\left(\frac{1}{n}\sum (x_t - \bar{x})^2\right)^2$, minus 3 ([distribution.py](../../src/signalstats/distribution.py#L34)):

```python
return float(stats.kurtosis(_clean(x, 4), fisher=True, bias=True))
```

Here `fisher=True` subtracts the 3, and `bias=True` keeps the plain $1/n$ moments without a small-sample correction, which is negligible at thousands of samples.

**Worked example.** Take the values $(-1, 1, -1, 1)$ ([test_distribution.py](../../tests/signalstats/test_distribution.py#L12-L14)). Their mean is 0, so each deviation is $\pm 1$. The estimated variance is $\sigma^2 = \frac{1}{4}(1 + 1 + 1 + 1) = 1$, so $\sigma = 1$ and $\sigma^4 = 1$ as well. The fourth moment is also $\frac{1}{4}(1 + 1 + 1 + 1) = 1$. The kurtosis is then $1 / 1 = 1$, and the excess kurtosis is $\kappa = 1 - 3 = -2$.

-2 is the smallest value $\kappa$ can take, because the fourth moment can never be smaller than $\sigma^4$. It happens when every value sits exactly one $\sigma$ from the mean. No value is far out, and none sits near the centre either. Returns are the opposite case, with many days close to the mean and a few very far from it, which pushes $\kappa$ well above 0.

**Known cost.** Because the extremes dominate, a handful of days decides the estimate on fat-tailed data, and it converges slowly. A kurtosis is a description of this sample, not a precise property of the asset.

## 3. The histograms have more quiet days and more huge days

![Histograms of daily log returns on a log density axis, with a fitted normal curve, one panel per asset](../../figures/output/data_overview/4_return_histograms.png)

*Histograms of daily log returns, 120 bins, on a log density axis, with the normal density of the same mean and standard deviation in gray. Drawn by [`plot_return_histograms`](../../figures/plotting.py#L132-L154).*

| Asset | Excess kurtosis | Days within ±0.5σ in % | Days between 1σ and 2σ in % | Days beyond ±3σ in % |
|---|---|---|---|---|
| Normal | 0 | 38.3 | 27.2 | 0.27 |
| SPY | 11.4 | 54.0 | 16.0 | 1.49 |
| TLT | 3.4 | 43.8 | 21.4 | 0.92 |
| GLD | 6.5 | 50.0 | 17.9 | 1.41 |
| BTC-USD | 12.0 | 57.2 | 14.9 | 1.82 |

*Full history of each asset through 20.11.2026, the same samples as the autocorrelation note. The command is under [Reproducing](#reproducing).*

**The shape is not normal.** The histograms rise above the gray curve at the centre, fall below it on the shoulders, and spread far beyond it at both ends. The table puts numbers on it. SPY has 54% of its days within half a σ of the mean, against 38% for a normal distribution, and 1.5% beyond 3σ, five times the normal 0.27%. To keep the same σ, those extra quiet and extra huge days are paid for by fewer medium days, between 1σ and 2σ.

**The excess kurtosis ranks the assets.** Every asset has a clearly positive κ, from 3.4 for TLT to 12.0 for BTC-USD. The ranking matches the table: the larger κ, the more days near the mean and beyond 3σ. TLT, the long-term Treasury bond fund, is the closest to normal, and it is still far from it.

## 4. Quantile-quantile plot

A single number cannot show where the distribution departs from the normal. The quantile-quantile (Q-Q) plot shows it point by point. We standardize the returns, $z_t = (r_t - \bar{x}) / \sigma$, sort them, and pair the $k$-th smallest, $z_{(k)}$, with where the $k$-th smallest of $n$ normal draws is expected:

$$
\large \left( F^{-1}\left( \frac{k - 0.5}{n} \right), \; z_{(k)} \right), \quad k = 1, \dots, n
$$

Here $F$ is the cumulative distribution function (CDF) of the standard normal distribution, $F(x) = P(Z \le x)$ for a standard normal $Z$. Its inverse $F^{-1}$ turns a probability into a number of standard deviations. Normal data falls on the diagonal.

In [`normal_qq`](../../src/signalstats/distribution.py#L37-L57), `sample` holds the $z_{(k)}$ and `theoretical` the normal quantiles ([distribution.py](../../src/signalstats/distribution.py#L55-L56)):

```python
sample = np.sort((values - values.mean()) / values.std(ddof=1))
theoretical = stats.norm.ppf((np.arange(1, n + 1) - 0.5) / n)
```

**Why $k - 0.5$.** It places each sample in the middle of its probability slot of width $1/n$. Using $k/n$ would ask for $F^{-1}(1)$ at the largest sample, which is infinite.

**Worked example.** The sample $(3, 1, 2)$ has mean 2 and standard deviation 1, so its sorted standardized values are $(-1, 0, 1)$. They are paired with $F^{-1}$ at $1/6$, $1/2$ and $5/6$, that is $(-0.97, 0, 0.97)$ ([test_distribution.py](../../tests/signalstats/test_distribution.py#L52-L57)).

## 5. Extreme days are far more frequent than normal, and they come in crises

![Q-Q plots of standardized daily log returns against a standard normal distribution, one panel per asset](../../figures/output/data_overview/5_qq_plots.png)

*Q-Q plots of standardized daily log returns against the standard normal distribution. The gray line is the diagonal, where normal data would fall. Drawn by [`plot_qq`](../../figures/plotting.py#L157-L177).*

| Asset | Worst day in σ | Best day in σ | Normal's most extreme quantile in σ | Days beyond ±4σ | Days beyond ±4σ if normal |
|---|---|---|---|---|---|
| SPY | -10.0 (16.03.2020) | +11.6 (13.10.2008) | ±3.85 | 52 | 0.5 |
| TLT | -7.7 (17.03.2020) | +8.1 (20.03.2020) | ±3.77 | 16 | 0.4 |
| GLD | -9.4 (30.01.2026) | +9.2 (17.09.2008) | ±3.74 | 22 | 0.4 |
| BTC-USD | -13.4 (12.03.2020) | +6.5 (07.12.2017) | ±3.69 | 29 | 0.3 |

*Same samples as section 3. The command is under [Reproducing](#reproducing).*

**The normal model breaks far from the mean.** The Q-Q points follow the diagonal up to about ±2σ, then bend away in an S-shape. SPY's worst and best days are 10 and 11.6 standard deviations from the mean, where a normal sample of the same size would reach about 3.85. SPY has 52 days beyond ±4σ, where a normal distribution would expect about one half.

**The extremes cluster in crises.** Six of the eight worst and best days in the table fall in the autumn 2008 crisis or in March 2020, often within a few days of each other. This is the volatility clustering of the [autocorrelation note](autocorrelation-and-psd.md#4-returns-are-nearly-uncorrelated-their-size-is-not), seen from the distribution's side.

**BTC-USD's extremes are lopsided.** Its worst day, -13.4σ, is twice as far out as its best, +6.5σ, so its large falls reach much further than its large rises. The other three assets are roughly symmetric.

Part of the excess of extreme days may come from the varying volatility itself. Mixing calm periods with a small σ and turbulent ones with a large σ produces too many extreme days overall, even if each period on its own were normal. Dividing each return by its recent volatility, from the [volatility note](volatility.md), would test this. I have not done it yet, so it is a hypothesis.

## 6. Consequences and limits

| Finding | Consequence |
|---|---|
| Extreme days are far more frequent than a normal model says | σ understates the risk of a crash. A position sized on σ alone loses more on bad days than the model predicts |
| A few days dominate the kurtosis | the values above describe this sample. They would move noticeably with another period or one crisis less |
| Tools that assume normal returns are approximate | the white-noise band and any normal-based significance test should be read loosely on returns |
| The distribution mixes calm and turbulent regimes | it is a full-sample average, which leans on the stationarity assumption of the [autocorrelation note](autocorrelation-and-psd.md#2-stationarity-the-assumption-behind-both-tools) |

A linear filter weights a 10σ day ten times as much as a 1σ day. I therefore expect the trend filters to jump after a crash day. That is an expectation for the filters, not yet a measured result.

## Reproducing

```
python figures/plot_data_overview.py           # downloads the data if not cached, saves 8 PNGs in figures/output/data_overview/
pytest tests/signalstats/test_distribution.py  # the tests that pin the three functions, a few seconds
```

The two tables come from this snippet, run from the project root:

```python
from scipy import stats
from marketdata.data import TICKERS, load_prices
from signalstats.distribution import excess_kurtosis, normal_qq
from signalstats.log_returns import to_log_return

for t in TICKERS:
    r = to_log_return(load_prices(t)["Close"]).dropna()
    theoretical, sample = normal_qq(r)
    z = (r - r.mean()) / r.std()
    a = z.abs()
    # section 3
    print(t, excess_kurtosis(r), (a < 0.5).mean(), ((a > 1) & (a < 2)).mean(), (a > 3).mean())
    # section 5
    worst, best = f"{r.idxmin():%d.%m.%Y}", f"{r.idxmax():%d.%m.%Y}"
    extremes = (sample[0], worst, sample[-1], best, theoretical[-1])
    print(t, *extremes, (a > 4).sum(), len(r) * 2 * stats.norm.sf(4))
```

The normal row of section 3 is `stats.norm.cdf(0.5) - stats.norm.cdf(-0.5)`, `2 * (stats.norm.cdf(2) - stats.norm.cdf(1))` and `2 * stats.norm.sf(3)`.
