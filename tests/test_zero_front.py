import pandas as pd
import pytest

from natgas_analytics.curve import add_curve_metrics


def test_zero_front_preserves_spread_but_has_no_relative_metrics():
    curve = pd.DataFrame({
        "date": pd.to_datetime(["2026-01-01"] * 2 + ["2026-01-02"] * 2),
        "contract": ["2026-02", "2026-03"] * 2,
        "price": [0., 2., 2., 2.2],
    })
    first, second = (row for _, row in add_curve_metrics(curve).iterrows())
    assert first["calendar_spread"] == 2
    assert first["curve_state"] == "contango"
    assert pd.isna(first["calendar_spread_pct"])
    assert pd.isna(first["annualized_roll_yield_proxy"])
    assert second["calendar_spread_pct"] == pytest.approx(.1)
    assert second["annualized_roll_yield_proxy"] == pytest.approx(1.1 ** 12 - 1)
