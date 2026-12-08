import pytest
from pydantic import ValidationError

from app.main import Lead, allow_request, format_message


def test_lead_validation_and_message_format():
    lead = Lead(name="Alex", email="alex@example.com", message="Need a website")
    message = format_message(lead)
    assert "Alex" in message
    assert "alex@example.com" in message
    assert "Need a website" in message


def test_invalid_lead_is_rejected():
    with pytest.raises(ValidationError):
        Lead(name="", email="x", message="Hi")


def test_rate_limit_uses_rolling_window():
    key = "test-client"
    assert allow_request(key, now=1000, limit=2)
    assert allow_request(key, now=1001, limit=2)
    assert not allow_request(key, now=1002, limit=2)
    assert allow_request(key, now=1061, limit=2)
