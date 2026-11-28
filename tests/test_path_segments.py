from unittest.mock import Mock

import pytest

from iamport import Iamport


@pytest.fixture
def client():
    return Iamport('test-key', 'test-secret', imp_url='https://example.test/')


@pytest.mark.parametrize('customer_id, encoded', [
    ('customer_123', 'customer_123'),
    ('서울 /?#%+', '%EC%84%9C%EC%9A%B8%20%2F%3F%23%25%2B'),
    ('%2F', '%252F'),
])
def test_customer_payments_encodes_only_the_path_segment(client, customer_id,
                                                         encoded):
    client._get = Mock()
    client.customer_payments(customer_id, page=2)
    client._get.assert_called_once_with(
        'https://example.test/subscribe/customers/{}/payments'.format(encoded),
        {'page': 2},
    )


@pytest.mark.parametrize('segment', ['', '.', '..'])
def test_payment_lookup_rejects_invalid_segments(client, segment):
    client._get = Mock()
    with pytest.raises(ValueError):
        client.find_by_imp_uid(segment)
    client._get.assert_not_called()


@pytest.mark.parametrize('method, route', [
    ('find_by_merchant_uid', 'find'), ('find_all_by_merchant_uid', 'findAll'),
])
def test_empty_optional_status_is_omitted(client, method, route):
    client._get = Mock()
    getattr(client, method)('order', status='', page=2)
    client._get.assert_called_once_with(
        'https://example.test/payments/{}/order'.format(route), {'page': 2},
    )


def test_merchant_and_status_each_occupy_one_segment(client):
    client._get = Mock()
    client.find_by_merchant_uid('order/1', status='a?b')
    client._get.assert_called_once_with(
        'https://example.test/payments/find/order%2F1/a%3Fb', {},
    )


def test_path_encoding_preserves_the_original_request_body(client):
    client._post = Mock()
    fields = {'customer_uid': 'a/b', 'card_number': 'test', 'expiry': 'test'}
    client.customer_create(**fields)
    client._post.assert_called_once_with(
        'https://example.test/subscribe/customers/a%2Fb', fields,
    )
