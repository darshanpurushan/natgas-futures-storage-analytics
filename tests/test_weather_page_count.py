from unittest.mock import Mock, patch

import pytest

from natgas_analytics.weather import download_noaa_daily


@pytest.mark.parametrize("truncated", [True, False])
def test_first_page_count_survives_missing_metadata(truncated):
    pages = [{"results": [{"date": "2025-01-01", "value": 40}],
              "metadata": {"resultset": {"count": 3}}},
             {"results": [{"date": "2025-01-02", "value": 50}]},
             {} if truncated else {"results": [{"date": "2025-01-03", "value": 60}]}]
    responses = [Mock(**{"json.return_value": page}) for page in pages]
    with patch("natgas_analytics.weather.requests.get", side_effect=responses), \
            patch("natgas_analytics.weather.time.sleep"):
        args = ("token", "station", "2025-01-01", "2025-01-03")
        if truncated:
            with pytest.raises(RuntimeError, match="advertised record count"):
                download_noaa_daily(*args)
        else:
            assert download_noaa_daily(*args)["tavg_f"].tolist() == [40, 50, 60]
