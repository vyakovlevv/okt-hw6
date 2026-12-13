from unittest.mock import Mock, patch

import pytest
import requests

from ru.hse.OperationException import OperationException
from ru.hse.OperationResponse import OperationResponse as Response
from ru.hse.client.Client import Client
from ru.hse.client.ApiClient import ApiClient


@pytest.mark.parametrize("body", [None, "a|b", 42, 0.75])
def test_response_roundtrip(body):
    encoded = Response(Response.SUCCEED, body).to_result_string()
    decoded = Response.from_string(encoded)
    assert (decoded.code, decoded.body) == (Response.SUCCEED, body)


def test_nested_exception():
    error = OperationException(Response.from_string("5|3|2|1|details"))
    assert str(error) == "UNDEFINED ERROR[NOT LOGGED[details]]"
    assert error.to_result_string() == "5|3|2|1|details"


@pytest.mark.parametrize("message", ["bad-code", "0|2|!!", "0|9|unknown"])
def test_malformed_response(message):
    assert Response.from_string(message).code == Response.UNDEFINED_ERROR


def test_bad_session_is_not_cached():
    auth = Mock()
    auth.login.return_value = Response(Response.SUCCEED, "not a number")
    manager = Client(auth, Mock()).get_account_manager()
    assert manager.login("user", "dummy") is None
    assert manager.get_exceptions()[-1].response.code == Response.INCORRECT_RESPONSE
    assert not manager.active_accounts


def test_withdraw_returns_body_and_uses_timeout():
    client = ApiClient("https://example.invalid")
    with patch("requests.post") as post:
        post.return_value.text = "0|1|done"
        assert client.withdraw("alice", 7, 1.5).body == "done"
        post.assert_called_once_with(
            "https://example.invalid/account/withdraw",
            json={"login": "alice", "session": 7, "amount": 1.5},
            timeout=(3.05, 10),
        )


def test_deposit_timeout_and_tls():
    client = ApiClient("https://example.invalid")
    with patch("requests.post", side_effect=requests.Timeout) as post:
        result = client.deposit("alice", 7, balance=2.0)
        assert result.code == Response.CONNECTION_ERROR
        assert post.call_args.kwargs.get("verify", True) is True
        assert post.call_args.kwargs["timeout"]


def test_ping_retries_and_accepts_zero_delay():
    with patch("ru.hse.client.ApiClient.icmp_ping", side_effect=[None, 0.0]) as ping:
        assert ApiClient("https://example.invalid").ping("localhost", 1)
        assert ping.call_count == 2
