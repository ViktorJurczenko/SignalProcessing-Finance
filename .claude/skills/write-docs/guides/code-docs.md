# Code docs: docstrings and comments

Docstrings state the contract: what goes in, what comes out, what is refused. The reasons behind a design live in the theory notes, and the evidence in the results docs. **Why split them.** A docstring is read at the call site, where the reader wants the contract fast. A long design essay there hides it, and goes stale without anyone noticing.

Lines wrap at the length set in the project's linter config (ruff's `line-length`). Docstrings use the Google style (`Args:`, `Returns:`, `Raises:`).

## Module docstring: one paragraph

Say what the module is for and where it sits: what feeds it, what uses it.

```python
"""Causal moving-average filters (SMA, EMA) applied to price series.

The signal module calls them to extract the trend, and the backtest consumes the resulting positions.
"""
```

A list of the module's modes or concepts can follow when a reader cannot use the module without it. Keep their reasons for the theory notes.

## Function and method docstring: the contract

```python
def ema(prices: pd.Series, span: int) -> pd.Series:
    """Exponential moving average of `prices`, causal: each output uses only the current and past samples.

    Args:
        prices (pd.Series): price series on a sorted time index. NaN entries propagate.
        span (int): the EMA span, in samples. The smoothing factor is `alpha = 2 / (span + 1)`. Must be >= 1.

    Returns:
        pd.Series: same index as `prices`. The first output equals the first price (no warm-up NaNs).

    Raises:
        ValueError: if `span < 1`.
    """
```

| Part | Default | Why |
|---|---|---|
| Summary | 1-3 sentences: what it computes, in which units | The reader decides from it whether this is the function they need |
| `Args:` | `name (type): meaning, units, valid range.` | The type and range at a glance, without reading the signature and the guards |
| `Returns:` | type, shape, units, and what special values mean (NaN, empty) | Shapes and sentinels are the most common misuse |
| `Raises:` | the exception and its condition | Callers need to know what is refused |

**What a caller could get wrong goes in.** Required call order (`fit()` before `predict()`), units and scaling, shapes and index alignment, side effects (writes a file, mutates its input), and properties like causality or look-ahead.

**When a short why belongs in the docstring.** When the caller needs it to use the function correctly. A sentence is enough, with a pointer to the doc that has the full reasoning.

**Trivial helpers** (a private one-liner, an obvious property) get a one-line docstring and no sections.

### Mode arguments

A parameter with a few named values gets one line per value:

```python
        method (str): how the slope is estimated.
            "diff" (default): first difference of the filtered series.
            "regression": least-squares slope over the last `window` samples.
```

### Result classes

Document each field, with its units, in the class docstring.

## Constants

A module constant gets a comment on why it has that value:

```python
# Trading days per year, used to annualize daily returns and volatilities.
TRADING_DAYS = 252
```

## Inline comments: moderate

- **A short header per logical block** of a long function: `# Forward pass, one sample at a time.` It lets a reader skim the function's structure.
- **The why on anything a reader would question:** a guard, a tolerance, a non-obvious formula, a workaround.
- **Not a narration of what the next line does.** `# increment i` adds nothing.
- **A surprising number says where it comes from** when it was measured or tuned, briefly. A textbook constant needs no citation.

## Existing docstrings

Don't rewrite docstrings in a change that only passes by. When you change a function, bring its docstring to this default, and move any long reasoning it drops to the theory notes so it is not lost.

## Checklist

- [ ] Every new or changed module, public function and class has a docstring.
- [ ] Args carry type, units and range. Returns carry shape and special values. Raises lists what is refused.
- [ ] Call order, units, shapes and side effects are stated where a caller could get them wrong.
- [ ] Comments explain why and head long blocks.
