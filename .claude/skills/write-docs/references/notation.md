# Notation

The project's symbols and terms, so every doc writes the same thing the same way. Add a row the first time a doc introduces a symbol. `scripts/check_doc_claims.py` treats the backticked tokens in each table's first column as math, not code names.

## Symbols

| Symbol | LaTeX | Code name | Meaning and units |
|---|---|---|---|
| `x_t` | `x_t` | `x` | input sample at time `t` |
| `y_t` | `y_t` | `y` | output sample at time `t` |
| `n` | `n` | `len(x)` | number of samples |
| `P_t` | `P_t` | `prices` | adjusted close on trading day `t`, in USD |
| `p_t` | `p_t` | `to_log_price(prices)` | log price, `ln P_t` |
| `r_t` | `r_t` | `to_log_return(prices)` | daily log return, `p_t - p_{t-1}` |
| `x̄` | `\bar{x}` | `values.mean()` | sample mean over the whole series |
| `σ²` | `\sigma^2` | | variance |
| `R(k)` | `R(x_t, x_{t+k})`, `R(k)` | | autocorrelation `E[x_t x_{t+k}]`, a function of the lag `k` (samples) alone for a WSS process. Signals are centred, so it is also the covariance. Don't introduce a separate autocovariance symbol |
| `ρ(k)` | `\rho(k)` | | autocorrelation coefficient at lag `k`, `R(k)/R(0)` |
| `ρ̂(k)` | `\hat{\rho}(k)` | `autocorrelation(x, max_lag)` | its classic sample estimator |
| `f` | `f` | `f` | frequency in cycles per sample, 0 to 0.5 |
| `S(f)` | `S(f)` | `power_spectral_density(x)` | power spectral density (one-sided in the code) |
| `L` | `L` | `nperseg` | Welch segment length in samples |
| `κ` | `\kappa` | `excess_kurtosis(x)` | excess kurtosis, 0 for a normal distribution |
| `φ(x)` | `\varphi(x)` | `fitted_normal_pdf(x, grid)` | normal density |
| `F`, `F⁻¹` | `F`, `F^{-1}` | `stats.norm.cdf`, `stats.norm.ppf` | standard normal CDF and its inverse (probability to standard deviations). Not `Φ`, which the author's courses use for the characteristic function |
| `z_t` | `z_t` | | standardized return, `(r_t - x̄) / σ` |
| `N_y` | `N_y` | `periods`, `periods_per_year(series)` | samples per year, about 252 for the funds and 365 for BTC |
| `W` | `W` | `window` | rolling window length in samples |
| `σ_t` | `\sigma_t` | `rolling_volatility(returns, window)` | annualized volatility over the last `W` returns |
| `H(z)` | `H(z)` | | transfer function of a filter, `H_d` for differencing, `H_s` for the running sum |

## Terms

| Use | Not | Meaning |
|---|---|---|
| | | |
