from __future__ import annotations

import numpy as np
import pandas as pd


def _validate_returns(returns):
    observed = returns.dropna()
    if (~np.isfinite(observed) | (observed < -1)).any():
        raise ValueError("Returns must be finite and no lower than -100%")


def max_drawdown(returns):
    _validate_returns(returns)
    wealth = (1 + returns.fillna(0)).cumprod()
    # Start the high-water mark at the initial unit of capital so that
    # losses on the first observation count toward drawdown.
    return float((wealth / wealth.cummax().clip(lower=1.0) - 1).min())


def performance_metrics(returns, periods_per_year=52):
    if not np.isfinite(periods_per_year) or periods_per_year <= 0:
        raise ValueError("periods_per_year must be finite and positive")
    # Negative wealth factors can cancel, disguising invalid paths as a
    # plausible terminal return. Reject them before geometric compounding.
    _validate_returns(returns)
    r = returns.dropna()
    if r.empty:
        return {
            "total_return": 0.0,
            "annualized_return": 0.0,
            "annualized_volatility": 0.0,
            "sharpe_ratio": np.nan,
            "max_drawdown": 0.0,
        }

    wealth = (1 + r).cumprod()
    years = len(r) / periods_per_year
    total = wealth.iloc[-1] - 1
    annualized = wealth.iloc[-1] ** (1 / max(years, 1 / periods_per_year)) - 1
    # A single nullable observation yields pd.NA, which has no truth value.
    std = r.std(ddof=1) if len(r) > 1 else np.nan
    scale = np.sqrt(periods_per_year)
    vol = std * scale
    sharpe = r.mean() / std * scale if std > 0 else np.nan

    return {
        "total_return": float(total),
        "annualized_return": float(annualized),
        "annualized_volatility": float(vol),
        "sharpe_ratio": float(sharpe),
        "max_drawdown": max_drawdown(r),
    }
