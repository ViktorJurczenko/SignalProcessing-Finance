---
name: write-tests
description: Use when writing or expanding automated tests in this repo, such as new unit tests, integration tests, end-to-end or smoke tests, or a regression test for a bug that was just fixed. Applies whether invoked directly or by test-agent. It requires searching for existing tests before writing, a useful assertion in every test, edge-case coverage, and a tests/ tree that mirrors the source tree. Work happens in the main checkout, never in a worktree. Trigger on "write tests", "add test coverage", "test this module", "add a regression test".
---

# Writing tests

Companion to `review-changes`, which reviews tests against this bar. Follow the sections in order.

## 0. Where to work: the main checkout

Write tests directly in the project's working directory, on the branch that is checked out (normally `main`). Don't create or enter a git worktree (no `isolation: "worktree"`, no `EnterWorktree`), and don't create or switch branches. **Why.** The tests must run against the code just written, which sits uncommitted in the main checkout. A worktree starts from the last commit and doesn't see it. Don't commit either: the dispatcher reviews and commits.

## 1. Search before you write: no duplicate checks

Before writing a test, find what already tests the same code:

1. Open the mirrored test file for the module (section 3). It is the first place a test for that code belongs.
2. Grep `tests/` for the function and class names under test, and for the behaviour (`grep -rn "def test_.*<name>" tests/`, plus the name alone, since tests often call code without naming it in the test name).
3. Read the matching tests. For each check you plan to add, decide:

| Existing coverage | Action |
|---|---|
| A test asserts the same behaviour on equivalent input | Don't add it. Note it in your report |
| A test covers the behaviour but misses a case (an edge, a branch) | Extend that test or add a parametrized case to it |
| A test covers it weakly (no value checked, loose tolerance) | Strengthen that test rather than writing a second one beside it |
| Nothing covers it | Write a new test |

**Why.** Two tests asserting the same thing double the maintenance and the noise of a failure, and give no extra protection. A suite where each behaviour is pinned once is easy to read and to change.

## 2. Every check is useful

A test that doesn't fail when the logic it targets is broken is worse than no test, because it inflates confidence for free. Coverage is a byproduct, not the goal.

- **For every test, name the behaviour that breaks if it is deleted.** If you can't, rewrite or drop it. The same goes for each assertion inside a test: an assertion implied by another one in the same test is noise.
- **No tautological assertions:** asserting a constant you just set, asserting only "no exception" when the function returns a value worth checking, asserting a mock's own return value instead of the code's behaviour, asserting only a shape or a type when the values are checkable.
- **Check against a principled reference, not one run's output.** For numeric code, prefer an invariant or a known relationship: a closed form, a hand-computed small case, a library implementation (`scipy.signal.lfilter` for a filter, `numpy` for a reduction), symmetry, linearity, a conservation law. A hard-coded expected value is fine when it was derived by hand. Say how in a comment.
- **Mutation mindset.** If you can flip a comparison or change a constant in the code and no test fails, that's a gap, even though line coverage won't flag it.
- **Seed everything stochastic** (`np.random.default_rng(seed)`, `random.seed`, framework seeds), so a failure is reproducible.
- **Justify every tolerance** in a comment: float rounding (`~1e-12` for a few operations in float64), a known convergence rate (Monte Carlo error shrinks as `1/sqrt(n)`), a closed-form bound. "Whatever made it pass" is not a tolerance. If a test needs a loose tolerance, increase the sample size rather than widen it.

## 3. Edge cases are tested

The happy path alone is not a test suite. For each unit under test, go through this list and test every item that applies:

| Edge | Examples |
|---|---|
| Empty and minimal input | an empty array or frame, a single element, a window as long as the input |
| Boundaries | the first and last index, a window of 1, `n` against `n + 1`, inclusive against exclusive bounds |
| Zero, negative, extreme values | zero length, negative prices or periods, very large or very small magnitudes |
| Missing and invalid data | NaN, inf, gaps in a time index, unsorted or duplicated indices |
| Violated preconditions | a wrong type, a wrong shape, an out-of-range parameter. Check the documented error is raised (`pytest.raises(ValueError, match=...)`) |
| Warm-up and transients | the first outputs of a recursive or windowed computation, before it has enough history |
| Causality | an output at time `t` doesn't change when data after `t` changes |

An edge case handled in the code but not tested is unprotected: the next refactor can drop the guard silently. Use `pytest.mark.parametrize` to cover several edges in one test when they share the same assertion.

## 4. The tests tree mirrors the source tree

Anyone should find the tests for a module without searching. `tests/` replicates the folder structure of `src/`, one folder per package and one test file per source module:

```
src/marketdata/data.py              ->  tests/marketdata/test_data.py
src/signalstats/spectral.py         ->  tests/signalstats/test_spectral.py
src/trendfilter/filters/ema.py      ->  tests/trendfilter/filters/test_ema.py
```

- **Same folders, same names**, with a `test_` prefix on the file. Create the folder in `tests/` the first time a source folder gets tests. Without a `src/` layout, mirror the package folder the same way.
- **One file per module.** Don't put several modules' tests in one file, or split one module across files.
- **Integration tests**, which exercise several modules together, go in `tests/integration/`, named after the workflow they cover (`test_backtest_pipeline.py`). They may be slower. Don't put a slow test in the mirrored unit tree.
- **Test names state the behaviour:** `test_ema_raises_for_nonpositive_span`, not `test_ema_2`.
- **Same basenames in different folders** (`tests/filters/test_utils.py` and `tests/backtest/test_utils.py`) are handled by pytest's `--import-mode=importlib`, set in `pyproject.toml`. Don't add `__init__.py` files to the test folders: `tests/marketdata/__init__.py` would make a test package named `marketdata` that shadows the real one.
- **Shared setup** goes in a `conftest.py` at the lowest folder that covers its users, the first time you would otherwise copy it into three files. Not before.

## 5. Never hit the network

Code that does network I/O (a data download, an API call) is tested with a test double:

- Patch at the boundary the code actually calls (the download function, the HTTP client), so the test still exercises the logic up to it.
- Prefer a small fake or a recorded fixture with real behaviour over a mock, when the interaction has logic worth exercising. Use a mock to force an error path or to assert a call.
- Add at least one test of the failure path: a timeout, an empty response, malformed data.
- A test that needs real network or credentials to pass has the seam in the wrong place. Fix the seam.

## 6. Regression tests for fixed bugs

When a bug is fixed, add a test that fails without the fix:

- Put it in the mirrored test file of the module that had the bug, not in a `test_regressions.py` dumping ground.
- Name it after the wrong behaviour it guards against: `test_sma_output_not_shifted_by_one_sample`.
- Add a one-line comment on what broke and why. The why is not obvious from the assertions, and it stops the bug from coming back.

## 7. Run and check

- Run the suite with `python -m pytest` and fix failures before finishing. A failure caused by a bug in the code under test is reported, not silently worked around: keep the test, mark it `xfail` with the reason if needed, and tell the dispatcher.
- Check coverage of the module when `pytest-cov` is available (`python -m pytest --cov=<package> --cov-report=term-missing`). Use the uncovered lines as a list of gaps, not the percentage as a target.
- For numerically dense code, property-based tests (`hypothesis`) check an invariant over a range of inputs rather than a few hand-picked points. Use them alongside, not instead of, targeted tests.

## Checklist

- [ ] Worked in the main checkout, no worktree, no new branch, no commit.
- [ ] Searched `tests/` first. No new test duplicates an existing check, and weak existing tests were strengthened rather than shadowed.
- [ ] Every test and every assertion names a behaviour that breaks if it is deleted.
- [ ] Edge cases from section 3 that apply are tested.
- [ ] Each test file sits at the mirrored path of its source module.
- [ ] Randomness seeded, tolerances justified, no network.
- [ ] The suite passes, or each failure is a reported bug.
