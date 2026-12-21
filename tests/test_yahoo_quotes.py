from unittest.mock import patch

import numpy as np
import pandas as pd
import pytest

from natgas_analytics.data import download_front_month_yahoo


@pytest.mark.parametrize("multi", [False, True])
def test_unusable_quotes_are_removed_without_losing_signed_prices(multi):
    dates = pd.date_range("2025-01-01", periods=6)
    raw = pd.DataFrame({"Close": [np.inf, -2, "bad", -np.inf, 0, "3.5"]}, index=dates)
    if multi:
        raw.columns = pd.MultiIndex.from_tuples([("Close", "NG=F")])
    with patch("yfinance.download", return_value=raw):
        result = download_front_month_yahoo()
    assert result["date"].tolist() == list(dates[[1, 4, 5]])
    assert result["price"].tolist() == [-2, 0, 3.5]


def test_nonempty_download_without_quotes_raises():
    raw = pd.DataFrame({"Close": [np.nan, np.inf]})
    with patch("yfinance.download", return_value=raw), pytest.raises(RuntimeError, match="NG=F"):
        download_front_month_yahoo()
