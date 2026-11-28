# Autocorrelation and power spectrum

Before designing a filter, I want to know what its input looks like. Two questions matter for a trend follower. First, do today's returns say anything about tomorrow's? Second, at which frequencies does a price series carry its power, and where does the noise sit?

The autocorrelation answers the first question in the time domain, and the power spectral density (PSD) answers the second in the frequency domain. They form a Fourier pair, so they describe the same second-order structure from two sides. Both rest on one assumption, stationarity, which section 2 states before anything is computed.

The code is in [spectral.py](../../src/signalstats/spectral.py), and the figures come from [plotting.py](../../figures/plotting.py).

## 1. The signals

Let $P_t$ be an asset's adjusted close on trading day $t$, in USD. The pipeline works on two signals derived from it:

| Signal | Definition | Code |
|---|---|---|
| log price | $p_t = \ln P_t$ | [`to_log_price`](../../src/signalstats/log_returns.py#L48-L62) |
| log return | $r_t = \ln(P_t / P_{t-1}) = p_t - p_{t-1}$ | [`to_log_return`](../../src/signalstats/log_returns.py#L22-L45) |

Time is counted in samples, one per trading day. The funds (SPY, TLT, GLD) trade about 252 days a year, and BTC-USD trades every day, about 365 a year. In the formulas below, $x_t$ stands for any signal, $t = 0, \dots, n-1$, and $n$ is its number of samples.

## 2. Stationarity, the assumption behind both tools

### 2.1 What it means

A signal is a single path drawn from a random process. Its autocorrelation is defined in general as a function of two times:

$$
\large R(x_t, x_{t+k}) = \mathbb{E}[x_t \, x_{t+k}]
$$

It can change with $t$, not only with the lag $k$. It depends only on $k$ when the process is wide-sense stationary (WSS):

$$
\large \mathbb{E}[x_t] = \mu \quad\text{and}\quad R(x_t, x_{t+k}) = R(k) \quad \text{for every } t
$$

Here $\mu$ is a constant mean, and $R(k)$ is in the squared units of $x$. In words, the mean, the variance and the way samples co-vary do not drift over time.

The covariance between two samples is their autocorrelation with the mean's contribution removed:

$$
\large \operatorname{Cov}(x_t, x_{t+k}) = R(x_t, x_{t+k}) - \mu^2
$$

Two simplifications turn this into a single function of the lag, $R(k)$, used everywhere below.

**Why $R(k)$ and not $R(x_t, x_{t+k})$.** I assume the signals are WSS (section 2.2 discusses how well that holds). The autocorrelation then depends on the lag $k$ alone, not on the time $t$.

**Why the $\mu^2$ term drops.** Every signal on this page is centred before anything is computed, by subtracting its mean, so $\mu = 0$. The covariance is then the autocorrelation itself, $\operatorname{Cov}(x_t, x_{t+k}) = R(k)$, and the variance is $\sigma^2 = R(0)$. In practice the mean subtracted is the sample mean $\bar{x}$, an estimate of $\mu$ (section 3.2).

A second assumption hides behind every estimate on this page. We only have one price history, not many draws of it. Averaging over time therefore has to stand in for averaging over draws, which is called ergodicity. Without it, a time average would not converge to $R(k)$ even with infinite data.

**Why it matters here.** Both estimators below use one mean for the whole series and average products over all $t$. Doing so treats every $t$ as having the same expected product, which is exactly the WSS assumption.

### 2.2 Which of our signals are stationary

We can't prove a real series is stationary. It is a model, and it holds better for some signals than others.

| Signal | Stationary? | Why |
|---|---|---|
| log price $p_t$ | No | It behaves roughly like a random walk, $p_t = p_{t-1} + r_t$. If the returns have variance $\sigma^2$, then $\operatorname{Var}(p_t)$ grows like $t \sigma^2$, so the variance depends on $t$ |
| log return $r_t$ | Roughly, in the mean. Debatable in the variance | The mean stays close to zero. But volatility comes in calm and turbulent regimes ([figure 6](../../figures/output/data_overview/6_rolling_volatility.png)) |

Taking differences, $r_t = p_t - p_{t-1}$, is the step that removes the random walk. Section 5.3 shows it is a high-pass filter.

Volatility regimes do not break stationarity on their own. A model can have a conditional variance (the variance given the recent past) that moves from day to day while its unconditional variance (the long-run average) stays constant. The standard volatility models of finance work this way and are stationary. Structural changes over decades, such as a market that is not the same in 1995 and 2025, are harder to dismiss.

**How I use the assumption.** I read every autocorrelation and spectrum on this page as an average over the sample, not as a fixed property of the market. Section 7 lists what this costs.

## 3. Autocorrelation

### 3.1 Definition

We want to know how much a sample resembles the sample $k$ steps later. $R(k)$ of the centred signal answers this, but its scale is the signal's variance, so values can't be compared across assets. Statistics therefore divides it by the variance $R(0)$, which gives the autocorrelation coefficient:

$$
\large \rho(k) = \frac{R(k)}{R(0)}
$$

The two fields use the word differently. In signal processing, "autocorrelation" usually means $R(k)$. In statistics, it means $\rho(k)$. The code's `autocorrelation` follows statistics and returns $\rho(k)$, and so does the rest of this page from here on.

Here $R(0) = \sigma^2$ is the variance, so $\rho(0) = 1$ and $-1 \le \rho(k) \le 1$. A positive $\rho(k)$ means samples $k$ steps apart tend to sit on the same side of the mean. A negative one means they tend to flip.

Two textbook cases are useful later:

| Process | $\rho(k)$ for $k \ge 1$ |
|---|---|
| white noise (uncorrelated samples) | $0$ |
| each sample is a fraction $\phi$ of the previous one plus white noise $e_t$, so $x_t = \phi x_{t-1} + e_t$ | $\phi^k$ |

### 3.2 The classic estimator

[`autocorrelation`](../../src/signalstats/spectral.py#L12-L40) computes the classic statistical estimator of the autocorrelation. With $\bar{x} = \frac{1}{n}\sum_{t=0}^{n-1} x_t$ the mean of the whole series:

$$
\large \hat{\rho}(k) = \frac{\sum_{t=0}^{n-1-k} (x_t - \bar{x})(x_{t+k} - \bar{x})}{\sum_{t=0}^{n-1} (x_t - \bar{x})^2}
$$

The numerator pairs each sample with the one $k$ steps later, which leaves $n - k$ products. The denominator is the sum of squares over all $n$ samples.

In the code, `centered` $= x_t - \bar{x}$ and `variance_sum` is the denominator ([spectral.py](../../src/signalstats/spectral.py#L36-L40)):

```python
centered = values - values.mean()
variance_sum = centered @ centered
if np.ptp(values) == 0:
    raise ValueError("x is constant, so its autocorrelation is undefined")
return np.array([centered[:-k] @ centered[k:] for k in range(1, max_lag + 1)]) / variance_sum
```

The slices line the samples up so that `@` (the dot product) computes the numerator:

```
centered[:-k]:  c_0   c_1      ...  c_{n-1-k}
centered[k:]:   c_k   c_{k+1}  ...  c_{n-1}
```

**Why divide by the full sum, not by $n - k$ terms?** Dividing each numerator by its own $n - k$ would remove a small bias, but it costs two properties. The full-sum version always gives $|\hat{\rho}(k)| \le 1$, and its sequence is positive semi-definite, so its Fourier transform (a spectrum, section 5) is never negative. The $n - k$ version can break both, and its variance grows at large lags where few products remain.

**Known cost.** The estimator shrinks $\rho(k)$ toward zero by a factor of about $1 - k/n$. With SPY's $n$ = 8511 daily returns and lags up to 40, the factor is at least 0.995, so the bias is negligible here.

### 3.3 Worked example

Take $x = (1, 2, 3, 4)$, the case pinned in [test_spectral.py](../../tests/signalstats/test_spectral.py#L24-L28). The mean is 2.5, so the deviations are $(-1.5, -0.5, 0.5, 1.5)$ and the denominator is $2.25 + 0.25 + 0.25 + 2.25 = 5$.

| Lag $k$ | Products | Numerator | $\hat{\rho}(k)$ |
|---|---|---|---|
| 1 | $(-1.5)(-0.5) + (-0.5)(0.5) + (0.5)(1.5)$ | 1.25 | 0.25 |
| 2 | $(-1.5)(0.5) + (-0.5)(1.5)$ | -1.5 | -0.3 |
| 3 | $(-1.5)(1.5)$ | -2.25 | -0.45 |

A straight ramp is the opposite of stationary. On a long ramp, $\hat{\rho}(k)$ stays close to 1 for every small lag, which is what a raw price series gives. That is why the autocorrelation is computed on returns, never on prices.

### 3.4 The white-noise band

A sample autocorrelation is never exactly zero, even for pure noise. To judge whether a value is real, we compare it to the spread it would have under white noise. For independent, identically distributed (iid) samples with finite variance, each $\hat{\rho}(k)$ is approximately normal with mean 0 and standard deviation $1/\sqrt{n}$. A value then falls inside

$$
\large \pm \frac{z}{\sqrt{n}}
$$

with the chosen probability, where $z$ is the standard normal quantile (1.96 at 95%). [`white_noise_band`](../../src/signalstats/spectral.py#L43-L63) returns this half-width ([spectral.py](../../src/signalstats/spectral.py#L63)):

```python
return float(stats.norm.ppf(0.5 + confidence / 2) / np.sqrt(n))
```

For SPY, $n$ = 8511 gives a 95% band of $1.96/\sqrt{8511} \approx 0.021$.

The band holds at each lag on its own. Across 40 lags of white noise, about 5% of them, so 2 lags, are expected outside it by chance.

### 3.5 Guards

| Input | Why it breaks the formula | Guard |
|---|---|---|
| a NaN sample | it turns every sum into NaN | `ValueError` |
| a constant signal | the denominator is 0. The guard checks that every value is equal (`np.ptp`, the range), since rounding can leave the computed denominator tiny but not exactly 0 | `ValueError` |
| `max_lag` < 1 or `max_lag` ≥ $n$ | lag 0 is always 1, and lag $n$ has no product left | `ValueError` |

## 4. Returns are nearly uncorrelated, their size is not

![Autocorrelation of log returns and of absolute log returns, lags 1 to 40, one panel per asset](../../figures/output/data_overview/7_autocorrelation.png)

*Autocorrelation of daily log returns (gray) and of their absolute value (color), for lags 1 to 40 samples. The gray band is the 95% white-noise band of section 3.4. Drawn by [`plot_autocorrelation`](../../figures/plotting.py#L205-L243).*

| Asset | First and last date | $n$ (returns) | 95% band | $\hat{\rho}(1)$ of $r$ | lags of $r$ outside the band (out of 40) |
|---|---|---|---|---|---|
| SPY | 29.01.1993 to 20.11.2026 | 8511 | 0.021 | -0.080 | 11 |
| TLT | 30.07.2002 to 20.11.2026 | 6118 | 0.025 | -0.028 | 11 |
| GLD | 18.11.2004 to 20.11.2026 | 5536 | 0.026 | -0.014 | 3 |
| BTC-USD | 17.09.2014 to 20.11.2026 | 4447 | 0.029 | -0.022 | 6 |

*Computed with `autocorrelation` and `white_noise_band` on the cached data, through 20.11.2026.*

**Returns.** The gray curves stay close to the band. Yesterday's direction says almost nothing about today's. The largest value is SPY's $\hat{\rho}(1)$ = -0.08, a slight tendency for a day to reverse the previous one.

Still, SPY and TLT each have 11 lags outside the band, where white noise would give about 2. Part of this may be real dependence. Part is likely the band being too narrow. Section 3.4 assumed iid samples, and returns with volatility clustering are not iid. For uncorrelated but dependent returns, the spread of $\hat{\rho}(k)$ is wider than $1/\sqrt{n}$, which is a known result in econometrics. I have not measured how much of the excess this explains, so it is a hypothesis, not a finding.

**Absolute returns.** The colored curves sit far above the band at every lag, and decay slowly:

| Asset | $\hat{\rho}(1)$ of $\lvert r \rvert$ | $\hat{\rho}(10)$ | $\hat{\rho}(40)$ |
|---|---|---|---|
| SPY | 0.28 | 0.28 | 0.15 |
| TLT | 0.23 | 0.16 | 0.13 |
| GLD | 0.13 | 0.15 | 0.09 |
| BTC-USD | 0.21 | 0.12 | 0.07 |

A large move today, up or down, makes a large move tomorrow more likely, and the effect lasts for weeks. This is volatility clustering.

**Why it matters.** Uncorrelated does not mean independent. The autocorrelation only measures linear dependence. Returns have almost none, but their size is strongly dependent. So a near-zero autocorrelation of returns does not prove they are unpredictable in every sense, and it is also the reason the iid band above is suspect.

## 5. Power spectral density

### 5.1 Definition

The PSD $S(f)$ tells how a signal's variance is spread over frequency $f$, in cycles per sample. Here $f$ runs from 0 to 0.5, the Nyquist frequency at one sample per day. A period of $1/f$ samples corresponds to frequency $f$, so $f$ = 0.01 is a cycle of 100 trading days.

For a WSS process, the PSD is the Fourier transform of the autocorrelation $R(k)$ of the centred signal. The code centres by default (`detrend`, section 5.2):

$$
\large S(f) = \sum_{k=-\infty}^{\infty} R(k)\, e^{-i 2\pi f k}
$$

This is the Fourier pair mentioned at the top. White noise has $R(k) = 0$ for $k \ne 0$, so only the $k = 0$ term remains and $S(f) = \sigma^2$ is flat. Every frequency carries the same power, hence the name "white".

The code returns the one-sided PSD, which folds the negative frequencies onto the positive ones and doubles them. A white noise of variance $\sigma^2$ therefore has a flat one-sided level of $2\sigma^2$. Integrating it over $[0, 0.5]$ gives back $\sigma^2$, the variance.

### 5.2 Welch's estimator

The squared magnitude of one FFT over the whole series (the periodogram) is a very noisy PSD estimate, however long the series. Welch's method cuts the series into overlapping segments of $L$ samples, takes the FFT of each, and averages their squared magnitudes. Averaging lowers the noise, at the cost of a coarser frequency resolution of $1/L$. Before each FFT, a constant or a straight line is removed from the segment (the `detrend` argument).

[`power_spectral_density`](../../src/signalstats/spectral.py#L66-L92) leaves all of this to `scipy.signal.welch`, with `nperseg` $= L$ ([spectral.py](../../src/signalstats/spectral.py#L92)):

```python
return signal.welch(values, fs=1.0, nperseg=min(nperseg, len(values)), detrend=detrend)
```

**Why $L$ = 512.** The resolution is then $1/512 \approx 0.002$ cycles per sample, a period of about 2 years of fund trading days, or 1.4 years for BTC. SPY's history still splits into about 32 segments, enough to smooth the estimate.

### 5.3 Prices and returns are linked by two inverse filters

The return is the day-to-day change of the log price, and the log price is the running sum of the returns. Each operation undoes the other, so they are two filters, one the inverse of the other:

| Direction | Operation | Transfer function | Kind of filter |
|---|---|---|---|
| log price → return | difference, $r_t = p_t - p_{t-1}$ | $H_d(z) = 1 - z^{-1}$ | high-pass |
| return → log price | running sum, $p_t = p_{t-1} + r_t$ | $H_s(z) = \dfrac{1}{1 - z^{-1}}$ | low-pass (an integrator) |

**The intuition.** Differencing removes slow movements and keeps fast ones. A constant level has a difference of zero, and a slow drift has tiny differences, while a day-to-day zigzag survives in full. Summing does the opposite. Slow movements pile up day after day, while fast ups and downs cancel each other out.

**The gain at each frequency.** We want the power gain $\lvert H_d \rvert^2$ of differencing at frequency $f$, so we evaluate $H_d$ on the unit circle, $z = e^{i 2\pi f}$:

$$
\large \begin{aligned}
H_d &= 1 - e^{-i 2\pi f} \\
&= e^{-i\pi f} \left( e^{i\pi f} - e^{-i\pi f} \right) && \text{factor out } e^{-i\pi f} \\
&= e^{-i\pi f} \cdot 2i \sin(\pi f) && e^{i\theta} - e^{-i\theta} = 2i\sin\theta \\
\lvert H_d \rvert^2 &= 4 \sin^2(\pi f) && \lvert e^{-i\pi f} \rvert = 1
\end{aligned}
$$

The running sum is the inverse filter, so its power gain is the reciprocal, $\lvert H_s \rvert^2 = 1 / (4 \sin^2(\pi f))$. A filter multiplies the PSD by its power gain, which links the two spectra:

$$
\large S_r(f) = 4 \sin^2(\pi f) \, S_p(f) \quad\Longleftrightarrow\quad S_p(f) = \frac{S_r(f)}{4 \sin^2(\pi f)}
$$

| Frequency $f$ in cycles per sample | Period | Differencing gain $\lvert H_d \rvert^2$ | Running-sum gain $\lvert H_s \rvert^2$ |
|---|---|---|---|
| 0.01 | 100 days | 0.004 | 253 |
| 1/6 ≈ 0.17 | 6 days | 1 | 1 |
| 0.5 (Nyquist) | 2 days | 4 | 0.25 |

A 100-day cycle in the log price is nearly erased in the returns, and a 2-day zigzag comes out four times stronger in power. That is the high-pass at work.

**Why the price spectrum falls as 1/f².** Returns are close to white (section 6 checks it on the data), so $S_r(f)$ is roughly flat. The log price spectrum is that flat level times the running-sum gain. At low frequency $\sin(\pi f) \approx \pi f$, so $S_p(f) \approx S_r(f) / (2\pi f)^2$, which falls as $1/f^2$, a slope of -2 on log-log axes.

**Check on a number.** The two spectra cross where both gains equal 1, that is $\sin(\pi f) = 1/2$, at $f = 1/6 \approx 0.17$. Below it the log price carries more power than the returns, and above it less.

A random walk is not WSS (section 2.2), so strictly speaking $S_p$ is not defined. Welch's method still applies, because each segment is short and detrended, and the $1/f^2$ shape is what it measures on a random walk ([test_spectral.py](../../tests/signalstats/test_spectral.py#L115-L122)).

**Why a linear detrend for prices.** Over a 512-day segment, a log price usually drifts up or down. A ramp is not periodic in the segment, so its power leaks into every bin and hides the low end of the spectrum. Removing a straight line from each segment takes the drift out ([plotting.py](../../figures/plotting.py#L256-L258)). Returns have no such drift, so removing their mean is enough.

## 6. Returns look white, prices look integrated

![PSD of log prices and log returns, Welch's method, log-log axes, one panel per asset](../../figures/output/data_overview/8_power_spectra.png)

*One-sided PSD of the log price (color) and of the log return (gray), by Welch's method with `nperseg` = 512, on log-log axes. The dashed line is a $1/f^2$ reference through the price spectrum's lowest bin. The 0 Hz bin is left out, since it cannot be drawn on a log axis. Drawn by [`plot_power_spectra`](../../figures/plotting.py#L246-L269).*

**Returns are close to white.** The gray curves are roughly flat, at the level section 5.1 predicts:

| Asset | $\sigma$ in % per day | predicted level $2\sigma^2$ in units of 10⁻⁴ |
|---|---|---|
| SPY | 1.17 | 2.7 |
| TLT | 0.90 | 1.6 |
| GLD | 1.16 | 2.7 |
| BTC-USD | 3.47 | 24 |

*$\sigma$ is the sample standard deviation of each asset's daily log returns over its full history.*

The curves in the figure sit at these levels, up to the estimate's noise. SPY's curve rises slightly toward high frequencies. That is the frequency-domain view of its negative $\hat{\rho}(1)$ in section 4, since a tendency to reverse each day puts a little more power at the fastest frequencies.

**Prices follow 1/f².** The colored curves run parallel to the dashed line over most of the band, as the integrator of section 5.3 predicts. They cross the return spectra near $f \approx 0.15$ to $0.2$, close to the predicted $1/6$. Above it, the price curve bends below the return curve.

**Why it matters for the filters.** The trend this project wants to extract lives at the low-frequency end, where the price carries most of its power. The noise is the broadband part, spread almost evenly over all frequencies, like the return spectrum. A low-pass filter keeps the first and attenuates the second. The filters are not built yet, so this is the plan for them, not a measured result.

## 7. Limits

| Assumption | Why it may fail | Consequence |
|---|---|---|
| Returns are WSS over the full sample | volatility regimes, structural changes over decades | each autocorrelation and spectrum is an average over the sample. It can hide periods with different behaviour |
| The white-noise band assumes iid samples | volatility clustering makes returns dependent | the band is likely too narrow, so it overstates how many lags are significant (section 4) |
| The autocorrelation measures linear dependence only | the size of returns is strongly dependent (section 4) | a near-zero autocorrelation of returns does not mean they are independent or unpredictable |
| One sample per trading day | the funds trade about 252 days a year, BTC 365 | a frequency in cycles per sample is not the same calendar frequency for every asset. Compare BTC with the funds with care |
| Welch resolution of $1/L$ | with $L$ = 512, the lowest bin is a period of about 2 years | the PSD cannot separate cycles slower than that |

A practical way to probe the first limit is to recompute the autocorrelation on sub-periods, for example each decade, and see whether it moves. Formal statistical tests of stationarity exist, but they would need `statsmodels`, which the project does not use yet.

## Reproducing

```
python figures/plot_data_overview.py       # downloads the data if not cached, saves 8 PNGs in figures/output/data_overview/
pytest tests/signalstats/test_spectral.py  # the tests that pin both estimators, a few seconds
```
