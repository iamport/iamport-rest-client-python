from unittest.mock import Mock

import pytest

from iamport import Iamport


@pytest.fixture
def client():
    return Iamport('test-key', 'test-secret', imp_url='https://example.test/')


@pytest.mark.parametrize('value, encoded', [
    ('customer_123', 'customer_123'),
    ('서울 /?#%+', '%EC%84%9C%EC%9A%B8%20%2F%3F%23%25%2B'),
    ('%2F', '%252F'),
])
def test_customer_lookup_encodes_one_segment(client, value, encoded):
    client._get = Mock()
    client.customer_get(value)
    client._get.assert_called_once_with(
        'https://example.test/subscribe/customers/' + encoded,
    )


@pytest.mark.parametrize('value', ['', '.', '..'])
def test_payment_lookup_rejects_invalid_segments(client, value):
    client._get = Mock()
    with pytest.raises(ValueError):
        client.find_by_imp_uid(value)
    client._get.assert_not_called()


def test_customer_create_preserves_body(client):
    client._post = Mock()
    fields = dict(customer_uid='a/b', card_number='test', expiry='test',
                  birth='test')
    client.customer_create(**fields)
    client._post.assert_called_once_with(
        'https://example.test/subscribe/customers/a%2Fb', fields,
    )
