import pandas as pd
import pytest

from natgas_analytics.curve import term_structure_snapshot


@pytest.mark.parametrize("date, contracts, prices", [
    (None, ["2025-03", "2025-04"], [3.4, 3.2]),
    ("2025-01-02", ["2025-02", "2025-03"], [3.0, 3.3]),
])
def test_snapshot_only_lists_contracts_quoted_on_selected_date(date, contracts, prices):
    curve = pd.DataFrame({
        "date": pd.to_datetime(["2025-01-02"] * 2 + ["2025-02-03"] * 2),
        "contract": ["2025-02", "2025-03", "2025-03", "2025-04"],
        "price": [3.0, 3.3, 3.4, 3.2],
    })
    snapshot = term_structure_snapshot(curve, date)
    pd.testing.assert_frame_equal(
        snapshot, pd.DataFrame({"contract": contracts, "price": prices})
    )
