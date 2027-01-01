import numpy as np
import pandas as pd
import pytest

from natgas_analytics.metrics import max_drawdown, performance_metrics


@pytest.mark.parametrize('calculate', [max_drawdown, performance_metrics])
@pytest.mark.parametrize('values', [[-2., -2.], [np.inf], [-np.inf]])
def test_invalid_wealth_factors_cannot_be_reported_as_performance(calculate, values):
    with pytest.raises(ValueError, match='finite.*-100%'):
        calculate(pd.Series(values))


def test_exact_total_loss_remains_valid():
    metrics = performance_metrics(pd.Series([.1, -1., .2]))
    assert metrics['total_return'] == -1.
    assert metrics['annualized_return'] == -1.
    assert metrics['max_drawdown'] == -1.


def test_missing_observations_keep_existing_neutral_handling():
    returns = pd.Series([np.nan, -.2, .1])
    metrics = performance_metrics(returns)
    assert metrics['total_return'] == pytest.approx(-.12)
    assert metrics['max_drawdown'] == pytest.approx(-.2)
    assert max_drawdown(returns) == pytest.approx(-.2)


def test_nullable_single_return_has_undefined_sample_risk():
    returns = pd.Series([pd.NA, -.1, pd.NA], dtype="Float64")
    metrics = performance_metrics(returns, periods_per_year=1)
    assert metrics["total_return"] == pytest.approx(-.1)
    assert metrics["annualized_return"] == pytest.approx(-.1)
    assert metrics["max_drawdown"] == pytest.approx(-.1)
    assert np.isnan(metrics["annualized_volatility"])
    assert np.isnan(metrics["sharpe_ratio"])


def test_constant_returns_have_zero_volatility_and_undefined_sharpe():
    metrics = performance_metrics(pd.Series([.01, .01], dtype="Float64"))
    assert metrics["annualized_volatility"] == 0.
    assert np.isnan(metrics["sharpe_ratio"])
