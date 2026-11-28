"""Tests for signalstats.distribution."""

import numpy as np
import pytest
from scipy import stats

from signalstats.distribution import excess_kurtosis, fitted_normal_pdf, normal_qq

# --- excess_kurtosis ---


def test_excess_kurtosis_of_two_point_distribution_is_minus_two():
    # Values +-1 with equal weight: E[x^4] / σ^4 = 1, so the excess kurtosis is 1 - 3 = -2.
    assert excess_kurtosis(np.array([-1.0, 1.0, -1.0, 1.0])) == pytest.approx(-2.0, abs=1e-12)


@pytest.mark.parametrize(
    ("sampler", "expected"),
    [
        (lambda rng, n: rng.normal(size=n), 0.0),
        (lambda rng, n: rng.uniform(size=n), -1.2),
    ],
    ids=["normal", "uniform"],
)
def test_excess_kurtosis_matches_theory_for_known_distributions(sampler, expected):
    # Theoretical values: normal 0, uniform -6/5. For a normal sample the estimator's standard
    # error is sqrt(24 / n) = 0.011 at n = 200000, and the uniform's light tails make it smaller,
    # so 0.05 is above 4 standard errors. (Heavy-tailed samples are left out on purpose: their
    # kurtosis estimate converges far more slowly.)
    x = sampler(np.random.default_rng(0), 200_000)
    assert excess_kurtosis(x) == pytest.approx(expected, abs=0.05)


@pytest.mark.parametrize(
    "x",
    [
        np.array([1.0, 2.0, 3.0]),
        np.array([1.0, np.nan, 2.0, 3.0]),
        np.full(5, 2.0),
        np.full(7, 0.1),  # no exact float, so the computed std is tiny but not exactly 0
    ],
    ids=["too-short", "nan", "constant", "constant-inexact-float"],
)
def test_excess_kurtosis_rejects_invalid_sample(x):
    with pytest.raises(ValueError):
        excess_kurtosis(x)


# --- normal_qq ---


def test_normal_qq_on_hand_computed_sample():
    # [3, 1, 2] has mean 2 and std (ddof=1) 1, so its sorted standardized values are -1, 0, 1,
    # paired with the normal quantiles at probabilities 1/6, 1/2, 5/6.
    theoretical, sample = normal_qq(np.array([3.0, 1.0, 2.0]))
    np.testing.assert_allclose(sample, [-1.0, 0.0, 1.0], atol=1e-15)
    np.testing.assert_allclose(theoretical, stats.norm.ppf([1 / 6, 0.5, 5 / 6]), rtol=1e-12)


def test_normal_qq_of_normal_sample_lies_on_diagonal():
    # The central 98% of quantiles of 100000 normal draws are within ~0.03 of theory.
    theoretical, sample = normal_qq(np.random.default_rng(1).normal(5.0, 3.0, 100_000))
    central = slice(1_000, 99_000)
    np.testing.assert_allclose(sample[central], theoretical[central], atol=0.05)


def test_normal_qq_of_fat_tailed_sample_bends_away_at_the_ends():
    # Student t with 3 degrees of freedom: extremes far beyond the normal ones.
    theoretical, sample = normal_qq(np.random.default_rng(2).standard_t(3, 50_000))
    assert sample[-1] > 2 * theoretical[-1]
    assert sample[0] < 2 * theoretical[0]


def test_normal_qq_outputs_are_sorted_and_same_length():
    theoretical, sample = normal_qq(np.random.default_rng(3).normal(size=101))
    assert len(theoretical) == len(sample) == 101
    assert np.all(np.diff(theoretical) > 0)
    assert np.all(np.diff(sample) >= 0)


@pytest.mark.parametrize(
    "x", [np.array([1.0]), np.array([1.0, np.nan]), np.full(4, 1.0)], ids=["one", "nan", "const"]
)
def test_normal_qq_rejects_invalid_sample(x):
    with pytest.raises(ValueError):
        normal_qq(x)


# --- fitted_normal_pdf ---


def test_fitted_normal_pdf_peaks_at_mean_with_normal_height():
    # [1, 3] has mean 2 and std (ddof=1) sqrt(2). The peak height is 1 / (σ sqrt(2 pi)).
    pdf = fitted_normal_pdf(np.array([1.0, 3.0]), np.array([2.0]))
    assert pdf[0] == pytest.approx(1 / (np.sqrt(2) * np.sqrt(2 * np.pi)), rel=1e-12)


def test_fitted_normal_pdf_integrates_to_one_and_keeps_grid_shape():
    x = np.random.default_rng(4).normal(0.001, 0.01, 1000)
    grid = np.linspace(-0.2, 0.2, 20_001)
    pdf = fitted_normal_pdf(x, grid)
    assert pdf.shape == grid.shape
    # Trapezoid rule on a fine grid covering +-20 std: error far below 1e-6.
    assert np.trapezoid(pdf, grid) == pytest.approx(1.0, abs=1e-6)


@pytest.mark.parametrize("value", [1.0, 0.1], ids=["exact", "inexact-float"])
def test_fitted_normal_pdf_rejects_constant_sample(value):
    with pytest.raises(ValueError, match="constant"):
        fitted_normal_pdf(np.full(7, value), np.array([1.0]))
