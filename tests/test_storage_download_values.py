from unittest.mock import Mock, patch

import numpy as np
import pytest

from natgas_analytics.storage import download_eia_storage


def download(values):
    response = Mock()
    response.json.return_value = {'response': {'data': [
        {'period': f'2025-01-{i + 1:02}', 'value': value}
        for i, value in enumerate(values)
    ]}}
    with patch('natgas_analytics.storage.requests.get', return_value=response):
        return download_eia_storage('test-key')


def test_download_discards_nonfinite_storage_values():
    result = download(['3100', 'inf', '-inf', 'bad', None, '3200'])
    assert result.storage_bcf.tolist() == [3100., 3200.]
    assert np.isfinite(result.storage_bcf).all()


@pytest.mark.parametrize('values', [['inf'], ['-inf'], ['bad', None]])
def test_download_rejects_response_without_usable_observations(values):
    with pytest.raises(RuntimeError, match='no usable storage observations'):
        download(values)
